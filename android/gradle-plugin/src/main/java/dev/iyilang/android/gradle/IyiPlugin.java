package dev.iyilang.android.gradle;

import com.android.build.api.variant.AndroidComponentsExtension;
import com.android.build.api.variant.Variant;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.util.List;
import java.util.Properties;
import org.gradle.api.GradleException;
import org.gradle.api.Plugin;
import org.gradle.api.Project;
import org.gradle.api.file.Directory;
import org.gradle.api.file.RegularFile;
import org.gradle.api.provider.Provider;
import org.gradle.api.tasks.TaskProvider;

/**
 * Experimental Android integration for İyi 0.22.0 modules.
 *
 * Applies beside {@code com.android.application} or {@code com.android.library}, registers the
 * {@code iyi { }} extension, compiles the entry module for every ABI in the extension and adds
 * the generated jniLibs directory to every Android variant through the AGP Variant API.
 */
public class IyiPlugin implements Plugin<Project> {
    @Override
    @SuppressWarnings({"unchecked", "rawtypes"})
    public void apply(Project project) {
        IyiExtension ext = project.getExtensions().create("iyi", IyiExtension.class);
        ext.getEntry().convention("entry.iyi");
        ext.getPrelude().convention("");
        ext.getLibraryName().convention("iyi_module");
        ext.getAbis().convention(List.of("arm64-v8a", "x86_64"));
        ext.getMinimumApi().convention(24);
        ext.getNdkVersion().convention("27.2.12479018");
        ext.getArmv7Distro().convention("Ubuntu-24.04");
        ext.getCompilerFlags().convention(List.of());
        ext.getLinkFlags().convention(List.of());
        ext.getRelease().convention(true);
        ext.getStripSymbols().convention(false);
        ext.getIncludePaths().setFrom(project.files());
        ext.getCSources().setFrom(project.files());

        String prop = stringProperty(project, "iyi.compiler");
        if (prop != null) ext.getCompiler().set(project.file(prop));
        String armv7 = stringProperty(project, "iyi.armv7Compiler");
        if (armv7 != null) ext.getArmv7Compiler().set(armv7);
        String armv7Distro = stringProperty(project, "iyi.armv7Distro");
        if (armv7Distro != null) ext.getArmv7Distro().set(armv7Distro);

        AndroidComponentsExtension components = project.getExtensions().getByType(AndroidComponentsExtension.class);
        components.onVariants(components.selector().all(), variantObj -> {
            Variant variant = (Variant) variantObj;
            String name = "compileIyi" + capitalize(variant.getName());
            TaskProvider<IyiCompileTask> task = project.getTasks().register(name, IyiCompileTask.class, t -> {
                t.setGroup("iyi");
                t.setDescription("Compile İyi sources and link lib" + ext.getLibraryName().get() + ".so per ABI");
                t.getCompiler().set(ext.getCompiler());
                t.getArmv7Compiler().set(ext.getArmv7Compiler());
                t.getArmv7Distro().set(ext.getArmv7Distro());
                t.getPrelude().set(ext.getPrelude());
                t.getEntry().set(ext.getEntry());
                t.getLibraryName().set(ext.getLibraryName());
                t.getAbis().set(ext.getAbis());
                t.getMinimumApi().set(ext.getMinimumApi());
                t.getCompilerFlags().set(ext.getCompilerFlags());
                t.getLinkFlags().set(ext.getLinkFlags());
                t.getRelease().set(ext.getRelease());
                t.getStripSymbols().set(ext.getStripSymbols());
                t.getIncludePaths().from(ext.getIncludePaths());
                t.getCSources().from(ext.getCSources());
                t.getSources().from(project.fileTree(ext.getSourceDirectory().get().getAsFile(), f -> {
                    f.include("**/*.iyi");
                }));
                for (File inc : ext.getIncludePaths()) {
                    t.getSources().from(project.fileTree(inc, f -> {
                        f.include("**/*.iyi");
                    }));
                }
                t.getSources().from(ext.getCSources());
                File clang = resolveClang(project, ext.getNdkVersion().get(), ext.getClang().isPresent() ? ext.getClang().get().getAsFile() : null);
                t.getClang().set(clang);
                t.getOutputDir().set(project.getLayout().getBuildDirectory().dir("generated/iyi/" + variant.getName() + "/jniLibs"));
            });
            variant.getSources().getJniLibs().addGeneratedSourceDirectory(task, IyiCompileTask::getOutputDir);
        });
    }

    private static String capitalize(String s) {
        if (s == null || s.isEmpty()) return s;
        return Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    private static String stringProperty(Project project, String name) {
        if (project.hasProperty(name)) {
            Object v = project.property(name);
            return v == null ? null : v.toString();
        }
        String env = System.getenv(name.toUpperCase().replace('.', '_'));
        return env == null || env.isBlank() ? null : env;
    }

    private static File resolveClang(Project project, String ndkVersion, File explicit) {
        if (explicit != null) {
            if (!explicit.exists()) throw new GradleException("iyi: configured clang does not exist: " + explicit);
            return explicit;
        }
        File sdk = sdkDirectory(project);
        if (sdk == null) {
            throw new GradleException("iyi: Android SDK not found. Set sdk.dir in local.properties or ANDROID_SDK_ROOT/ANDROID_HOME.");
        }
        String os = System.getProperty("os.name", "").toLowerCase();
        String host = os.contains("win") ? "windows-x86_64" : os.contains("mac") ? "darwin-x86_64" : "linux-x86_64";
        String exe = os.contains("win") ? "clang.exe" : "clang";
        File clang = new File(sdk, "ndk/" + ndkVersion + "/toolchains/llvm/prebuilt/" + host + "/bin/" + exe);
        if (!clang.exists()) {
            throw new GradleException("iyi: NDK " + ndkVersion + " clang not found at " + clang +
                    ". Install NDK " + ndkVersion + " or set iyi.ndkVersion / iyi.clang.");
        }
        return clang;
    }

    private static File sdkDirectory(Project project) {
        File local = project.getRootProject().file("local.properties");
        if (local.exists()) {
            Properties p = new Properties();
            try (FileInputStream in = new FileInputStream(local)) {
                p.load(in);
                String dir = p.getProperty("sdk.dir");
                if (dir != null && !dir.isBlank()) return new File(dir.replace("\\\\", "\\"));
            } catch (IOException ignored) {
                // fall through to environment
            }
        }
        for (String key : new String[]{"ANDROID_SDK_ROOT", "ANDROID_HOME"}) {
            String env = System.getenv(key);
            if (env != null && !env.isBlank()) return new File(env);
        }
        return null;
    }
}
