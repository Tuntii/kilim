/*
 * Android platform bridge between KilimView.kt and the İyi side of Kilim (kilim-android/ui).
 *
 * Java calls in with what the user did and asks for frames; İyi calls out for fonts, texts,
 * widths and pictures, and for the host's command/ask channel. Everything runs on the UI thread.
 *
 * Adapted from an experimental Kilim Android port. JNI symbols are registered by
 * JNI_OnLoad + RegisterNatives, and host functions are named kilim_host_*.
 */
#include <android/log.h>
#include <jni.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "iyi_gc.h"

extern void iyi_library_main(int32_t argc, char **argv);
extern void iyi_android_fatal(const char *why) __attribute__((noreturn));

/* Implemented by the app's İyi UI module. */
extern void kilim_app_start(int32_t w, int32_t h, float density, float text, int32_t mode);
extern void kilim_app_surface(int32_t w, int32_t h, float density, float text, int32_t mode, float l, float t, float r, float b);
extern int32_t kilim_app_draw(int64_t now);
extern int32_t kilim_app_due(int64_t now);
extern void kilim_app_touch(int32_t action, float x, float y, int64_t t);
extern void kilim_app_wheel(float x, float y, float dx, float dy);
extern void kilim_app_hover(float x, float y, int32_t in);
extern int32_t kilim_app_key(int32_t key, int32_t mods, int32_t repeat, int64_t t);
extern void kilim_app_text(const char *s, int32_t n);
extern void kilim_app_preedit(const char *s, int32_t n);
extern void kilim_app_message(const uint8_t *s, int32_t n);
extern int32_t kilim_app_field(int32_t what);
extern int32_t kilim_app_spoken(uint8_t **out);
extern int32_t kilim_app_spoken_act(int32_t id, int32_t action, const char *s, int32_t n);
extern int32_t kilim_app_state(uint8_t *out, int32_t cap);
extern void kilim_app_restore(const uint8_t *bytes, int32_t n);

static JNIEnv *env_;
static jclass host;
static JavaVM *wake_vm;
static jclass wake_class;
static jmethodID wake_method;
static struct { jmethodID font, ascent, descent, text, width, image, forget, send, ask; } to;
static int32_t *list;
static int32_t room;

/* This callback may arrive on any native thread. Never reuse the UI thread's JNIEnv. */
void kilim_android_wake(void) {
    if (!wake_vm || !wake_class || !wake_method) return;
    JNIEnv *env = NULL;
    int attached = 0;
    jint status = (*wake_vm)->GetEnv(wake_vm, (void **)&env, JNI_VERSION_1_6);
    if (status == JNI_EDETACHED) {
        if ((*wake_vm)->AttachCurrentThread(wake_vm, &env, NULL) != JNI_OK) return;
        attached = 1;
    } else if (status != JNI_OK || !env) return;
    (*env)->CallStaticVoidMethod(env, wake_class, wake_method);
    if ((*env)->ExceptionCheck(env)) {
        (*env)->ExceptionDescribe(env);
        (*env)->ExceptionClear(env);
    }
    if (attached) (*wake_vm)->DetachCurrentThread(wake_vm);
}

static void checked(const char *where) {
    if (!env_) return;
    if (!(*env_)->ExceptionCheck(env_)) return;
    (*env_)->ExceptionDescribe(env_);
    iyi_android_fatal(where);
}

/* ---------------------------------------------------------------- İyi calls out */

int32_t *kilim_android_room(int32_t words) {
    if (words <= 0) iyi_android_fatal("kilim: empty frame buffer");
    if (words > room) {
        int32_t *grown = realloc(list, (size_t)words * sizeof(int32_t) * 2);
        if (!grown) iyi_android_fatal("no memory for a frame");
        list = grown;
        room = words * 2;
    }
    return list;
}

void kilim_android_font(int32_t n, float px, int32_t bold, int32_t italic, int32_t face) {
    (*env_)->CallStaticVoidMethod(env_, host, to.font, n, px, (jboolean)(bold != 0), (jboolean)(italic != 0), face);
    checked("font");
}

float kilim_android_ascent(int32_t font) { return (*env_)->CallStaticFloatMethod(env_, host, to.ascent, font); }
float kilim_android_descent(int32_t font) { return (*env_)->CallStaticFloatMethod(env_, host, to.descent, font); }

/* Decodes UTF-8 including characters past U+FFFF into UTF-16 for Java; Java's own decoder
 * differs on a few malformed sequences and cannot represent the full range in one unit. */
static jstring java_string(const char *bytes, int32_t n) {
    jchar few[256], *u = n <= 256 ? few : malloc((size_t)n * sizeof(jchar));
    if (!u) iyi_android_fatal("no memory for a text");
    jsize m = 0;
    for (int32_t i = 0; i < n;) {
        uint32_t c = (uint8_t)bytes[i++];
        int more = c < 0x80 ? 0 : c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : c >= 0xC0 ? 1 : -1;
        if (more < 0 || i + more > n) {
            u[m++] = (jchar)0xFFFD;
            continue;
        }
        if (more) c &= 0x3F >> more;
        while (more--) c = (c << 6) | ((uint8_t)bytes[i++] & 0x3F);
        if (c >= 0x10000) {
            c -= 0x10000;
            u[m++] = (jchar)(0xD800 | (c >> 10));
            u[m++] = (jchar)(0xDC00 | (c & 0x3FF));
        } else u[m++] = (jchar)c;
    }
    jstring s = (*env_)->NewString(env_, u, m);
    if (u != few) free(u);
    return s;
}

void kilim_android_text(int32_t n, const char *bytes, int32_t count) {
    jstring s = java_string(bytes, count);
    (*env_)->CallStaticVoidMethod(env_, host, to.text, n, s);
    (*env_)->DeleteLocalRef(env_, s);
    checked("text");
}

float kilim_android_width(int32_t text, int32_t font) {
    float w = (*env_)->CallStaticFloatMethod(env_, host, to.width, text, font);
    checked("width");
    return w;
}

void kilim_android_image(int32_t n, int32_t w, int32_t h, const uint8_t *bgra) {
    size_t size = (size_t)w * (size_t)h * 4;
    uint8_t *rgba = malloc(size ? size : 1);
    if (!rgba) iyi_android_fatal("no memory for a picture");
    for (size_t i = 0; i < size; i += 4) {
        rgba[i] = bgra[i + 2];
        rgba[i + 1] = bgra[i + 1];
        rgba[i + 2] = bgra[i];
        rgba[i + 3] = bgra[i + 3];
    }
    jobject pixels = (*env_)->NewDirectByteBuffer(env_, rgba, (jlong)size);
    (*env_)->CallStaticVoidMethod(env_, host, to.image, n, w, h, pixels);
    (*env_)->DeleteLocalRef(env_, pixels);
    free(rgba);
    checked("image");
}

void kilim_android_forget(int32_t n) { (*env_)->CallStaticVoidMethod(env_, host, to.forget, n); }

/* The app's command/ask channel; the UI module declares these as C functions. */
void kilim_host_send(const uint8_t *bytes, int32_t n) {
    jbyteArray a = (*env_)->NewByteArray(env_, n);
    if (!a) iyi_android_fatal("no memory for a command");
    (*env_)->SetByteArrayRegion(env_, a, 0, n, (const jbyte *)bytes);
    (*env_)->CallStaticVoidMethod(env_, host, to.send, a);
    (*env_)->DeleteLocalRef(env_, a);
    checked("send");
}

int32_t kilim_host_ask(const uint8_t *bytes, int32_t n, uint8_t **answer) {
    static uint8_t *kept;
    static jsize kept_room;
    jbyteArray q = (*env_)->NewByteArray(env_, n);
    if (!q) iyi_android_fatal("no memory for a question");
    (*env_)->SetByteArrayRegion(env_, q, 0, n, (const jbyte *)bytes);
    jbyteArray a = (*env_)->CallStaticObjectMethod(env_, host, to.ask, q);
    checked("ask");
    (*env_)->DeleteLocalRef(env_, q);
    if (!a) {
        *answer = kept ? kept : (uint8_t *)"";
        return 0;
    }
    jsize size = (*env_)->GetArrayLength(env_, a);
    if (size > kept_room) {
        uint8_t *grown = realloc(kept, (size_t)size * 2 + 1);
        if (!grown) iyi_android_fatal("no memory for an answer");
        kept = grown;
        kept_room = size * 2 + 1;
    }
    if (size) (*env_)->GetByteArrayRegion(env_, a, 0, size, (jbyte *)kept);
    (*env_)->DeleteLocalRef(env_, a);
    *answer = kept;
    return size;
}

/* ---------------------------------------------------------------- Java calls in */

static void with_bytes(JNIEnv *env, jbyteArray a, void (*use)(const char *, int32_t)) {
    env_ = env;
    jsize n = (*env)->GetArrayLength(env, a);
    char few[512], *s = n < (jsize)sizeof few ? few : malloc((size_t)n + 1);
    if (!s) iyi_android_fatal("no memory for a message");
    (*env)->GetByteArrayRegion(env, a, 0, n, (jbyte *)s);
    use(s, n);
    if (s != few) free(s);
}

static void as_message(const char *s, int32_t n) { kilim_app_message((const uint8_t *)s, n); }

static JNIEXPORT void JNICALL j_start(JNIEnv *env, jclass me, jint w, jint h, jfloat density, jfloat text, jint mode) {
    static char *argv[] = {(char *)"kilim", NULL};
    env_ = env;
    if (!host) {
        host = (*env)->NewGlobalRef(env, me);
        if (!host) iyi_android_fatal("no KilimNative class");
#define FIND(name, sig) to.name = (*env)->GetStaticMethodID(env, me, #name, sig); \
        if (!to.name) { checked("a method KilimNative has not"); iyi_android_fatal(#name); }
        FIND(font, "(IFZZI)V");
        FIND(ascent, "(I)F");
        FIND(descent, "(I)F");
        FIND(text, "(ILjava/lang/String;)V");
        FIND(width, "(II)F");
        FIND(image, "(IIILjava/nio/ByteBuffer;)V");
        FIND(forget, "(I)V");
        FIND(send, "([B)V");
        FIND(ask, "([B)[B");
#undef FIND
        iyi_library_main(1, argv);
    }
    kilim_app_start(w, h, density, text, mode);
}

static JNIEXPORT void JNICALL j_surface(JNIEnv *env, jclass me, jint w, jint h, jfloat d, jfloat text, jint mode, jfloat l, jfloat t, jfloat r, jfloat b) {
    (void)me;
    env_ = env;
    kilim_app_surface(w, h, d, text, mode, l, t, r, b);
}

static JNIEXPORT jint JNICALL j_draw(JNIEnv *env, jclass me, jlong now) {
    (void)me;
    env_ = env;
    return kilim_app_draw(now);
}

static JNIEXPORT void JNICALL j_copy(JNIEnv *env, jclass me, jintArray into, jint n) {
    (void)me;
    if (!into || n <= 0 || !list) return;
    if (n > room) n = room;
    (*env)->SetIntArrayRegion(env, into, 0, n, list);
}

static JNIEXPORT jint JNICALL j_due(JNIEnv *env, jclass me, jlong now) {
    (void)me;
    env_ = env;
    return kilim_app_due(now);
}

static JNIEXPORT void JNICALL j_touch(JNIEnv *env, jclass me, jint action, jfloat x, jfloat y, jlong t) {
    (void)me;
    env_ = env;
    kilim_app_touch(action, x, y, t);
}

static JNIEXPORT void JNICALL j_wheel(JNIEnv *env, jclass me, jfloat x, jfloat y, jfloat dx, jfloat dy) {
    (void)me;
    env_ = env;
    kilim_app_wheel(x, y, dx, dy);
}

static JNIEXPORT void JNICALL j_hover(JNIEnv *env, jclass me, jfloat x, jfloat y, jboolean in) {
    (void)me;
    env_ = env;
    kilim_app_hover(x, y, in);
}

static JNIEXPORT jboolean JNICALL j_key(JNIEnv *env, jclass me, jint key, jint mods, jint repeat, jlong t) {
    (void)me;
    env_ = env;
    return kilim_app_key(key, mods, repeat, t) != 0;
}

static JNIEXPORT void JNICALL j_type(JNIEnv *env, jclass me, jbyteArray a) { (void)me; with_bytes(env, a, kilim_app_text); }
static JNIEXPORT void JNICALL j_preedit(JNIEnv *env, jclass me, jbyteArray a) { (void)me; with_bytes(env, a, kilim_app_preedit); }
static JNIEXPORT void JNICALL j_message(JNIEnv *env, jclass me, jbyteArray a) { (void)me; with_bytes(env, a, as_message); }

static JNIEXPORT jint JNICALL j_field(JNIEnv *env, jclass me, jint what) {
    (void)me;
    env_ = env;
    return kilim_app_field(what);
}

static JNIEXPORT jbyteArray JNICALL j_spoken(JNIEnv *env, jclass me) {
    (void)me;
    env_ = env;
    uint8_t *bytes = NULL;
    int32_t n = kilim_app_spoken(&bytes);
    if (n < 0) n = 0;
    jbyteArray a = (*env)->NewByteArray(env, n);
    if (a && n > 0) (*env)->SetByteArrayRegion(env, a, 0, n, (const jbyte *)bytes);
    return a;
}

static JNIEXPORT jboolean JNICALL j_spokenAct(JNIEnv *env, jclass me, jint id, jint action, jbyteArray text) {
    (void)me;
    env_ = env;
    char s[4096];
    jsize n = text ? (*env)->GetArrayLength(env, text) : 0;
    if (n > (jsize)sizeof s) n = sizeof s;
    if (n) (*env)->GetByteArrayRegion(env, text, 0, n, (jbyte *)s);
    return kilim_app_spoken_act(id, action, s, n) != 0;
}

static JNIEXPORT jbyteArray JNICALL j_state(JNIEnv *env, jclass me) {
    (void)me;
    env_ = env;
    uint8_t buf[4096];
    int32_t n = kilim_app_state(buf, (int32_t)sizeof buf);
    if (n < 0) n = 0;
    if (n > (int32_t)sizeof buf) n = (int32_t)sizeof buf;
    jbyteArray a = (*env)->NewByteArray(env, n);
    if (a && n > 0) (*env)->SetByteArrayRegion(env, a, 0, n, (const jbyte *)buf);
    return a;
}

static JNIEXPORT void JNICALL j_restore(JNIEnv *env, jclass me, jbyteArray a) {
    (void)me;
    env_ = env;
    if (!a) return;
    jsize n = (*env)->GetArrayLength(env, a);
    if (n <= 0 || n > 4096) return;
    char buf[4096];
    (*env)->GetByteArrayRegion(env, a, 0, n, (jbyte *)buf);
    kilim_app_restore((const uint8_t *)buf, n);
}

static JNIEXPORT jboolean JNICALL j_idle(JNIEnv *env, jclass me) {
    (void)env;
    (void)me;
    return iyi_gc_idle() != 0;
}

static JNIEXPORT void JNICALL j_heap(JNIEnv *env, jclass me, jlongArray into) {
    (void)me;
    struct iyi_gc_stats s = iyi_gc_read_stats();
    jlong v[] = {(jlong)s.collections, (jlong)s.total_ns, (jlong)s.longest_ns, (jlong)s.last_ns, (jlong)s.live, (jlong)s.mapped};
    if (into && (*env)->GetArrayLength(env, into) >= 6) (*env)->SetLongArrayRegion(env, into, 0, 6, v);
}

static JNIEXPORT jstring JNICALL j_machine(JNIEnv *env, jclass me) {
    (void)me;
#if defined(__aarch64__)
    return (*env)->NewStringUTF(env, "arm64-v8a");
#elif defined(__arm__)
    return (*env)->NewStringUTF(env, "armeabi-v7a");
#elif defined(__x86_64__)
    return (*env)->NewStringUTF(env, "x86_64");
#else
    return (*env)->NewStringUTF(env, "x86");
#endif
}

static const JNINativeMethod METHODS[] = {
    {"start", "(IIFFI)V", (void *)j_start},
    {"surface", "(IIFFIFFFF)V", (void *)j_surface},
    {"draw", "(J)I", (void *)j_draw},
    {"copy", "([II)V", (void *)j_copy},
    {"due", "(J)I", (void *)j_due},
    {"touch", "(IFFJ)V", (void *)j_touch},
    {"wheel", "(FFFF)V", (void *)j_wheel},
    {"hover", "(FFZ)V", (void *)j_hover},
    {"key", "(IIIJ)Z", (void *)j_key},
    {"type", "([B)V", (void *)j_type},
    {"preedit", "([B)V", (void *)j_preedit},
    {"message", "([B)V", (void *)j_message},
    {"field", "(I)I", (void *)j_field},
    {"spoken", "()[B", (void *)j_spoken},
    {"spokenAct", "(II[B)Z", (void *)j_spokenAct},
    {"state", "()[B", (void *)j_state},
    {"restore", "([B)V", (void *)j_restore},
    {"idle", "()Z", (void *)j_idle},
    {"heap", "([J)V", (void *)j_heap},
    {"machine", "()Ljava/lang/String;", (void *)j_machine},
};

JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM *vm, void *reserved) {
    (void)reserved;
    JNIEnv *env = NULL;
    if ((*vm)->GetEnv(vm, (void **)&env, JNI_VERSION_1_6) != JNI_OK || !env) return JNI_ERR;
    jclass cls = (*env)->FindClass(env, "dev/iyi/android/kilim/KilimNative");
    if (!cls) return JNI_ERR;
    wake_class = (*env)->NewGlobalRef(env, cls);
    wake_method = (*env)->GetStaticMethodID(env, cls, "wake", "()V");
    if (!wake_class || !wake_method) return JNI_ERR;
    wake_vm = vm;
    if ((*env)->RegisterNatives(env, cls, METHODS, (jint)(sizeof METHODS / sizeof METHODS[0])) != 0) {
        (*env)->DeleteLocalRef(env, cls);
        return JNI_ERR;
    }
    (*env)->DeleteLocalRef(env, cls);
    return JNI_VERSION_1_6;
}
