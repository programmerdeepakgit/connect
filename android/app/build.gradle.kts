plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.connect.app"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.connect.app"
        minSdk = 27
        targetSdk = 34
        versionCode = 2
        versionName = "1.0.0"
        // IMPORTANT: replace this with your deployed CONNECT website URL before building.
        buildConfigField("String", "CONNECT_BASE_URL", "\"https://YOUR-CONNECT-WEBSITE.example/\"")
    }

    buildFeatures { buildConfig = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.activity:activity-ktx:1.9.2")
}
