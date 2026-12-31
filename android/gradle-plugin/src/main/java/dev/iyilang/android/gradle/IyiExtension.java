package dev.iyilang.android.gradle;

import org.gradle.api.file.ConfigurableFileCollection;
import org.gradle.api.file.DirectoryProperty;
import org.gradle.api.file.RegularFileProperty;
import org.gradle.api.provider.ListProperty;
import org.gradle.api.provider.Property;

/**
 * The {@code iyi { }} DSL of the experimental Android integration.
 *
 * <pre>
 * iyi {
 *     sourceDirectory.set(file("src/main/iyi"))
 *     entry.set("entry.iyi")
 *     prelude.set("compute")
 *     libraryName.set("compute")
 *     minimumApi.set(24)
 *     abis.set(listOf("arm64-v8a", "x86_64"))
 * }
 * </pre>
 */
public abstract class IyiExtension {
    /** Directory holding the entry file and the local İyi modules. */
    public abstract DirectoryProperty getSourceDirectory();

    /** Entry file name relative to sourceDirectory. Default "entry.iyi". */
    public abstract Property<String> getEntry();

    /** Prelude module to pass to --prelude. Empty: the compiler's default. */
    public abstract Property<String> getPrelude();

    /** Extra roots added to IYI_PATH (for example the Kilim runtime/engine/ui directories). */
    public abstract ConfigurableFileCollection getIncludePaths();

    /** C sources compiled and linked beside the İyi object (JNI adapter or platform glue). */
    public abstract ConfigurableFileCollection getCSources();

    /** Output library name, without the lib prefix or .so suffix. */
    public abstract Property<String> getLibraryName();

    /** Android ABI list: arm64-v8a, armeabi-v7a, x86_64, x86. */
    public abstract ListProperty<String> getAbis();

    /** Minimum Android API level passed to the NDK target triple. */
    public abstract Property<Integer> getMinimumApi();

    /** NDK version under the SDK's ndk directory. */
    public abstract Property<String> getNdkVersion();

    /** Optional explicit clang path; resolved from the SDK and ndkVersion when absent. */
    public abstract RegularFileProperty getClang();

    /** iyi 0.22.0-compatible compiler executable for arm64/x86_64/x86. */
    public abstract RegularFileProperty getCompiler();

    /**
     * Optional Linux compiler path for armeabi-v7a when the host compiler lacks the LLVM ARM
     * backend (the Windows release). On Windows it is a path inside WSL (for example
     * /opt/iyi/bin/iyi) and is invoked through WSL.
     */
    public abstract Property<String> getArmv7Compiler();

    /** WSL distribution used with armv7Compiler. Default Ubuntu-24.04. */
    public abstract Property<String> getArmv7Distro();

    /** Extra flags passed to `iyi build` before --target (for example -Drelease). */
    public abstract ListProperty<String> getCompilerFlags();

    /** Extra flags passed to the NDK clang link step (for example -llog). */
    public abstract ListProperty<String> getLinkFlags();

    /** Pass --release and -O2 to the compiler/linker where supported. Default true. */
    public abstract Property<Boolean> getRelease();

    /** Strip debug symbols from the final shared library. Default false. */
    public abstract Property<Boolean> getStripSymbols();
}
