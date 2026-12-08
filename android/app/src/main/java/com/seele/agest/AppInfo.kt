package com.seele.agest

object AppInfo {
    const val APP_NAME = "希儿"
    const val EDITION = "P1 本地终端"

    val versionName: String = BuildConfig.VERSION_NAME
    val versionCode: Int = BuildConfig.VERSION_CODE
    val buildDate: String = BuildConfig.BUILD_DATE

    val versionLabel: String
        get() = "v$versionName ($versionCode)"

    val shortVersion: String
        get() = "v$versionName"
}
