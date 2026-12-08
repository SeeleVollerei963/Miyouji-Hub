package com.seele.agest

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.net.URLEncoder
import java.util.concurrent.TimeUnit

/** 轻量天气：wttr.in 的 j1 JSON，不需要 Key。失败时返回 Result.failure，由调用方兜底。 */
object Weather {

    data class Report(
        val city: String,
        val desc: String,
        val temp: Int,
        val feels: Int,
        val high: Int,
        val low: Int,
        val humidity: Int,
        val wind: Int
    )

    private val http = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(15, TimeUnit.SECONDS)
        .build()

    suspend fun fetch(city: String): Result<Report> = withContext(Dispatchers.IO) {
        val place = city.trim().ifBlank { "上海" }
        try {
            val encoded = URLEncoder.encode(place, "UTF-8").replace("+", "%20")
            val req = Request.Builder()
                .url("https://wttr.in/$encoded?format=j1&lang=zh")
                .header("User-Agent", "SeeleAgest/1.0")
                .get()
                .build()
            http.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) throw IllegalStateException("HTTP ${resp.code}")
                val root = JSONObject(resp.body?.string() ?: "")
                val cur = root.optJSONArray("current_condition")?.optJSONObject(0)
                    ?: throw IllegalStateException("没有实时天气")
                val today = root.optJSONArray("weather")?.optJSONObject(0)
                val en = cur.optJSONArray("weatherDesc")?.optJSONObject(0)?.optString("value", "")
                    .orEmpty()
                Result.success(
                    Report(
                        city = place,
                        desc = zh(en),
                        temp = cur.optInt("temp_C", 0),
                        feels = cur.optInt("FeelsLikeC", cur.optInt("temp_C", 0)),
                        high = today?.optInt("maxtempC", 0) ?: 0,
                        low = today?.optInt("mintempC", 0) ?: 0,
                        humidity = cur.optInt("humidity", 0),
                        wind = cur.optInt("windspeedKmph", 0)
                    )
                )
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /** 先用系统 Geocoder，失败再退回 wttr.in 的 nearest_area。 */
    suspend fun reverseCity(context: android.content.Context, lat: Double, lon: Double): String? = withContext(Dispatchers.IO) {
        try {
            val geo = android.location.Geocoder(context, java.util.Locale.CHINA)
            val list = geo.getFromLocation(lat, lon, 1)
            val name = list?.firstOrNull()?.let { it.locality ?: it.subAdminArea ?: it.adminArea }
            if (!name.isNullOrBlank()) return@withContext name
        } catch (e: Exception) {
            // fall through
        }
        try {
            val req = Request.Builder()
                .url("https://wttr.in/$lat,$lon?format=j1")
                .header("User-Agent", "SeeleAgest/1.0")
                .get()
                .build()
            http.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return@withContext null
                val root = JSONObject(resp.body?.string() ?: "")
                root.optJSONArray("nearest_area")
                    ?.optJSONObject(0)
                    ?.optJSONArray("areaName")
                    ?.optJSONObject(0)
                    ?.optString("value", "")
                    ?.takeIf { it.isNotBlank() }
            }
        } catch (e: Exception) {
            null
        }
    }

    fun speech(r: Report): String {
        val range = if (r.high != 0 && r.low != 0) {
            "今天 ${r.low} 到 ${r.high} 度。"
        } else {
            ""
        }
        return "${r.city}现在${r.desc}，${r.temp} 度，体感 ${r.feels} 度，" +
            "湿度 ${r.humidity}%，风 ${r.wind} 公里每小时。$range"
    }

    private fun zh(desc: String): String {
        val d = desc.lowercase()
        return when {
            d.contains("thunder") -> "雷阵雨"
            d.contains("freezing") -> "冻雨"
            d.contains("sleet") -> "雨夹雪"
            d.contains("heavy snow") -> "大雪"
            d.contains("light snow") || d.contains("patchy snow") -> "小雪"
            d.contains("snow") -> "雪"
            d.contains("heavy rain") -> "大雨"
            d.contains("moderate rain") -> "中雨"
            d.contains("light rain") || d.contains("patchy rain") -> "小雨"
            d.contains("drizzle") -> "毛毛雨"
            d.contains("overcast") -> "阴"
            d.contains("fog") -> "雾"
            d.contains("mist") -> "薄雾"
            d.contains("partly cloudy") -> "多云"
            d.contains("cloudy") -> "多云"
            d.contains("clear") || d.contains("sunny") -> "晴"
            desc.isBlank() -> "天气未知"
            else -> desc
        }
    }
}
