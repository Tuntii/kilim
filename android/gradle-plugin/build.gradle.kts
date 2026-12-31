plugins {
    `java-gradle-plugin`
}

group = "dev.iyilang.android"
version = "0.1.0"

java {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
}

repositories {
    google()
    mavenCentral()
}

dependencies {
    compileOnly("com.android.tools.build:gradle-api:9.5.3")
    compileOnly(gradleApi())
}

gradlePlugin {
    plugins {
        create("iyiAndroid") {
            id = "dev.iyilang.android"
            implementationClass = "dev.iyilang.android.gradle.IyiPlugin"
            displayName = "İyi Android native module plugin"
            description = "Compiles allocation-free İyi modules and links them with the Android NDK."
        }
    }
}
