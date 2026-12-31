/*
 * The heap of İyi code on Android: conservative mark and sweep for one thread.
 *
 * İyi's own collector stops threads with signals and keeps its state in thread-local storage and in fixed parts of a
 * 64-bit address space. An app process has none of that to offer on API 24 or on a 32-bit system, so the Android
 * branch of the prelude (kilim/runtime) allocates here instead.
 *
 * Small objects live in 16 KB pages of one size, 63 pages to a 1 MB arena. A page has two bitmaps, "handed out" and
 * "reached". Marking sets the second; sweeping is copying it over the first, so a pause grows with what is alive and
 * not with the garbage. Larger objects are single mappings from malloc. Any word that points into an object keeps it.
 *
 * Every call comes from the thread that called iyi_gc_init.
 */
#include <link.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#include "iyi_gc.h"

#define ARENA_BITS 20
#define ARENA_SIZE ((uintptr_t)1 << ARENA_BITS)
#define PAGE_BITS 14
#define PAGE_SIZE_ ((uintptr_t)1 << PAGE_BITS)
#define PAGES 64
#define MAP_WORDS 32 /* 1024 slots of 16 bytes */
#define SMALL_MAX 8192
#define FIRST_BUDGET (8u << 20)
#define LIKELY(x) __builtin_expect(!!(x), 1)
#define UNLIKELY(x) __builtin_expect(!!(x), 0)

extern void iyi_android_fatal(const char *why) __attribute__((noreturn));

static const uint16_t SIZES[] = {16, 32, 48, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384, 448, 512, 640, 768, 896, 1024, 1280, 1536,
                                 1808, 2048, 2720, 3264, 4096, 5456, 8192};
#define CLASSES ((int)(sizeof SIZES / sizeof *SIZES))
static uint8_t class_of[SMALL_MAX / 16 + 1];

typedef struct Page {
    struct Page *next; /* in its class's list of pages with room, or in the list of free pages */
    uint32_t size;     /* of a slot; 0: the page is free */
    uint32_t count;
    uint32_t inverse;  /* 2^32 / size, rounded up: a division for each word of the stack would be slow */
    uint8_t atomic, listed;
    uint32_t used[MAP_WORDS], reached[MAP_WORDS];
} Page;

typedef struct Arena {
    struct Arena *next;
    Page pages[PAGES]; /* the first one is where this is */
} Arena;
_Static_assert(sizeof(Arena) <= 16384 + 8192, "the header takes at most two pages");
#define HEAD_PAGES ((int)((sizeof(Arena) + PAGE_SIZE_ - 1) >> PAGE_BITS))

typedef struct {
    uintptr_t at;
    size_t size;
    uint8_t atomic, reached;
} Large;

/* Where the next object of a size comes from: the free slots of one word of one page's map. */
typedef struct {
    Page *page;
    char *base; /* the slot of bit 0 of that word */
    uint32_t bits, word;
    Page *rest;
} Cursor;

static Cursor cursors[2][64];
static Arena *arenas;
static Page *free_pages;
static uintptr_t *table; /* arenas by address, open addressing */
static uint32_t table_mask, arena_count;
static uintptr_t low = UINTPTR_MAX, high;
static Large *large;
static size_t large_count, large_room;
static int large_sorted;

static struct { uintptr_t at; size_t size; } *stack_, roots[8];
static size_t depth, stack_room;
static int root_count;
static uintptr_t stack_top, stack_low;
static struct { void **link; uintptr_t object; } *links;
static size_t link_count, link_room;

static size_t since, budget = FIRST_BUDGET, live_bytes, mapped;
static struct iyi_gc_stats stats;

static void *map(size_t n) {
    void *p = mmap(NULL, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (p == MAP_FAILED) iyi_android_fatal("the İyi heap found no memory");
    return p;
}

static uint64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000000000u + (uint64_t)t.tv_nsec;
}

/* ---------------------------------------------------------------- arenas and pages */

static inline uint32_t hash(uintptr_t arena) { return (uint32_t)((arena >> ARENA_BITS) * 2654435761u); }

static int is_arena(uintptr_t a) {
    for (uint32_t i = hash(a) & table_mask;; i = (i + 1) & table_mask) {
        if (table[i] == a) return 1;
        if (!table[i]) return 0;
    }
}

static void remember(uintptr_t a) {
    if ((arena_count + 1) * 2 > table_mask) {
        uint32_t old = table_mask + 1;
        uintptr_t *was = table;
        table_mask = old * 2 - 1;
        table = calloc(old * 2, sizeof *table);
        if (!table) iyi_android_fatal("the İyi heap found no memory");
        for (uint32_t i = 0; i < old; i++)
            if (was[i]) {
                uint32_t j = hash(was[i]) & table_mask;
                while (table[j]) j = (j + 1) & table_mask;
                table[j] = was[i];
            }
        free(was);
    }
    uint32_t i = hash(a) & table_mask;
    while (table[i]) i = (i + 1) & table_mask;
    table[i] = a;
    arena_count++;
}

static inline Arena *arena_of(const Page *p) { return (Arena *)((uintptr_t)p & ~(ARENA_SIZE - 1)); }
static inline char *memory_of(const Page *p) { return (char *)arena_of(p) + ((uintptr_t)(p - arena_of(p)->pages) << PAGE_BITS); }

static void add_arena(void) {
    /* Twice the size, cut to an aligned one. */
    char *raw = map(ARENA_SIZE * 2);
    uintptr_t at = ((uintptr_t)raw + ARENA_SIZE - 1) & ~(ARENA_SIZE - 1);
    if (at > (uintptr_t)raw) munmap(raw, at - (uintptr_t)raw);
    uintptr_t end = (uintptr_t)raw + ARENA_SIZE * 2;
    if (end > at + ARENA_SIZE) munmap((void *)(at + ARENA_SIZE), end - at - ARENA_SIZE);
    Arena *a = (Arena *)at;
    a->next = arenas;
    arenas = a;
    remember(at);
    if (at < low) low = at;
    if (at + ARENA_SIZE > high) high = at + ARENA_SIZE;
    mapped += ARENA_SIZE;
    for (int i = PAGES - 1; i >= HEAD_PAGES; i--) {
        a->pages[i].next = free_pages;
        free_pages = &a->pages[i];
    }
}

static Page *take_page(int class, int atomic) {
    if (!free_pages) add_arena();
    Page *p = free_pages;
    free_pages = p->next;
    p->size = SIZES[class];
    p->count = (uint32_t)(PAGE_SIZE_ / p->size);
    p->inverse = (uint32_t)((((uint64_t)1 << 32) + p->size - 1) / p->size);
    p->atomic = (uint8_t)atomic;
    p->listed = 0;
    p->next = NULL;
    memset(p->used, 0, sizeof p->used);
    memset(p->reached, 0, sizeof p->reached);
    return p;
}

/* ---------------------------------------------------------------- marking */

static void push(uintptr_t at, size_t size) {
    if (UNLIKELY(depth == stack_room)) {
        size_t room = stack_room ? stack_room * 2 : 16384;
        void *bigger = map(room * sizeof *stack_);
        if (stack_) {
            memcpy(bigger, stack_, stack_room * sizeof *stack_);
            munmap(stack_, stack_room * sizeof *stack_);
        }
        stack_ = bigger;
        stack_room = room;
    }
    stack_[depth].at = at;
    stack_[depth++].size = size;
}

static Large *find_large(uintptr_t v) {
    size_t a = 0, b = large_count;
    while (a < b) {
        size_t m = (a + b) / 2;
        if (large[m].at <= v) a = m + 1;
        else b = m;
    }
    return a && v - large[a - 1].at < large[a - 1].size ? &large[a - 1] : NULL;
}

static inline void reach(uintptr_t v) {
    if (LIKELY(v - low >= high - low)) return;
    uintptr_t at = v & ~(ARENA_SIZE - 1);
    if (is_arena(at)) {
        Page *p = &((Arena *)at)->pages[(v >> PAGE_BITS) & (PAGES - 1)];
        if (!p->size || (v & (ARENA_SIZE - 1)) < (uintptr_t)HEAD_PAGES << PAGE_BITS) return;
        uint32_t i = (uint32_t)(((uint64_t)(uint32_t)(v & (PAGE_SIZE_ - 1)) * p->inverse) >> 32);
        if (i >= p->count) return;
        uint32_t w = i >> 5, bit = 1u << (i & 31);
        if (!(p->used[w] & bit) || (p->reached[w] & bit)) return;
        p->reached[w] |= bit;
        live_bytes += p->size;
        if (!p->atomic) push((v & ~(PAGE_SIZE_ - 1)) + (uintptr_t)i * p->size, p->size);
        return;
    }
    Large *l = find_large(v);
    if (!l || l->reached) return;
    l->reached = 1;
    live_bytes += l->size;
    if (!l->atomic) push(l->at, l->size);
}

static void scan(uintptr_t from, uintptr_t to) {
    for (uintptr_t *w = (uintptr_t *)((from + sizeof(uintptr_t) - 1) & ~(sizeof(uintptr_t) - 1)); (uintptr_t)(w + 1) <= to; w++) reach(*w);
}

__attribute__((no_sanitize("address"))) static void drain(void) {
    while (depth) {
        depth--;
        uintptr_t at = stack_[depth].at;
        scan(at, at + stack_[depth].size);
    }
}

static int by_address(const void *a, const void *b) {
    uintptr_t x = ((const Large *)a)->at, y = ((const Large *)b)->at;
    return x < y ? -1 : x > y;
}

static int alive(uintptr_t v) {
    uintptr_t at = v & ~(ARENA_SIZE - 1);
    if (is_arena(at)) {
        Page *p = &((Arena *)at)->pages[(v >> PAGE_BITS) & (PAGES - 1)];
        if (!p->size) return 0;
        uint32_t i = (uint32_t)(((uint64_t)(uint32_t)(v & (PAGE_SIZE_ - 1)) * p->inverse) >> 32);
        return i < p->count && (p->reached[i >> 5] >> (i & 31) & 1);
    }
    Large *l = find_large(v);
    return !l || l->reached; /* not ours: nobody frees it */
}

static void sweep(void) {
    size_t kept = 0;
    for (size_t i = 0; i < link_count; i++) {
        if (!alive((uintptr_t)links[i].link)) continue;
        if (!alive(links[i].object)) {
            *links[i].link = NULL;
            continue;
        }
        links[kept++] = links[i];
    }
    link_count = kept;

    memset(cursors, 0, sizeof cursors);
    free_pages = NULL;
    Arena **link = &arenas;
    size_t empty = 0;
    for (Arena *a = arenas; a; a = *link) {
        int in_use = 0;
        for (int i = PAGES - 1; i >= HEAD_PAGES; i--) {
            Page *p = &a->pages[i];
            if (!p->size) continue;
            uint32_t any = 0, full = 1, left = p->count;
            for (int w = 0; left; w++) {
                uint32_t whole = left >= 32 ? UINT32_MAX : (1u << left) - 1;
                any |= p->reached[w];
                if (p->reached[w] != whole) full = 0;
                p->used[w] = p->reached[w];
                p->reached[w] = 0;
                left -= left >= 32 ? 32 : left;
            }
            p->listed = 0;
            if (!any) {
                p->size = 0;
                continue;
            }
            in_use = 1;
            if (!full) {
                Cursor *c = &cursors[p->atomic][class_of[p->size / 16]];
                p->next = c->rest;
                p->listed = 1;
                c->rest = p;
            }
        }
        /* One empty arena in reserve; the others go back to the system. */
        if (!in_use && empty++) {
            *link = a->next;
            uint32_t i = hash((uintptr_t)a) & table_mask;
            while (table[i] != (uintptr_t)a) i = (i + 1) & table_mask;
            table[i] = 0;
            for (uint32_t j = (i + 1) & table_mask; table[j]; j = (j + 1) & table_mask) {
                uintptr_t moved = table[j];
                table[j] = 0;
                uint32_t k = hash(moved) & table_mask;
                while (table[k]) k = (k + 1) & table_mask;
                table[k] = moved;
            }
            arena_count--;
            mapped -= ARENA_SIZE;
            munmap(a, ARENA_SIZE);
            continue;
        }
        for (int i = PAGES - 1; i >= HEAD_PAGES; i--)
            if (!a->pages[i].size) {
                a->pages[i].next = free_pages;
                free_pages = &a->pages[i];
            }
        link = &a->next;
    }

    kept = 0;
    for (size_t i = 0; i < large_count; i++) {
        if (!large[i].reached) {
            mapped -= large[i].size;
            free((void *)large[i].at);
            continue;
        }
        large[i].reached = 0;
        large[kept++] = large[i];
    }
    large_count = kept;
}

/* A local of its own: its address is near the bottom of the collector's frame, so scanning
 * from it upward covers the saved registers of this frame and every caller. */
__attribute__((noinline)) static void stack_here(uintptr_t *out) {
    volatile char mark;
    *out = (uintptr_t)&mark;
}

__attribute__((noinline)) static void mark_from(uintptr_t here) {
    scan(here, stack_top);
    for (int i = 0; i < root_count; i++) scan(roots[i].at, roots[i].at + roots[i].size);
    drain();
}

__attribute__((noinline)) void iyi_gc_collect(void) {
    uint64_t began = now_ns();
    if (!large_sorted) {
        qsort(large, large_count, sizeof *large, by_address);
        large_sorted = 1;
    }
    live_bytes = 0;
    /* Values that live only in registers go to the stack, which is scanned from this frame up:
     * the saved callee-saved registers sit below rbp, so start at the current stack pointer,
     * not at the frame address (rounding rbp down skipped some or all of them). */
    __builtin_unwind_init();
    uintptr_t here;
    stack_here(&here);
    if (here < stack_low) here = stack_low;
    mark_from(here & ~(uintptr_t)(sizeof(uintptr_t) - 1));
    sweep();
    since = 0;
    budget = live_bytes > FIRST_BUDGET ? live_bytes : FIRST_BUDGET;
    uint64_t took = now_ns() - began;
    stats.collections++;
    stats.total_ns += took;
    if (took > stats.longest_ns) stats.longest_ns = took;
    stats.last_ns = took;
}

/* Between frames, so that a collection seldom falls inside one. */
int iyi_gc_idle(void) {
    if (since < (budget >> 2)) return 0;
    iyi_gc_collect();
    return 1;
}

struct iyi_gc_stats iyi_gc_read_stats(void) {
    stats.live = live_bytes + since;
    stats.mapped = mapped;
    return stats;
}

/* ---------------------------------------------------------------- allocating */

static void *slow(Cursor *c, int class, int atomic);

static inline void *small(int class, int atomic) {
    Cursor *c = &cursors[atomic][class];
    if (UNLIKELY(!c->bits)) return slow(c, class, atomic);
    uint32_t i = (uint32_t)__builtin_ctz(c->bits), size = SIZES[class];
    c->bits &= c->bits - 1;
    c->page->used[c->word] |= 1u << i;
    since += size;
    return c->base + (size_t)i * size;
}

static int next_word(Cursor *c) {
    Page *p = c->page;
    while (p && (c->word + 1) * 32 < p->count + 0u) {
        c->word++;
        uint32_t left = p->count - c->word * 32, whole = left >= 32 ? UINT32_MAX : (1u << left) - 1;
        c->bits = ~p->used[c->word] & whole;
        c->base += (size_t)p->size * 32;
        if (c->bits) return 1;
    }
    return 0;
}

static void open_page(Cursor *c, Page *p) {
    uint32_t whole = p->count >= 32 ? UINT32_MAX : (1u << p->count) - 1;
    c->page = p;
    c->word = 0;
    c->base = memory_of(p);
    c->bits = ~p->used[0] & whole;
}

__attribute__((noinline)) static void *slow(Cursor *c, int class, int atomic) {
    if (!next_word(c)) {
        if (since >= budget) iyi_gc_collect(); /* resets every cursor */
        for (;;) {
            Page *p = c->rest;
            if (p) {
                c->rest = p->next;
                p->listed = 0;
            } else p = take_page(class, atomic);
            open_page(c, p);
            if (c->bits || next_word(c)) break;
        }
    }
    return small(class, atomic);
}

static void *big(size_t size, int atomic) {
    if (since + size >= budget && since) iyi_gc_collect();
    void *p = atomic ? malloc(size) : calloc(1, size);
    if (!p) iyi_android_fatal("the İyi heap found no memory for a large object");
    if (large_count == large_room) {
        large_room = large_room ? large_room * 2 : 256;
        large = realloc(large, large_room * sizeof *large);
        if (!large) iyi_android_fatal("the İyi heap found no memory");
    }
    uintptr_t at = (uintptr_t)p;
    if (large_count && large[large_count - 1].at > at) large_sorted = 0;
    if (!large_count) large_sorted = 1;
    large[large_count++] = (Large){at, size, (uint8_t)atomic, 0};
    if (at < low) low = at;
    if (at + size > high) high = at + size;
    since += size;
    mapped += size;
    return p;
}

static void *allocate(uint64_t wanted, int atomic) {
    if (UNLIKELY(wanted >= (uint64_t)1 << 31)) iyi_android_fatal("İyi asked for an object of 2 GB");
    /* One byte more, so that a pointer just past the end still belongs to the object. */
    size_t size = (size_t)wanted + 1;
    if (LIKELY(size <= SMALL_MAX)) {
        int class = class_of[(size + 15) / 16];
        void *p = small(class, atomic);
        if (!atomic) memset(p, 0, SIZES[class]);
        return p;
    }
    return big(size, atomic);
}

void *iyi_gc_malloc(uint64_t size) { return allocate(size, 0); }
void *iyi_gc_malloc_atomic(uint64_t size) { return allocate(size, 1); }

void *iyi_gc_realloc(void *was, uint64_t wanted) {
    if (!was) return iyi_gc_malloc(wanted);
    uintptr_t v = (uintptr_t)was, at = v & ~(ARENA_SIZE - 1);
    size_t had;
    int atomic;
    if (is_arena(at)) {
        Page *p = &((Arena *)at)->pages[(v >> PAGE_BITS) & (PAGES - 1)];
        had = p->size;
        atomic = p->atomic;
    } else {
        Large *l = NULL;
        for (size_t i = large_count; i--;)
            if (large[i].at == v) {
                l = &large[i];
                break;
            }
        if (!l) iyi_android_fatal("İyi resized something the heap did not hand out");
        had = l->size;
        atomic = l->atomic;
    }
    if (wanted + 1 <= had && wanted + 1 > had / 4) return was;
    char *p = allocate(wanted, atomic);
    memcpy(p, was, wanted < had ? (size_t)wanted : had);
    return p;
}

void *iyi_gc_base(void *inside) {
    uintptr_t v = (uintptr_t)inside;
    if (v - low >= high - low) return NULL;
    uintptr_t at = v & ~(ARENA_SIZE - 1);
    if (is_arena(at)) {
        Page *p = &((Arena *)at)->pages[(v >> PAGE_BITS) & (PAGES - 1)];
        if (!p->size) return NULL;
        return (void *)((v & ~(PAGE_SIZE_ - 1)) + (v & (PAGE_SIZE_ - 1)) / p->size * p->size);
    }
    for (size_t i = 0; i < large_count; i++)
        if (v - large[i].at < large[i].size) return (void *)large[i].at;
    return NULL;
}

int32_t iyi_gc_weak_link(void **link, void *object) {
    if (link_count == link_room) {
        link_room = link_room ? link_room * 2 : 64;
        links = realloc(links, link_room * sizeof *links);
        if (!links) iyi_android_fatal("the İyi heap found no memory");
    }
    links[link_count].link = link;
    links[link_count++].object = (uintptr_t)object;
    return 0;
}

/* ---------------------------------------------------------------- starting */

static int add_roots(struct dl_phdr_info *info, size_t size, void *me) {
    (void)size;
    int mine = 0;
    for (int i = 0; i < info->dlpi_phnum; i++) {
        const ElfW(Phdr) *h = &info->dlpi_phdr[i];
        if (h->p_type == PT_LOAD && (uintptr_t)me - (info->dlpi_addr + h->p_vaddr) < h->p_memsz) mine = 1;
    }
    if (!mine) return 0;
    for (int i = 0; i < info->dlpi_phnum; i++) {
        const ElfW(Phdr) *h = &info->dlpi_phdr[i];
        if (h->p_type != PT_LOAD || !(h->p_flags & PF_W) || root_count == 8) continue;
        roots[root_count].at = info->dlpi_addr + h->p_vaddr;
        roots[root_count++].size = h->p_memsz;
    }
    return 1;
}

void iyi_gc_init(void) {
    if (table) return;
    for (int i = 0, c = 0; i <= SMALL_MAX / 16; i++) {
        while (SIZES[c] < i * 16) c++;
        class_of[i] = (uint8_t)c;
    }
    table_mask = 63;
    table = calloc(table_mask + 1, sizeof *table);
    if (!table) iyi_android_fatal("the İyi heap found no memory");
    pthread_attr_t a;
    void *base = NULL;
    size_t size = 0;
    if (pthread_getattr_np(pthread_self(), &a) != 0 || pthread_attr_getstack(&a, &base, &size) != 0) iyi_android_fatal("the stack has no known end");
    pthread_attr_destroy(&a);
    stack_low = (uintptr_t)base;
    stack_top = (uintptr_t)base + size;
    dl_iterate_phdr(add_roots, (void *)(uintptr_t)&iyi_gc_init);
    if (!root_count) iyi_android_fatal("the library's own data was not found");
}
