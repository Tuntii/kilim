# Experimental Android host

This folder contains the Kotlin View, JNI bridge, an experimental İyi 0.22.0 runtime
and a small independent demo. The host draws the current Kilim sources in `../kilim`;
the Gradle build stages them without maintaining a second engine copy.

Requirements: JDK 17, Android SDK platform 37.2, NDK 27.2.12479018, and the İyi 0.22.0
compiler. Point `ANDROID_HOME` at the SDK or set `sdk.dir` in an untracked
`android/local.properties`. From this directory:

```sh
./gradlew :demo:assembleDebug -Piyi.compiler=/path/to/iyi
python3 smoke.py --serial emulator-5554
```

The demo is an original counter with a title, two buttons and an accessibility tree;
it contains no application data or media assets. `kilim.abis` defaults to `x86_64`
for emulators and may be set to a comma-separated ABI list supported by the compiler.

## Threading and lifetime

The bundled conservative collector and managed İyi objects are **single-threaded**.
All Kilim calls must run on the Android UI thread. In particular, do not use
`AndroidWindow.inbox` from a worker with this runtime. A Kotlin worker (or a native
worker through Kotlin) can use `KilimView.postMessage`, which copies bytes and posts to the UI thread before it
calls into İyi. The application must implement `kilim_app_message`; the demo displays
messages sent by its test activity. `kilim_android_wake` attaches a native caller to the JVM if needed and posts
an invalidation to the active View. This wake alone does not make managed objects safe
to use from workers.

The current bridge hosts one process-wide Kilim instance. It has not been validated
for multiple simultaneous views, teardown/reinitialization, or real devices. Native
file dialogs and the system clipboard are not yet implemented.

## Provenance

The Android bridge is adapted from an experimental Kilim Android host. The runtime is
based on İyi 0.22.0; `runtime/` holds only the changed files and the build combines them
with the matching compiler's sources. Its license and notices are in `runtime/`. The Kilim engine and
its license are at the repository root. `native/iyi_gc.c` and `native/iyi_android.c`
are Android-specific support code. Review their threading and garbage collection
constraints before using this experimental runtime in an application.
