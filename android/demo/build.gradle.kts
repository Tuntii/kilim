plugins {
    id("com.android.application")
    id("dev.iyilang.android")
}
android {
    namespace = "org.kilim.demo"
    compileSdk { version = release(37) { minorApiLevel = 2 } }
    defaultConfig {
        applicationId = "org.kilim.demo"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "0.1"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
dependencies { implementation(project(":host")) }

val iyiCompiler = file(providers.gradleProperty("iyi.compiler").orNull ?: "iyi-not-configured")
val stageKilim = tasks.register<Sync>("stageKilim") {
    duplicatesStrategy = DuplicatesStrategy.INCLUDE
    from(iyiCompiler.parentFile.parentFile.resolve("share/iyi/src")) { include("iyi/**", "std/**") }
    from(file("../runtime")) { include("iyi/**", "std/**") }
    from(file("../../kilim")) { into("kilim") }
    from(file("../../assets/fonts")) { into("assets/fonts") }
    into(layout.buildDirectory.dir("kilim-source"))
}
tasks.matching { it.name.startsWith("compileIyi") }.configureEach { dependsOn(stageKilim) }
iyi {
    sourceDirectory.set(file("ui"))
    entry.set("main.iyi")
    prelude.set("")
    includePaths.from(layout.buildDirectory.dir("kilim-source"), file("ui"))
    cSources.from(file("../native/kilim_android.c"), file("../native/iyi_android.c"), file("../native/iyi_gc.c"))
    libraryName.set("kilim")
    abis.set((providers.gradleProperty("kilim.abis").orNull ?: "x86_64").split(","))
    minimumApi.set(24)
    ndkVersion.set("27.2.12479018")
    compiler.set(iyiCompiler)
    compilerFlags.add("-Dgc_boehm")
    compilerFlags.add("-Drelease")
    linkFlags.add("-llog")
    release.set(true)
    stripSymbols.set(false)
}
