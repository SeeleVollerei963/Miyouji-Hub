package com.seele.agest

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.security.MessageDigest
import java.util.concurrent.TimeUnit
import kotlin.random.Random

class MihoyoAuthExpired(message: String = "米游社登录已失效") : Exception(message)

class MihoyoRiskControl(message: String) : Exception(message)

/** 米游社只读便笺 + 扫码登录。Cookie 只保存在本机，不写入日志。 */
class MihoyoClient {

    data class DailyNote(
        val resin: Int,
        val maxResin: Int,
        val taskDone: Int,
        val taskTotal: Int,
        val expeditionDone: Int,
        val expeditionTotal: Int,
        val homeCoin: Int,
        val homeCoinRecovery: String
    )

    data class QrSession(val url: String, val ticket: String)

    data class QrState(val status: String, val cookie: String?)

    data class Role(val uid: String, val region: String, val nickname: String)

    data class Roster(
        val count: Int,
        val maxLevel: Int,
        val fiveStar: Int,
        val constellations: Int
    )

    private val http = OkHttpClient.Builder()
        .connectTimeout(12, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        .build()

    suspend fun createQr(deviceId: String): Result<QrSession> = withContext(Dispatchers.IO) {
        var lastError: Throwable? = null
        for (host in PASSPORT_HOSTS) {
            try {
                val req = Request.Builder()
                    .url("$host/account/ma-cn-passport/web/createQRLogin")
                    .headers(passportHeaders(deviceId))
                    .post("{}".toRequestBody(JSON))
                    .build()
                http.newCall(req).execute().use { resp ->
                    val json = JSONObject(resp.body?.string() ?: "")
                    val retcode = json.optInt("retcode", -1)
                    if (retcode != 0) {
                        throw IllegalStateException("扫码创建失败 $retcode: ${json.optString("message")}")
                    }
                    val data = json.optJSONObject("data")
                        ?: throw IllegalStateException("扫码数据为空")
                    val url = data.optString("url")
                    val ticket = data.optString("ticket")
                    if (url.isBlank() || ticket.isBlank()) {
                        throw IllegalStateException("二维码数据不完整")
                    }
                    return@withContext Result.success(QrSession(url, ticket))
                }
            } catch (e: Exception) {
                lastError = e
            }
        }
        Result.failure(lastError ?: IllegalStateException("无法连接米游社"))
    }

    suspend fun queryQr(ticket: String, deviceId: String): Result<QrState> =
        withContext(Dispatchers.IO) {
            var lastError: Throwable? = null
            for (host in PASSPORT_HOSTS) {
                try {
                    val req = Request.Builder()
                        .url("$host/account/ma-cn-passport/web/queryQRLoginStatus")
                        .headers(passportHeaders(deviceId))
                        .post(JSONObject().put("ticket", ticket).toString().toRequestBody(JSON))
                        .build()
                    http.newCall(req).execute().use { resp ->
                        val body = resp.body?.string() ?: ""
                        val json = JSONObject(body)
                        val retcode = json.optInt("retcode", -1)
                        if (retcode != 0) {
                            throw IllegalStateException("扫码查询失败 $retcode: ${json.optString("message")}")
                        }
                        val data = json.optJSONObject("data")
                            ?: throw IllegalStateException("扫码状态为空")
                        val status = data.optString("status")
                        val cookie = cookieFrom(resp.headers("Set-Cookie"), data)
                        if (status.equals("Confirmed", true) && cookie == null) {
                            throw IllegalStateException("登录已确认但没有拿到 Cookie")
                        }
                        return@withContext Result.success(QrState(status, cookie))
                    }
                } catch (e: Exception) {
                    lastError = e
                }
            }
            Result.failure(lastError ?: IllegalStateException("无法连接米游社"))
        }

    suspend fun fetchRoles(cookie: String): Result<Role> = withContext(Dispatchers.IO) {
        try {
            val req = Request.Builder()
                .url("https://api-takumi.mihoyo.com/binding/api/getUserGameRolesByCookie?game_biz=hk4e_cn")
                .header("Cookie", cookie.replace("\n", "").trim())
                .header("User-Agent", UA)
                .header("x-rpc-language", "zh-cn")
                .get()
                .build()
            http.newCall(req).execute().use { resp ->
                if (resp.code == 401) throw MihoyoAuthExpired()
                val json = JSONObject(resp.body?.string() ?: "")
                val retcode = json.optInt("retcode", -1)
                if (isAuthCode(retcode)) throw MihoyoAuthExpired()
                if (retcode != 0) {
                    throw IllegalStateException("角色读取失败 $retcode: ${json.optString("message")}")
                }
                val list = json.optJSONObject("data")?.optJSONArray("list")
                    ?: throw IllegalStateException("账号下没有原神角色")
                if (list.length() == 0) throw IllegalStateException("账号下没有原神角色")
                val role = list.optJSONObject(0)
                Result.success(
                    Role(
                        uid = role.optString("game_uid"),
                        region = role.optString("region").ifBlank { "cn_gf01" },
                        nickname = role.optString("nickname")
                    )
                )
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun fetchDailyNote(
        cookie: String,
        uid: String,
        server: String,
        deviceId: String = ""
    ): Result<DailyNote> =
        withContext(Dispatchers.IO) {
            if (cookie.isBlank() || uid.isBlank()) {
                return@withContext Result.failure(IllegalArgumentException("登录或 UID 为空"))
            }
            val region = normalizeServer(server, uid)
            val query = "role_id=$uid&server=$region"
            val url = "https://api-takumi-record.mihoyo.com/game_record/app/genshin/api/dailyNote" +
                "?$query"
            var lastError: Throwable? = null
            for (salt in SALTS) {
                try {
                    val req = Request.Builder()
                        .url(url)
                        .header("Cookie", cookie.replace("\n", "").trim())
                        .header("DS", ds(salt, query))
                        .header("User-Agent", UA)
                        .header("Referer", "https://webstatic.mihoyo.com")
                        .header("Origin", "https://webstatic.mihoyo.com")
                        .header("X-Requested-With", "com.mihoyo.hyperion")
                        .header("x-rpc-app_version", "2.11.1")
                        .header("x-rpc-client_type", "5")
                        .header("x-rpc-language", "zh-cn")
                        .header("x-rpc-channel", "miyousheluodi")
                        .header("x-rpc-device_name", "Seele-Agest")
                        .header("x-rpc-device_model", "ANE-AL00")
                        .header("x-rpc-sys_version", "8.0.0")
                        .apply {
                            if (deviceId.isNotBlank()) header("x-rpc-device_id", deviceId)
                        }
                        .get()
                        .build()
                    http.newCall(req).execute().use { resp ->
                        if (resp.code == 401) throw MihoyoAuthExpired()
                        val body = resp.body?.string() ?: ""
                        val json = JSONObject(body)
                        val retcode = json.optInt("retcode", -1)
                        if (isAuthCode(retcode)) throw MihoyoAuthExpired()
                        if (retcode == 5003 || retcode == 1034 || retcode == -999) {
                            throw MihoyoRiskControl(
                                "米游社风控拦截（$retcode）。请到米游社 App → 我的 → 我的角色完成验证，并确认实时便笺已开启。"
                            )
                        }
                        if (retcode != 0) {
                            throw IllegalStateException("米游社返回 $retcode: ${json.optString("message")}")
                        }
                        val data = json.optJSONObject("data")
                            ?: throw IllegalStateException("没有便笺数据，检查 UID/区服")
                        return@withContext Result.success(parse(data))
                    }
                } catch (e: MihoyoAuthExpired) {
                    return@withContext Result.failure(e)
                } catch (e: MihoyoRiskControl) {
                    return@withContext Result.failure(e)
                } catch (e: Exception) {
                    lastError = e
                }
            }
            Result.failure(lastError ?: IllegalStateException("米游社请求失败"))
        }

    /**
     * 养成数据：角色数量、最高等级、五星数量、命座总数。
     * 需要米游社“角色详情”开关打开，未打开时接口返回错误，按失败处理。
     */
    suspend fun fetchRoster(
        cookie: String,
        uid: String,
        server: String,
        deviceId: String = ""
    ): Result<Roster> = withContext(Dispatchers.IO) {
        if (cookie.isBlank() || uid.isBlank()) {
            return@withContext Result.failure(IllegalArgumentException("登录或 UID 为空"))
        }
        val region = normalizeServer(server, uid)
        val body = JSONObject().put("role_id", uid).put("server", region).toString()
        val url = "https://api-takumi-record.mihoyo.com/game_record/app/genshin/api/character/list"
        var lastError: Throwable? = null
        for (salt in SALTS) {
            try {
                val req = Request.Builder()
                    .url(url)
                    .header("Cookie", cookie.replace("\n", "").trim())
                    .header("DS", ds(salt, "", body))
                    .header("User-Agent", UA)
                    .header("Referer", "https://webstatic.mihoyo.com")
                    .header("Origin", "https://webstatic.mihoyo.com")
                    .header("X-Requested-With", "com.mihoyo.hyperion")
                    .header("x-rpc-app_version", "2.11.1")
                    .header("x-rpc-client_type", "5")
                    .header("x-rpc-language", "zh-cn")
                    .header("x-rpc-channel", "miyousheluodi")
                    .header("x-rpc-device_name", "Seele-Agest")
                    .header("x-rpc-device_model", "ANE-AL00")
                    .header("x-rpc-sys_version", "8.0.0")
                    .apply {
                        if (deviceId.isNotBlank()) header("x-rpc-device_id", deviceId)
                    }
                    .post(body.toRequestBody(JSON))
                    .build()
                http.newCall(req).execute().use { resp ->
                    if (resp.code == 401) throw MihoyoAuthExpired()
                    val json = JSONObject(resp.body?.string() ?: "")
                    val retcode = json.optInt("retcode", -1)
                    if (isAuthCode(retcode)) throw MihoyoAuthExpired()
                    if (retcode == 5003 || retcode == 1034 || retcode == -999) {
                        throw MihoyoRiskControl("米游社风控拦截（$retcode）")
                    }
                    if (retcode != 0) {
                        val message = json.optString("message")
                        if (retcode == 10102) {
                            throw IllegalStateException("角色详情未开启，请在米游社开启后重试")
                        }
                        throw IllegalStateException("养成数据 $retcode: $message")
                    }
                    val list = json.optJSONObject("data")?.optJSONArray("list")
                    if (list == null) {
                        return@withContext Result.failure(IllegalStateException("没有养成数据，检查角色详情开关"))
                    }
                    var maxLevel = 0
                    var fiveStar = 0
                    var constellations = 0
                    for (i in 0 until list.length()) {
                        val avatar = list.optJSONObject(i) ?: continue
                        maxLevel = maxOf(maxLevel, avatar.optInt("level", 0))
                        if (avatar.optInt("rarity", 0) == 5) fiveStar++
                        constellations += avatar.optInt("actived_constellation_num", 0)
                    }
                    return@withContext Result.success(
                        Roster(
                            count = list.length(),
                            maxLevel = maxLevel,
                            fiveStar = fiveStar,
                            constellations = constellations
                        )
                    )
                }
            } catch (e: MihoyoAuthExpired) {
                return@withContext Result.failure(e)
            } catch (e: MihoyoRiskControl) {
                return@withContext Result.failure(e)
            } catch (e: Exception) {
                lastError = e
            }
        }
        Result.failure(lastError ?: IllegalStateException("养成数据请求失败"))
    }

    private fun parse(data: JSONObject): DailyNote {
        val expeditions = data.optJSONArray("expeditions")
        var done = 0
        var total = data.optInt("max_expedition_num", 0)
        if (expeditions != null) {
            total = maxOf(total, expeditions.length())
            for (i in 0 until expeditions.length()) {
                val obj = expeditions.optJSONObject(i) ?: continue
                if (obj.optString("status").equals("Finished", ignoreCase = true)) done++
            }
        }
        return DailyNote(
            resin = data.optInt("current_resin", 0),
            maxResin = data.optInt("max_resin", 160),
            taskDone = data.optInt("finished_task_num", 0),
            taskTotal = data.optInt("total_task_num", 4),
            expeditionDone = done,
            expeditionTotal = total,
            homeCoin = data.optInt("current_home_coin", 0),
            homeCoinRecovery = data.optString("home_coin_recovery_time", "")
        )
    }

    private fun passportHeaders(deviceId: String): okhttp3.Headers = okhttp3.Headers.Builder()
        .add("User-Agent", UA)
        .add("Accept", "application/json")
        .add("Content-Type", "application/json")
        .add("x-rpc-app_id", "bll8iq97cem8")
        .add("x-rpc-device_id", deviceId)
        .add("x-rpc-client_type", "5")
        .build()

    private fun cookieFrom(headers: List<String>, data: JSONObject): String? {
        val wanted = setOf(
            "ltuid", "ltoken", "ltuid_v2", "ltoken_v2", "ltmid_v2",
            "cookie_token", "cookie_token_v2", "stoken", "stoken_v2",
            "account_id", "account_id_v2", "mid", "mid_v2"
        )
        val map = linkedMapOf<String, String>()
        headers.forEach { raw ->
            val pair = raw.substringBefore(";")
            val eq = pair.indexOf('=')
            if (eq > 0) {
                val key = pair.substring(0, eq).trim()
                if (key in wanted) map[key] = pair.substring(eq + 1).trim()
            }
        }
        // 扫码返回的 Set-Cookie 不一定带 ltmid_v2；从 user_info 补齐。
        data.optJSONObject("user_info")?.let { user ->
            val mid = user.optString("mid")
            val aid = user.optString("aid")
            if (mid.isNotBlank()) {
                if (!map.containsKey("ltmid_v2")) map["ltmid_v2"] = mid
                if (!map.containsKey("mid")) map["mid"] = mid
            }
            if (aid.isNotBlank() && !map.containsKey("account_id_v2")) {
                map["account_id_v2"] = aid
            }
        }
        var cookie = map.entries.joinToString("; ") { "${it.key}=${it.value}" }
        if (cookie.isBlank()) cookie = data.optString("cookie")
        if (!cookie.contains("ltoken")) return null
        return cookie
    }

    private fun ds(salt: String, query: String = "", body: String = ""): String {
        val t = System.currentTimeMillis() / 1000
        var r = Random.nextInt(100000, 200001)
        if (r == 100000) r = 642367
        val q = query.split("&").filter { it.isNotBlank() }.sorted().joinToString("&")
        val check = md5("salt=$salt&t=$t&r=$r&b=$body&q=$q")
        return "$t,$r,$check"
    }

    private fun md5(value: String): String {
        val bytes = MessageDigest.getInstance("MD5").digest(value.toByteArray())
        return bytes.joinToString("") { "%02x".format(it.toInt() and 0xff) }
    }

    private fun isAuthCode(code: Int) = code in setOf(-100, -101, 1008, 1009, 10001, 10101)

    companion object {
        fun normalizeServer(server: String, uid: String = ""): String {
            val s = server.trim()
            return when {
                s.contains("天空") || s.equals("官服", true) ||
                    s.equals("cn_gf01", true) || s == "1" -> "cn_gf01"
                s.contains("世界") || s.equals("B服", true) ||
                    s.equals("b服", true) || s.equals("cn_qd01", true) || s == "2" -> "cn_qd01"
                s.startsWith("cn_") -> s
                s.isBlank() && uid.startsWith("5") -> "cn_qd01"
                s.isBlank() -> "cn_gf01"
                else -> s
            }
        }

        private const val UA =
            "Mozilla/5.0 (Linux; Android 12) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Mobile Safari/537.36"
        private val JSON = "application/json; charset=utf-8".toMediaType()
        private val PASSPORT_HOSTS = listOf(
            "https://passport-api.miyoushe.com",
            "https://passport-api.mihoyo.com"
        )
        private val SALTS = listOf(
            "xV8v4Qu54lUKrEYFZkJhB8cuOh9Asafs",
            "6s25p5ox5y14umn1p61aqyyvbvvl3lrt",
            "d9200c846b10886e8c874fc33c8f308b"
        )
    }
}
