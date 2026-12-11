package com.seele.agest

import android.content.Context

class Prefs(context: Context) {
    val sp = context.getSharedPreferences("seele", Context.MODE_PRIVATE)

    /** 最近一次 hello 声明的协议号；<2 时禁用 v2 专属能力（中枢下发天气、加密链路）。 */
    /** 中枢 hello 里带的手机端最新/最低版本（GitHub 被墙时兜底）。 */
    var hubAppLatest: String
        get() = sp.getString("hub_app_latest", "") ?: ""
        set(value) = sp.edit().putString("hub_app_latest", value).apply()

    var hubAppMin: String
        get() = sp.getString("hub_app_min", "") ?: ""
        set(value) = sp.edit().putString("hub_app_min", value).apply()

    var hubProto: Int
        get() = sp.getInt("hub_proto", 0)
        set(value) = sp.edit().putInt("hub_proto", value).apply()

    var lastEventId: Int
        get() = sp.getInt("last_event_id", 0)
        set(value) = sp.edit().putInt("last_event_id", value).apply()

    var deepseekKey: String
        get() = sp.getString("deepseek_key", "") ?: ""
        set(value) = sp.edit().putString("deepseek_key", value.trim()).apply()

    var agentModel: String
        get() = sp.getString("agent_model", DEFAULT_AGENT_MODEL) ?: DEFAULT_AGENT_MODEL
        set(value) = sp.edit().putString("agent_model", value.trim()).apply()

    var uiDark: Boolean
        get() = sp.getBoolean("ui_dark", true)
        set(value) = sp.edit().putBoolean("ui_dark", value).apply()

    var phoneBg: Int
        get() = sp.getInt("phone_bg", 0)
        set(value) = sp.edit().putInt("phone_bg", value.coerceIn(0, 1)).apply()

    var skinIndex: Int
        get() = sp.getInt("skin_index", 0)
        set(value) = sp.edit().putInt("skin_index", value.coerceIn(0, SpineSkins.all.lastIndex)).apply()

    var wakeEnabled: Boolean
        get() = sp.getBoolean("wake_enabled", false)
        set(value) = sp.edit().putBoolean("wake_enabled", value).apply()

    var displayName: String
        get() = sp.getString("display_name", "希儿")?.ifBlank { "希儿" } ?: "希儿"
        set(value) = sp.edit().putString("display_name", value.trim().ifBlank { "希儿" }).apply()

    var signature: String
        get() = sp.getString("signature", DEFAULT_SIGNATURE) ?: DEFAULT_SIGNATURE
        set(value) = sp.edit().putString("signature", value.trim()).apply()

    var profileName: String
        get() = sp.getString("profile_name", "希儿")?.ifBlank { "希儿" } ?: "希儿"
        set(value) = sp.edit().putString("profile_name", value.trim().ifBlank { "希儿" }.take(12)).apply()

    var profileSign: String
        get() = sp.getString("profile_sign", "仅本机使用 · 能提供建议但不代打") ?: "仅本机使用 · 能提供建议但不代打"
        set(value) = sp.edit().putString("profile_sign", value.trim().take(24)).apply()

    var avatarPath: String
        get() = sp.getString("avatar_path", "") ?: ""
        set(value) = sp.edit().putString("avatar_path", value).apply()

    var petMode: Boolean
        get() = sp.getBoolean("pet_mode", false)
        set(value) = sp.edit()
            .putBoolean("pet_mode", value)
            .putBoolean("local_tts", value)
            .apply()

    /** 终端静音/勿扰：只点亮提示灯，不出声。 */
    var morningDay: String
        get() = sp.getString("perception_morning_day", "") ?: ""
        set(value) = sp.edit().putString("perception_morning_day", value).apply()

    var nightDay: String
        get() = sp.getString("perception_night_day", "") ?: ""
        set(value) = sp.edit().putString("perception_night_day", value).apply()

    var festDay: String
        get() = sp.getString("festival_day", "") ?: ""
        set(value) = sp.edit().putString("festival_day", value).apply()

    var eventVoice: Boolean
        get() = sp.getBoolean("event_voice", true)
        set(value) = sp.edit().putBoolean("event_voice", value).apply()

    var quietEnabled: Boolean
        get() = sp.getBoolean("quiet_enabled", false)
        set(value) = sp.edit().putBoolean("quiet_enabled", value).apply()

    var quietStart: String
        get() = sp.getString("quiet_start", "23:00") ?: "23:00"
        set(value) = sp.edit().putString("quiet_start", value.trim()).apply()

    var quietEnd: String
        get() = sp.getString("quiet_end", "08:00") ?: "08:00"
        set(value) = sp.edit().putString("quiet_end", value.trim()).apply()

    /** 一次性迁移：把「默认开启静音时段」改成默认关闭（2026-12-11 用户要求）。 */
    /** 全时段静音（00:00–23:59）几乎都是误设：一次性纠正为 23:00–08:00 并关闭。 */
    fun fixFullDayQuiet() {
        if (sp.getBoolean("quiet_full_day_v1", false)) return
        if (quietStart == "00:00" && quietEnd == "23:59") {
            sp.edit()
                .putBoolean("quiet_enabled", false)
                .putString("quiet_start", "23:00")
                .putString("quiet_end", "08:00")
                .putBoolean("quiet_full_day_v1", true)
                .apply()
        } else {
            sp.edit().putBoolean("quiet_full_day_v1", true).apply()
        }
    }

    fun migrateQuietDefaultOff() {
        if (sp.getBoolean("quiet_default_off_v1", false)) return
        sp.edit().putBoolean("quiet_enabled", false).putBoolean("quiet_default_off_v1", true).apply()
    }
    var dnd: Boolean
        get() = sp.getBoolean("dnd", false)
        set(value) = sp.edit().putBoolean("dnd", value).apply()

    var lastWakeAt: Long
        get() = sp.getLong("last_wake_at", 0L)
        set(value) = sp.edit().putLong("last_wake_at", value).apply()

    var mihoyoCookie: String
        get() = sp.getString("mihoyo_cookie", "") ?: ""
        set(value) = sp.edit().putString("mihoyo_cookie", value).apply()

    var mihoyoUid: String
        get() = sp.getString("mihoyo_uid", "") ?: ""
        set(value) = sp.edit().putString("mihoyo_uid", value).apply()

    var mihoyoServer: String
        get() = sp.getString("mihoyo_server", "cn_gf01") ?: "cn_gf01"
        set(value) = sp.edit().putString("mihoyo_server", value).apply()

    var mihoyoNote: String
        get() = sp.getString("mihoyo_note", "") ?: ""
        set(value) = sp.edit().putString("mihoyo_note", value).apply()

    var mihoyoResinFullNotified: Boolean
        get() = sp.getBoolean("mihoyo_resin_full_notified", false)
        set(value) = sp.edit().putBoolean("mihoyo_resin_full_notified", value).apply()

    var localTts: Boolean
        get() = sp.getBoolean("local_tts", false)
        set(value) = sp.edit().putBoolean("local_tts", value).apply()

    var continuousMode: Boolean
        get() = sp.getBoolean("continuous_mode", true)
        set(value) = sp.edit().putBoolean("continuous_mode", value).apply()

    var batteryOptAsked: Boolean
        get() = sp.getBoolean("battery_opt_asked", false)
        set(value) = sp.edit().putBoolean("battery_opt_asked", value).apply()

    var mihoyoCookieExpired: Boolean
        get() = sp.getBoolean("mihoyo_cookie_expired", false)
        set(value) = sp.edit().putBoolean("mihoyo_cookie_expired", value).apply()

    var mihoyoDeviceId: String
        get() = sp.getString("mihoyo_device_id", "") ?: ""
        set(value) = sp.edit().putString("mihoyo_device_id", value).apply()

    var mihoyoRiskBlockedUntil: Long
        get() = sp.getLong("mihoyo_risk_blocked_until", 0L)
        set(value) = sp.edit().putLong("mihoyo_risk_blocked_until", value).apply()

    var mihoyoRoster: String
        get() = sp.getString("mihoyo_roster", "") ?: ""
        set(value) = sp.edit().putString("mihoyo_roster", value).apply()

    var mihoyoRosterAt: Long
        get() = sp.getLong("mihoyo_roster_at", 0L)
        set(value) = sp.edit().putLong("mihoyo_roster_at", value).apply()

    var homeSsid: String
        get() = sp.getString("home_ssid", "") ?: ""
        set(value) = sp.edit().putString("home_ssid", value.trim()).apply()

    var weatherCity: String
        get() = sp.getString("weather_city", "上海")?.ifBlank { "上海" } ?: "上海"
        set(value) = sp.edit().putString("weather_city", value.trim().ifBlank { "上海" }).apply()

    /** 天气坐标覆盖（"lat,lon"），用于和 PC 端天气对齐；空表示按城市名。 */
    var weatherCoords: String
        get() = sp.getString("weather_coords", "") ?: ""
        set(value) = sp.edit().putString("weather_coords", value.trim()).apply()

    var weatherSummary: String
        get() = sp.getString("weather_summary", "") ?: ""
        set(value) = sp.edit().putString("weather_summary", value.trim()).apply()

    /** 最近一次由中枢下发的天气时间；20 分钟内手机不再自己拉天气，保证两端数字一致。 */
    var weatherHubAt: Long
        get() = sp.getLong("weather_hub_at", 0L)
        set(value) = sp.edit().putLong("weather_hub_at", value).apply()

    var sceneMode: String
        get() = sp.getString("scene_mode", "daily") ?: "daily"
        set(value) = sp.edit().putString("scene_mode", value).apply()

    var sceneAutoApplied: Boolean
        get() = sp.getBoolean("scene_auto_applied", false)
        set(value) = sp.edit().putBoolean("scene_auto_applied", value).apply()

    var standbyActions: Boolean
        get() = sp.getBoolean("standby_actions", true)
        set(value) = sp.edit().putBoolean("standby_actions", value).apply()

    var standbyVoice: Boolean
        get() = sp.getBoolean("standby_voice", true)
        set(value) = sp.edit().putBoolean("standby_voice", value).apply()

    var nightVoice: Boolean
        get() = sp.getBoolean("night_voice", true)
        set(value) = sp.edit().putBoolean("night_voice", value).apply()

    var kioskLocked: Boolean
        get() = sp.getBoolean("kiosk_locked", false)
        set(value) = sp.edit().putBoolean("kiosk_locked", value).apply()

    var pendingKioskAdmin: Boolean
        get() = sp.getBoolean("pending_kiosk_admin", false)
        set(value) = sp.edit().putBoolean("pending_kiosk_admin", value).apply()

    var proactiveCompanion: Boolean
        get() = sp.getBoolean("proactive_companion", true)
        set(value) = sp.edit().putBoolean("proactive_companion", value).apply()

    val deviceId: String
        get() = sp.getString("device_id", "") ?: ""

    var wakeAutoDisabled: Boolean
        get() = sp.getBoolean("wake_auto_disabled", false)
        set(value) = sp.edit().putBoolean("wake_auto_disabled", value).apply()

    var thermalThrottled: Boolean
        get() = sp.getBoolean("thermal_throttled", false)
        set(value) = sp.edit().putBoolean("thermal_throttled", value).apply()

    var briefingMorningDate: String
        get() = sp.getString("briefing_morning_date", "") ?: ""
        set(value) = sp.edit().putString("briefing_morning_date", value).apply()

    var briefingEveningDate: String
        get() = sp.getString("briefing_evening_date", "") ?: ""
        set(value) = sp.edit().putString("briefing_evening_date", value).apply()

    var focusEndAt: Long
        get() = sp.getLong("focus_end_at", 0L)
        set(value) = sp.edit().putLong("focus_end_at", value).apply()

    var memoryCity: String
        get() = sp.getString("memory_city", "") ?: ""
        set(value) = sp.edit().putString("memory_city", value.trim()).apply()

    var memoryDrink: String
        get() = sp.getString("memory_drink", "") ?: ""
        set(value) = sp.edit().putString("memory_drink", value.trim()).apply()

    var memorySleep: String
        get() = sp.getString("memory_sleep", "") ?: ""
        set(value) = sp.edit().putString("memory_sleep", value.trim()).apply()

    var memoryFocus: String
        get() = sp.getString("memory_focus", "") ?: ""
        set(value) = sp.edit().putString("memory_focus", value.trim()).apply()

    var memoryNote: String
        get() = sp.getString("memory_note", "") ?: ""
        set(value) = sp.edit().putString("memory_note", value.trim()).apply()

    fun memTs(key: String): Long = sp.getLong("memory_ts_" + key, 0L)
    fun setMemTs(key: String, value: Long) {
        sp.edit().putLong("memory_ts_" + key, value).apply()
    }

    var deviceAlertBatteryAt: Long
        get() = sp.getLong("device_alert_battery_at", 0L)
        set(value) = sp.edit().putLong("device_alert_battery_at", value).apply()

    var deviceAlertTempAt: Long
        get() = sp.getLong("device_alert_temp_at", 0L)
        set(value) = sp.edit().putLong("device_alert_temp_at", value).apply()

    var deviceAlertNetAt: Long
        get() = sp.getLong("device_alert_net_at", 0L)
        set(value) = sp.edit().putLong("device_alert_net_at", value).apply()

    var webdavUrl: String
        get() = sp.getString("webdav_url", "") ?: ""
        set(value) = sp.edit().putString("webdav_url", value.trim()).apply()

    var webdavUser: String
        get() = sp.getString("webdav_user", "") ?: ""
        set(value) = sp.edit().putString("webdav_user", value.trim()).apply()

    var webdavPass: String
        get() = sp.getString("webdav_pass", "") ?: ""
        set(value) = sp.edit().putString("webdav_pass", value).apply()

    var lastSyncAt: Long
        get() = sp.getLong("webdav_last_sync", 0L)
        set(value) = sp.edit().putLong("webdav_last_sync", value).apply()

    var resinCache: Int
        get() = sp.getInt("resin_cache", -1)
        set(value) = sp.edit().putInt("resin_cache", value).apply()

    var resinMax: Int
        get() = sp.getInt("resin_max", 200)
        set(value) = sp.edit().putInt("resin_max", value).apply()

    var resinAt: Long
        get() = sp.getLong("resin_at", 0L)
        set(value) = sp.edit().putLong("resin_at", value).apply()

    var taskCache: Int
        get() = sp.getInt("task_cache", -1)
        set(value) = sp.edit().putInt("task_cache", value).apply()

    var taskTotal: Int
        get() = sp.getInt("task_total", 0)
        set(value) = sp.edit().putInt("task_total", value).apply()

    var taskAt: Long
        get() = sp.getLong("task_at", 0L)
        set(value) = sp.edit().putLong("task_at", value).apply()

    var taskDay: String
        get() = sp.getString("task_day", "") ?: ""
        set(value) = sp.edit().putString("task_day", value).apply()

    // ---- 米游姬中枢（PC 端 Hub：WebSocket 直连 + UDP 发现） ----
    /** 中枢地址，形如 192.168.1.10:49780。空 = 尚未发现。 */
    var hubEndpoint: String
        get() = sp.getString("hub_endpoint", "") ?: ""
        set(value) = sp.edit().putString("hub_endpoint", value.trim()).apply()

    var hubToken: String
        get() = sp.getString("hub_token", "") ?: ""
        set(value) = sp.edit().putString("hub_token", value.trim()).apply()

    /** 中枢唯一标识：扫码/发现时记住，之后只认这个 ID，防止连到别人的电脑。 */
    var hubId: String
        get() = sp.getString("hub_id", "") ?: ""
        set(value) = sp.edit().putString("hub_id", value.trim()).apply()

    /** 最近 3 个中枢，行格式 name\tendpoint\ttoken。 */
    var hubRecent: String
        get() = sp.getString("hub_recent", "") ?: ""
        set(value) = sp.edit().putString("hub_recent", value).apply()

    var hubLastSeenAt: Long
        get() = sp.getLong("hub_last_seen", 0L)
        set(value) = sp.edit().putLong("hub_last_seen", value).apply()

fun inQuietHours(): Boolean {
    if (!quietEnabled) return false
    fun mins(v: String): Int {
        val a = v.trim().split(":")
        if (a.size < 2) return -1
        val h = a[0].toIntOrNull() ?: return -1
        val m = a[1].toIntOrNull() ?: return -1
        if (h !in 0..23 || m !in 0..59) return -1
        return h * 60 + m
    }
    val st = mins(quietStart)
    val en = mins(quietEnd)
    if (st < 0 || en < 0) return false
    val c = java.util.Calendar.getInstance()
    val now = c.get(java.util.Calendar.HOUR_OF_DAY) * 60 + c.get(java.util.Calendar.MINUTE)
    return if (st == en) false
    else if (st < en) now in st until en
    else now >= st || now < en
}
    var starTheme: String
        get() = sp.getString("star_theme", "march") ?: "march"
        set(value) = sp.edit().putString("star_theme", value).apply()
    var gameMode: String
        get() = sp.getString("game_mode", "genshin") ?: "genshin"
        set(v) { sp.edit().putString("game_mode", v).apply() }

    companion object {
        const val DEFAULT_AGENT_BASE = "https://api.deepseek.com"
        const val DEFAULT_AGENT_MODEL = "deepseek-chat"
        const val DEFAULT_SIGNATURE = "非官方个人项目，仅本机使用。\n能给建议，但不代打。"
    }
}



