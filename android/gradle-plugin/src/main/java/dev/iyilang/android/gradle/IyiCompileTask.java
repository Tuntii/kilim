package dev.iyilang.android.gradle;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import javax.inject.Inject;
import org.gradle.api.DefaultTask;
import org.gradle.api.GradleException;
import org.gradle.api.file.ConfigurableFileCollection;
import org.gradle.api.file.DirectoryProperty;
import org.gradle.api.file.RegularFileProperty;
import org.gradle.api.provider.ListProperty;
import org.gradle.api.provider.Property;
import org.gradle.api.tasks.Input;
import org.gradle.api.tasks.InputFile;
import org.gradle.api.tasks.InputFiles;
import org.gradle.api.tasks.Optional;
import org.gradle.api.tasks.OutputDirectory;
import org.gradle.api.tasks.PathSensitive;
import org.gradle.api.tasks.PathSensitivity;
import org.gradle.api.tasks.TaskAction;
import org.gradle.process.ExecOperations;

/**
 * Compiles one İyi entry module per ABI and links it with the NDK Clang into
 * {@code <output>/<abi>/lib<name>.so}. Every output is isolated per ABI; the task is
 * cacheable/up-to-date on compiler, NDK, sources, include paths, C sources and DSL inputs.
 */
public abstract class IyiCompileTask extends DefaultTask {
    private static final Map<String, String> TARGETS = new HashMap<>();
    static {
        TARGETS.put("arm64-v8a", "aarch64-linux-android");
        TARGETS.put("armeabi-v7a", "armv7a-linux-androideabi");
        TARGETS.put("x86_64", "x86_64-linux-android");
        TARGETS.put("x86", "i686-linux-android");
    }

    @InputFile
    @PathSensitive(PathSensitivity.NAME_ONLY)
    public abstract RegularFileProperty getCompiler();

    @Input
    @Optional
    public abstract Property<String> getArmv7Compiler();

    @Input
    public abstract Property<String> getArmv7Distro();

    @InputFile
    @PathSensitive(PathSensitivity.NAME_ONLY)
    public abstract RegularFileProperty getClang();

    @InputFiles
    @PathSensitive(PathSensitivity.RELATIVE)
    public abstract ConfigurableFileCollection getSources();

    @InputFiles
    @PathSensitive(PathSensitivity.RELATIVE)
    public abstract ConfigurableFileCollection getIncludePaths();

    @InputFiles
    @PathSensitive(PathSensitivity.RELATIVE)
    public abstract ConfigurableFileCollection getCSources();

    @Input
    @Optional
    public abstract Property<String> getPrelude();

    @Input
    public abstract Property<String> getEntry();

    @Input
    public abstract Property<String> getLibraryName();

    @Input
    public abstract ListProperty<String> getAbis();

    @Input
    public abstract Property<Integer> getMinimumApi();

    @Input
    public abstract ListProperty<String> getCompilerFlags();

    @Input
    public abstract ListProperty<String> getLinkFlags();

    @Input
    public abstract Property<Boolean> getRelease();

    @Input
    public abstract Property<Boolean> getStripSymbols();

    @OutputDirectory
    public abstract DirectoryProperty getOutputDir();

    @Inject
    protected abstract ExecOperations getExec();

    @TaskAction
    public void compile() throws IOException {
        File sourceDir = null;
        for (File f : getSources()) {
            if (f.getName().equals(getEntry().get())) {
                sourceDir = f.getParentFile();
                break;
            }
        }
        if (sourceDir == null) {
            // A source directory that contains no .iyi file listed (empty module): use the first include root.
            sourceDir = getSources().getFiles().stream().filter(File::isDirectory).findFirst()
                    .orElseThrow(() -> new GradleException("iyi: sourceDirectory has no files"));
        }
        File output = getOutputDir().get().getAsFile();
        // The ABI list is an input: a run with fewer ABIs must not keep libraries from an earlier
        // run in the generated jniLibs directory (AGP packages everything it finds there).
        deleteChildren(output);
        output.mkdirs();
        File shareDir = new File(getCompiler().get().getAsFile().getParentFile().getParentFile(), "share/iyi/src");
        String prefix = getArmv7Distro().get();
        for (String abi : getAbis().get()) {
            String target = TARGETS.get(abi);
            if (target == null) {
                throw new GradleException("iyi: unsupported ABI '" + abi + "'. Supported: " + TARGETS.keySet());
            }
            if (abi.equals("armeabi-v7a") && isWindows() && !hasArmv7Compiler()) {
                throw new GradleException("iyi: armeabi-v7a needs a Linux compiler with the LLVM ARM backend. " +
                        "Set iyi.armv7Compiler to /opt/iyi/bin/iyi (WSL) or remove armeabi-v7a from iyi.abis. " +
                        "The Windows iyi 0.22.0 release lacks the ARM backend.");
            }
            compileAbi(abi, target, sourceDir, shareDir, output, prefix);
        }
    }

    private boolean hasArmv7Compiler() {
        if (!getArmv7Compiler().isPresent() || getArmv7Compiler().get().isEmpty()) return false;
        return isWindows() || new File(getArmv7Compiler().get()).exists();
    }

    private static boolean isWindows() {
        return System.getProperty("os.name", "").toLowerCase().contains("win");
    }

    private void compileAbi(String abi, String target, File sourceDir, File shareDir, File output, String distro) throws IOException {
        File work = new File(getTemporaryDir(), abi);
        work.mkdirs();
        String entry = getEntry().get();
        String base = getLibraryName().get();
        // The compiler resolves the entry file against its working directory (and keys its cache
        // by that path), so each ABI works on its own copy in the task's temporary directory.
        File entrySource = new File(sourceDir, entry);
        if (!entrySource.exists()) {
            throw new GradleException("iyi: entry file not found: " + entrySource);
        }
        Files.copy(entrySource.toPath(), new File(work, entry).toPath(), StandardCopyOption.REPLACE_EXISTING);
        boolean arm32 = abi.equals("armeabi-v7a");
        File object = new File(work, base + ".o");
        if (arm32 && isWindows()) {
            compileArmv7OnWindows(abi, target, sourceDir, shareDir, work, entry, base, object, distro);
        } else {
            List<String> cmd = new ArrayList<>();
            cmd.add(getCompiler().get().getAsFile().getPath());
            cmd.add("build");
            cmd.add(entry);
            if (getPrelude().isPresent() && !getPrelude().get().isEmpty()) {
                cmd.add("--prelude=" + getPrelude().get());
            }
            cmd.add("--cross-compile");
            cmd.add("--no-debug");
            if (getRelease().get()) cmd.add("--release");
            cmd.addAll(getCompilerFlags().get());
            cmd.add("--target");
            cmd.add(target);
            if (arm32) {
                cmd.add("--mcpu");
                cmd.add("cortex-a8");
            }
            cmd.add("-o");
            cmd.add(base);
            runCompiler(cmd, work, sourceDir, shareDir, null);
            File made = new File(work, base + ".o");
            if (!made.exists()) {
                throw new GradleException("iyi: compiler did not write " + made + " for " + abi);
            }
            if (!made.equals(object)) {
                Files.move(made.toPath(), object.toPath(), StandardCopyOption.REPLACE_EXISTING);
            }
        }
        link(abi, target, object, work, output);
    }

    private void compileArmv7OnWindows(String abi, String target, File sourceDir, File shareDir, File work, String entry,
                                       String base, File object, String distro) throws IOException {
        String linuxWork = wslPath(work);
        String linuxSource = wslPath(sourceDir);
        String linuxShare = wslPath(shareDir);
        String linuxCompiler = getArmv7Compiler().get().replace('\\', '/');
        List<String> include = new ArrayList<>();
        include.add(linuxSource);
        for (File f : getIncludePaths()) include.add(wslPath(f));
        include.add(linuxShare);
        String path = include.stream().map(IyiCompileTask::shellQuote).collect(Collectors.joining(":"));
        StringBuilder shell = new StringBuilder();
        shell.append("set -e; cd ").append(shellQuote(linuxWork)).append("; ");
        shell.append("export IYI_PATH=").append(path).append("; ");
        shell.append("export IYI_CACHE_DIR=").append(shellQuote(linuxWork + "/cache")).append("; ");
        shell.append("export TMP=").append(shellQuote(linuxWork)).append("; ");
        shell.append(shellQuote(linuxCompiler)).append(" build ").append(shellQuote(entry));
        if (getPrelude().isPresent() && !getPrelude().get().isEmpty()) {
            shell.append(" --prelude=").append(shellQuote(getPrelude().get()));
        }
        shell.append(" --cross-compile --no-debug");
        if (getRelease().get()) shell.append(" --release");
        for (String flag : getCompilerFlags().get()) shell.append(" ").append(shellQuote(flag));
        shell.append(" --target ").append(shellQuote(target)).append(" --mcpu cortex-a8 -o ").append(shellQuote(base));
        List<String> cmd = List.of("wsl.exe", "-d", distro, "--exec", "bash", "-lc", shell.toString());
        getExec().exec(spec -> {
            spec.commandLine(cmd);
            spec.workingDir(work);
        });
        File made = new File(work, base + ".o");
        if (!made.exists()) throw new GradleException("iyi: WSL compiler did not write " + made + " for armeabi-v7a");
    }

    private void runCompiler(List<String> cmd, File work, File sourceDir, File shareDir, String unused) {
        StringBuilder path = new StringBuilder();
        path.append(sourceDir.getAbsolutePath());
        for (File f : getIncludePaths()) path.append(File.pathSeparator).append(f.getAbsolutePath());
        path.append(File.pathSeparator).append(shareDir.getAbsolutePath());
        final String iyiPath = path.toString();
        getExec().exec(spec -> {
            spec.commandLine(cmd);
            spec.workingDir(work);
            spec.environment("IYI_PATH", iyiPath);
            spec.environment("IYI_CACHE_DIR", new File(work, "cache").getAbsolutePath());
            spec.environment("TMP", work.getAbsolutePath());
            spec.environment("TEMP", work.getAbsolutePath());
        });
        File cache = new File(work, "cache");
        // Keep the compiler cache inside the task's temporary directory so clean builds are isolated.
    }

    private void link(String abi, String target, File object, File work, File output) {
        File outDir = new File(output, abi);
        outDir.mkdirs();
        File so = new File(outDir, "lib" + getLibraryName().get() + ".so");
        List<String> cmd = new ArrayList<>();
        cmd.add(getClang().get().getAsFile().getPath());
        cmd.add("--target=" + target + getMinimumApi().get());
        cmd.add("-O2");
        cmd.add("-shared");
        cmd.add("-fPIC");
        cmd.add("-Wall");
        cmd.add("-Wextra");
        cmd.add("-Werror");
        cmd.add("-Wno-override-module");
        StringBuilder ld = new StringBuilder("-Wl,-z,defs,-z,max-page-size=16384,-z,relro,-z,now,-soname,lib");
        ld.append(getLibraryName().get()).append(".so,--gc-sections");
        if (getStripSymbols().get()) ld.append(",-s");
        cmd.add(ld.toString());
        for (File c : getCSources()) cmd.add(c.getAbsolutePath());
        cmd.add(object.getAbsolutePath());
        cmd.addAll(getLinkFlags().get());
        cmd.add("-o");
        cmd.add(so.getAbsolutePath());
        getExec().exec(spec -> {
            spec.commandLine(cmd);
            spec.workingDir(work);
        });
        if (!so.exists()) throw new GradleException("iyi: linker did not write " + so + " for " + abi);
    }

    private static String wslPath(File f) {
        String p = f.getAbsolutePath().replace('\\', '/');
        if (p.length() >= 2 && p.charAt(1) == ':') {
            char drive = Character.toLowerCase(p.charAt(0));
            p = "/mnt/" + drive + p.substring(2);
        }
        return p;
    }

    private static String shellQuote(String s) {
        return "'" + s.replace("'", "'\\''") + "'";
    }

    private static void deleteChildren(File dir) throws IOException {
        if (!dir.exists()) return;
        try (java.util.stream.Stream<Path> walk = Files.walk(dir.toPath())) {
            walk.sorted(java.util.Comparator.reverseOrder()).forEach(p -> {
                if (!p.equals(dir.toPath())) {
                    try { Files.deleteIfExists(p); } catch (IOException e) { throw new RuntimeException(e); }
                }
            });
        } catch (RuntimeException e) {
            if (e.getCause() instanceof IOException) throw (IOException) e.getCause();
            throw e;
        }
    }
}
