/* What the Android branch of the İyi prelude asks of the system. Widths are fixed, so 32 and 64 bit look the same. */
#include <android/log.h>
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define TAG "Kilim"

/* logcat takes lines, a stream does not write them. */
static struct { char text[1000]; size_t n; } lines[3];

static void put_line(int fd) {
    if (!lines[fd].n) return;
    lines[fd].text[lines[fd].n] = 0;
    __android_log_write(fd == 2 ? ANDROID_LOG_ERROR : ANDROID_LOG_INFO, TAG, lines[fd].text);
    lines[fd].n = 0;
}

int64_t iyi_android_write(int32_t fd, const void *buffer, int64_t count) {
    if (fd != 1 && fd != 2) {
        ssize_t n = write(fd, buffer, (size_t)count);
        return n < 0 ? -(int64_t)errno : n;
    }
    for (int64_t i = 0; i < count; i++) {
        char c = ((const char *)buffer)[i];
        if (c == '\n') put_line(fd);
        else {
            lines[fd].text[lines[fd].n++] = c;
            if (lines[fd].n == sizeof lines[fd].text - 1) put_line(fd);
        }
    }
    return count;
}

int64_t iyi_android_read(int32_t fd, void *buffer, int64_t count) {
    ssize_t n = read(fd, buffer, (size_t)count);
    return n < 0 ? -(int64_t)errno : n;
}

int64_t iyi_android_open(const char *path, int32_t how, int32_t perm) {
    int flags = O_CLOEXEC | ((how & 3) == 3 ? O_RDWR : how & 2 ? O_WRONLY : O_RDONLY);
    if (how & 4) flags |= O_CREAT;
    if (how & 8) flags |= O_TRUNC;
    if (how & 16) flags |= O_APPEND;
    int fd = open(path, flags, perm);
    return fd < 0 ? -(int64_t)errno : fd;
}

void iyi_android_close(int64_t fd) { close((int)fd); }
int64_t iyi_android_unlink(const char *path) { return unlink(path) ? -(int64_t)errno : 0; }
void iyi_android_random(void *buffer, int32_t count) { arc4random_buf(buffer, (size_t)count); }

int64_t iyi_android_getcwd(char *buffer, int64_t size) { return getcwd(buffer, (size_t)size) ? (int64_t)strlen(buffer) : -1; }

uint64_t iyi_android_clock(int32_t id) {
    struct timespec t;
    clock_gettime(id ? CLOCK_MONOTONIC : CLOCK_REALTIME, &t);
    return (uint64_t)t.tv_sec * 1000000000u + (uint64_t)t.tv_nsec;
}

/* A panic has said why on the error stream. An app cannot end with a status, and exit() would run destructors under
   the threads of the runtime, so it ends as a crash the system reports. */
__attribute__((noreturn)) void iyi_android_exit(int32_t status) {
    put_line(1);
    put_line(2);
    __android_log_print(ANDROID_LOG_FATAL, TAG, "İyi code ended the program (%d)", status);
    abort();
}

__attribute__((noreturn)) void iyi_android_fatal(const char *why) {
    __android_log_write(ANDROID_LOG_FATAL, TAG, why);
    abort();
}
