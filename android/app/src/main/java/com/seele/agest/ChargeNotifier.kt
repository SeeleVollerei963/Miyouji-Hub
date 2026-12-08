package com.seele.agest

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.Handler
import android.os.Looper
import androidx.core.content.ContextCompat

/**
 * 插电提示：Activity（离线桌宠）与 AssistantService（在线/后台）都可以注册。
 *
 * 之前只由 Service 注册；离线桌宠模式下 Service 不启动，插电完全没有提示。
 * 这里允许两个 Context 各注册一份，用 lastCharging 做全局去重。
 */
object ChargeNotifier {
    private val receivers = mutableListOf<Pair<Context, BroadcastReceiver>>()
    private var lastCharging: Boolean? = null
    private val handler = Handler(Looper.getMainLooper())
    private var pendingPrompt: Runnable? = null

    /** 动态注册保留兼容，但真正的插电由 AndroidManifest 里的 ChargeReceiver 静态接收，进程被杀也能响。 */
    private var dyn: android.content.BroadcastReceiver? = null

    /** 进程活着时动态注册，插拔后立刻响应；静态 receiver 只做进程被杀后的兜底。 */
    fun register(context: Context) {
        val app = context.applicationContext
        if (dyn != null) return
        val r = object : android.content.BroadcastReceiver() {
            override fun onReceive(c: Context, i: Intent) {
                when (i.action) {
                    Intent.ACTION_POWER_CONNECTED -> handlePower(c, true)
                    Intent.ACTION_POWER_DISCONNECTED -> handlePower(c, false)
                }
            }
        }
        runCatching {
            app.registerReceiver(r, android.content.IntentFilter().apply {
                addAction(Intent.ACTION_POWER_CONNECTED)
                addAction(Intent.ACTION_POWER_DISCONNECTED)
            })
            dyn = r
            SoakLog.log("charge", "dynamic receiver registered")
        }.onFailure { SoakLog.log("charge", "dynamic register failed " + it.message) }
    }

    fun unregister(context: Context) {}

    /** 试听：绕过“正在充电”去重，直接按当前角色播报一次。 */
    fun preview(context: Context) {
        val app = context.applicationContext
        val prefs = Prefs(app)
        val elysia = runCatching { SpineSkins.currentCharacter(prefs) == "elysia" }.getOrDefault(false)
        val black = !elysia && prefs.skinIndex == 2
        val character = when { elysia -> "elysia"; black -> "seele_black"; else -> "seele" }
        val line = if (elysia) "电量在慢慢回来，别着急" else "那就休息一下吧，我守着你"
        val played = StandbyVoiceBank.playText(app, character, line)
        if (!played) ChargeVoice.announce(app, line)
        SoakLog.log("charge", "preview played=$played character=$character text=$line")
    }

    fun check(context: Context) {
        val app = context.applicationContext
        val sp = app.getSharedPreferences("seele_charge", Context.MODE_PRIVATE)
        val plugged = runCatching {
            val it = app.registerReceiver(null, android.content.IntentFilter(android.content.Intent.ACTION_BATTERY_CHANGED))
            it?.getIntExtra(android.os.BatteryManager.EXTRA_PLUGGED, 0) ?: 0
        }.getOrDefault(0)
        val wasPlugged = sp.getInt("plugged", plugged)
        val chargerNow = plugged and (android.os.BatteryManager.BATTERY_PLUGGED_AC or android.os.BatteryManager.BATTERY_PLUGGED_WIRELESS) != 0
        val chargerWas = wasPlugged and (android.os.BatteryManager.BATTERY_PLUGGED_AC or android.os.BatteryManager.BATTERY_PLUGGED_WIRELESS) != 0
        val currentNow = runCatching {
            val bm = app.getSystemService(android.os.BatteryManager::class.java)
            bm?.getIntProperty(android.os.BatteryManager.BATTERY_PROPERTY_CURRENT_NOW) ?: 0
        }.getOrDefault(0)
        val lastCurrent = sp.getInt("current_now", 0)
        probeTicks++
        if (plugged != wasPlugged || probeTicks % 8 == 0) {
            SoakLog.log("charge", "probe plugged=$plugged current=${currentNow}uA prev=${lastCurrent}uA")
        }
        sp.edit().putInt("current_now", currentNow).apply()
        if (plugged != wasPlugged) {
            SoakLog.log("charge", "plugged change " + wasPlugged + " -> " + plugged)
            sp.edit().putInt("plugged", plugged).apply()
            if (chargerNow && !chargerWas) {
                onConnected(app)
            } else if (!chargerNow && chargerWas) {
                lastCharging = false
                SoakLog.log("charge", "power disconnected")
            }
            return
        }
        if (!chargerNow) {
            val jump = currentNow - lastCurrent
            if (jump >= 400_000) {
                SoakLog.log("charge", "current jump ${jump}uA -> treat as charger")
                onConnected(app)
            }
        }
    }

    private var probeTicks = 0

    fun handlePower(context: Context, connected: Boolean) {
        val app = context.applicationContext
        if (!connected) {
            lastCharging = false
            pendingPrompt?.let { handler.removeCallbacks(it) }
            pendingPrompt = null
            SoakLog.log("charge", "power disconnected")
            return
        }
        onConnected(app)
    }

    @Synchronized
    private fun onConnected(app: Context) {
        if (lastCharging == true) return
        lastCharging = true
        val sp = app.getSharedPreferences("seele_charge", Context.MODE_PRIVATE)
        val nowMs = System.currentTimeMillis()
        val lastAt = sp.getLong("last_at", 0L)
        // 只对同一次插电做去重：10 秒内重复广播视为同一事件；拔插一次就算新事件，必须播。
        if (nowMs - lastAt in 1..1_500L) {
            SoakLog.log("charge", "skip duplicate broadcast (last=${nowMs-lastAt}ms)")
            return
        }
        sp.edit().putLong("last_at", nowMs).apply()
        val prefs = Prefs(app)
        val elysia = runCatching {
            SpineSkins.currentCharacter(prefs) == "elysia"
        }.getOrDefault(false)
        val black = !elysia && prefs.skinIndex == 2
        SoakLog.log("charge", "power connected isElysia=$elysia isBlack=$black pet=${prefs.petMode}")

        // 充电提示只用角色语音包，不调用在线 TTS，也不播本地提示音。
        val character = when {
            elysia -> "elysia"
            black -> "seele_black"
            else -> "seele"
        }
        val line = if (elysia) {
            "电量在慢慢回来，别着急"
        } else {
            "那就休息一下吧，我守着你"
        }
        val prompt = Runnable {
            SoakLog.log("charge", "prompt=$line character=$character")
            runCatching {
            app.startForegroundService(android.content.Intent(app, AssistantService::class.java))
            val pm = app.getSystemService(android.os.PowerManager::class.java)
            pm?.newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "SeeleAgest::charge")?.acquire(15000L)
        }
        runCatching { }
            val played = StandbyVoiceBank.playText(app, character, line)
            if (!played) ChargeVoice.announce(app, line)
            SoakLog.log("charge", "voice pack played=$played character=$character")
        }
        pendingPrompt?.let { handler.removeCallbacks(it) }
        pendingPrompt = prompt
        handler.postDelayed(prompt, 120L)
    }
}
