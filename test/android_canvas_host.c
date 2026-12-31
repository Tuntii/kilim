#include <stdint.h>

static int32_t words[65536];
static int forgotten[64];
static int wakes;
void kilim_android_wake(void) { wakes++; }
int32_t android_test_wakes(void) { return wakes; }
int32_t *kilim_android_room(int32_t n) { (void)n; return words; }
void kilim_android_font(int32_t n, float px, int32_t b, int32_t i, int32_t f) { (void)n; (void)px; (void)b; (void)i; (void)f; }
float kilim_android_ascent(int32_t n) { (void)n; return 10; }
float kilim_android_descent(int32_t n) { (void)n; return 3; }
void kilim_android_text(int32_t n, const uint8_t *s, int32_t len) { (void)n; (void)s; (void)len; }
float kilim_android_width(int32_t n, int32_t f) { (void)n; (void)f; return 10; }
void kilim_android_image(int32_t n, int32_t w, int32_t h, const uint8_t *p) { (void)n; (void)w; (void)h; (void)p; }
void kilim_android_forget(int32_t n) { if (n >= 0 && n < 64) forgotten[n]++; }
int32_t android_test_forgot(int32_t n) { return forgotten[n]; }
