plugins {
    id("com.android.library")
}

android {
    namespace = "dev.iyi.android.kilim"
    compileSdk { version = release(37) { minorApiLevel = 2 } }
    ndkVersion = "27.2.12479018"
    defaultConfig { minSdk = 24 }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
dependencies {
    api("androidx.core:core-ktx:1.20.0")
    api("androidx.customview:customview:1.2.0")
}
