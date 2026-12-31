#pragma once
#include <stdint.h>

struct iyi_gc_stats {
    uint64_t collections, total_ns, longest_ns, last_ns, live, mapped;
};

void iyi_gc_init(void);
void *iyi_gc_malloc(uint64_t size);
void *iyi_gc_malloc_atomic(uint64_t size);
void *iyi_gc_realloc(void *was, uint64_t size);
void *iyi_gc_base(void *inside);
int32_t iyi_gc_weak_link(void **link, void *object);
void iyi_gc_collect(void);
int iyi_gc_idle(void);
struct iyi_gc_stats iyi_gc_read_stats(void);
