package com.seele.agest

import android.Manifest
import android.animation.ObjectAnimator
import android.app.AlertDialog
import android.app.Dialog
import android.app.admin.DevicePolicyManager
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.location.LocationManager
import android.location.Location
import android.location.LocationListener
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.Uri
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.Typeface
import android.text.style.ForegroundColorSpan
import android.text.Spannable
import android.text.SpannableString
import android.text.Spanned
import android.graphics.Outline
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.GradientDrawable
import android.media.ToneGenerator
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import android.provider.Settings
import android.text.InputType
import android.util.Log
import android.view.KeyEvent
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.ViewOutlineProvider
import android.view.WindowManager
import android.view.inputmethod.EditorInfo
import com.google.zxing.BarcodeFormat
import com.google.zxing.qrcode.QRCodeWriter
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.GridLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import android.view.animation.DecelerateInterpolator
import androidx.core.content.ContextCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.recyclerview.widget.LinearLayoutManager
import com.badlogic.gdx.ApplicationListener
import com.badlogic.gdx.Gdx
import com.badlogic.gdx.backends.android.AndroidApplication
import com.badlogic.gdx.graphics.GL20
import com.badlogic.gdx.graphics.OrthographicCamera
import com.badlogic.gdx.graphics.g2d.PolygonSpriteBatch
import com.badlogic.gdx.graphics.glutils.ShapeRenderer
import com.badlogic.gdx.utils.viewport.ExtendViewport
import java.io.File
import com.seele.agest.databinding.ActivityMainBinding
import com.seele.agest.databinding.DialogSkinBinding
import com.seele.agest.databinding.DrawerMenuBinding
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.withContext
import java.util.concurrent.Executors

/**
 * 涓荤?????
 * - 涓婂崐灞忥細libGDX + Spine ??????
 * - 涓??崐灞忥細浜?????/ ??????/ 璁剧??/ Kiosk
 *
 * 娉ㄦ剰锛欰ndroidApplication 缁ф?? Activity锛屽洜??よ繖閲屼笉鍐嶇敤 AppCompatActivity??
 * 褰撳墠鍏堟樉??1_idle锛涗簨浠跺埌杈炬???setMood() 鍒囧姩浣???
 */
class MainActivity : AndroidApplication(), ApplicationListener {

    private lateinit var binding: ActivityMainBinding
    private lateinit var prefs: Prefs
    private val adapter = EventAdapter()
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)

    private lateinit var batch: PolygonSpriteBatch
    private lateinit var camera: OrthographicCamera
    private lateinit var viewport: ExtendViewport
    private var gradient: ShapeRenderer? = null
    private var gradientCamera: OrthographicCamera? = null
    private val gradientTop = com.badlogic.gdx.graphics.Color.valueOf("121A2B")
    private val gradientBottom = com.badlogic.gdx.graphics.Color.valueOf("0C1220")
    private lateinit var spine: SpineBundle
    private var uiBg: com.badlogic.gdx.graphics.Texture? = null
    private var currentMood: String = "IDLE"
    private var lastAnimatedId: Int = -1
    private lateinit var voice: VoiceEngine
    private val mihoyo = MihoyoClient()
    private lateinit var agent: AgentEngine
    private lateinit var memory: ConversationMemory
    private val audioExecutor = Executors.newSingleThreadExecutor()
    private var recording = false
    private var focusEndAt = 0L
    private var focusTotalMs = 0L
    private val focusHandler = Handler(Looper.getMainLooper())
    private var menuOverlay: FrameLayout? = null
    private var menuPanel: View? = null
    private var skinOverlay: FrameLayout? = null
    private var settingsOverlay: FrameLayout? = null
    private var weatherLocateAfterGrant: (() -> Unit)? = null
    private val WEATHER_LOC_RC = 7712
    private var settingsRefresh: (() -> Unit)? = null
    private val uiHandler = Handler(Looper.getMainLooper())

    /** 中枢下发的天气（WS → Service → 本广播），收到即刷新 HUD，避免两端数字不一致。 */
    private val weatherRx = object : android.content.BroadcastReceiver() {
        override fun onReceive(c: android.content.Context?, i: android.content.Intent?) {
            runCatching { WeatherRefresh.onResume(this@MainActivity) }
            runCatching { updateStatus() }
        }
    }

    private fun registerWeatherRx() {
        runCatching {
            val f = android.content.IntentFilter("com.seele.agest.WEATHER")
            if (android.os.Build.VERSION.SDK_INT >= 33) {
                registerReceiver(weatherRx, f, android.content.Context.RECEIVER_NOT_EXPORTED)
            } else {
                @Suppress("UnspecifiedRegisterReceiverFlag")
                registerReceiver(weatherRx, f)
            }
        }
    }
    private var uiState = "STANDBY"
    private var speechSeq = 0
    private val announceQueue = ArrayDeque<String>()
    private var qingDengAt: Long = 0L

    private var firstEventScan = true
    private var listenAfterSpeech = false
    private var conversationActive = false
    private var conversationTurns = 0
    private var conversationEmptyTurns = 0
    private val standbyAction = Runnable { enterStandby("timeout") }

    // ---- 断网陪伴状态机（LOCAL / SYNC / OFFLINE） ----
    private enum class LinkMode { ONLINE, LOCAL_CONFIRM, LOCAL, BRIDGE_DOWN }
    private var linkMode = LinkMode.ONLINE
    private var netAvailable = true
    private var autoLocal = false
    private var manualPetBeforeLocal = false
    private var localSinceAt = 0L
    private var localReason = "net"
    private var localVoiceSpoken = false
    private var bridgeDownSinceAt = 0L
    private var bridgeDownSpoken = false
    private var recovering = false
    private var dimView: View? = null
    private var badgeBlink: ObjectAnimator? = null
    private var localTtsEngine: SystemTtsEngine? = null
    private val offlineHandler = Handler(Looper.getMainLooper())
    private var pendingOfflineConfirm: Runnable? = null
    private var pendingLocalVoice: Runnable? = null

    /** 待机动作：闲置时每隔 18~32 秒随机做一个小动作，避免站着不动。 */
    private val standbyIdleAction = object : Runnable {
        override fun run() {
            if (uiState != "STANDBY" || recording) return
            if (prefs.standbyActions && ::spine.isInitialized && Gdx.app != null) {
                Gdx.app.postRunnable { spine.playStandbyAction() }
            }
            uiHandler.postDelayed(this, 18_000L + (Math.random() * 14_000L).toLong())
        }
    }

    /** 待机语音：安静待机时每隔几分钟说一句，不做动作、不进聆听。 */
    private val standbyVoiceAction = object : Runnable {
        override fun run() {
            Log.d("SeeleAgest", "standbyVoice tick state=$uiState pet=${prefs.petMode} menu=${menuOverlay != null}")
            if (uiState != "STANDBY" || recording || prefs.petMode || !prefs.standbyVoice) {
                uiHandler.postDelayed(this, 20_000L)
                return
            }
            val busy = menuOverlay != null || skinOverlay != null
            if (!busy) {
                val character = voicePackCharacter()
                val proactive = CompanionEngine.maybeIdle(this@MainActivity, character) { setMood(it) }
                Log.d("SeeleAgest", "standbyVoice companion=$proactive")
            }
            val next = if (busy) 20_000L else 150_000L + (Math.random() * 120_000L).toLong()
            uiHandler.postDelayed(this, next)
        }
    }

    private fun exportJson(): org.json.JSONObject {
        val o = org.json.JSONObject()
        o.put("app", "SeeleAgest"); o.put("version", "1.01")
        o.put("exportedAt", System.currentTimeMillis())
        val pr = org.json.JSONObject()
        pr.put("petMode", prefs.petMode); pr.put("standbyVoice", prefs.standbyVoice)
        pr.put("standbyActions", prefs.standbyActions); pr.put("localTts", prefs.localTts)
        pr.put("continuousMode", prefs.continuousMode); pr.put("uiDark", prefs.uiDark)
        pr.put("wakeEnabled", prefs.wakeEnabled); pr.put("displayName", prefs.displayName)
        pr.put("hubEndpoint", prefs.hubEndpoint); pr.put("hubToken", prefs.hubToken); pr.put("homeSsid", prefs.homeSsid)
        o.put("prefs", pr)
        val ms = org.json.JSONArray()
        memory.snapshot().forEach { t -> ms.put(org.json.JSONObject().put("role", t.role).put("content", t.content)) }
        o.put("memory", ms)
        val rs = org.json.JSONArray()
        ReminderCenter.list(this).forEach { r ->
            rs.put(org.json.JSONObject().put("id", r.id).put("at", r.at).put("text", r.text))
        }
        o.put("reminders", rs)
        val mem = org.json.JSONObject()
        mem.put("city", prefs.memoryCity); mem.put("drink", prefs.memoryDrink)
        mem.put("sleep", prefs.memorySleep); mem.put("focus", prefs.memoryFocus); mem.put("note", prefs.memoryNote)
        o.put("localMemory", mem)
        val tsp = getSharedPreferences("toolbox", MODE_PRIVATE)
        val aff = org.json.JSONObject()
        listOf("seele", "seele_black", "elysia").forEach { aff.put(it, tsp.getInt("affection_$it", 0)) }
        o.put("affection", aff)
        return o
    }

    private fun exportNow() {
        runCatching {
            val dir = getExternalFilesDir(null) ?: filesDir
            val f = File(dir, "seele-backup-" + System.currentTimeMillis() + ".json")
            f.writeText(exportJson().toString(2), Charsets.UTF_8)
            SeeleToast.makeText(this, "已导出：" + f.name, android.widget.Toast.LENGTH_LONG).show()
        }.onFailure { SeeleToast.makeText(this, "导出失败：" + it.message, android.widget.Toast.LENGTH_SHORT).show() }
    }

    fun applyBackup(o: org.json.JSONObject): String {
        require(o.optString("app") == "SeeleAgest") { "不是 Seele 备份文件" }
        var n = 0
        val pr = o.optJSONObject("prefs")
        pr?.let {
            prefs.petMode = it.optBoolean("petMode", prefs.petMode)
            prefs.standbyVoice = it.optBoolean("standbyVoice", prefs.standbyVoice)
            prefs.standbyActions = it.optBoolean("standbyActions", prefs.standbyActions)
            prefs.localTts = it.optBoolean("localTts", prefs.localTts)
            prefs.continuousMode = it.optBoolean("continuousMode", prefs.continuousMode)
            prefs.uiDark = it.optBoolean("uiDark", prefs.uiDark)
            prefs.displayName = it.optString("displayName", prefs.displayName).take(12).ifBlank { prefs.displayName }
            it.optString("hubEndpoint").takeIf { v -> v.isNotBlank() }?.let { v -> prefs.hubEndpoint = v }
            it.optString("hubToken").takeIf { v -> v.isNotBlank() }?.let { v -> prefs.hubToken = v }
            it.optString("homeSsid").takeIf { v -> v.isNotBlank() }?.let { v -> prefs.homeSsid = v }
            n += 1
        }
        val ms = o.optJSONArray("memory")
        if (ms != null) {
            memory.clear()
            for (i in 0 until ms.length()) {
                val t = ms.optJSONObject(i) ?: continue
                val content = t.optString("content")
                if (content.isBlank()) continue
                when (t.optString("role")) {
                    "assistant" -> memory.addAssistant(content)
                    else -> memory.addUser(content)
                }
            }
            n += 1
        }
        val rs = o.optJSONArray("reminders")
        if (rs != null) {
            ReminderCenter.list(this).forEach { r -> ReminderCenter.remove(this, r.id) }
            val now = System.currentTimeMillis()
            for (i in 0 until rs.length()) {
                val r = rs.optJSONObject(i) ?: continue
                val at = r.optLong("at")
                if (at > now) ReminderCenter.add(this, at, r.optString("text").take(80))
            }
            n += 1
        }
        val mem = o.optJSONObject("localMemory")
        if (mem != null) {
            prefs.memoryCity = mem.optString("city")
            prefs.memoryDrink = mem.optString("drink")
            prefs.memorySleep = mem.optString("sleep")
            prefs.memoryFocus = mem.optString("focus")
            prefs.memoryNote = mem.optString("note")
            val ts = System.currentTimeMillis()
            listOf("city", "drink", "sleep", "focus", "note").forEach { k ->
                prefs.setMemTs(k, if (mem.optString(k).isBlank()) 0L else ts)
            }
            n += 1
        }
        val aff = o.optJSONObject("affection")
        if (aff != null) {
            val tsp = getSharedPreferences("toolbox", MODE_PRIVATE)
            listOf("seele", "seele_black", "elysia").forEach { k -> tsp.edit().putInt("affection_$k", aff.optInt(k, 0)).apply() }
            n += 1
        }
        return "已恢复 $n 组数据（记忆 ${memory.snapshot().size} 条 / 提醒 ${ReminderCenter.list(this).size} 条）"
    }

    private fun runCliImport(path: String) {
        uiHandler.postDelayed({
            runCatching { applyBackup(org.json.JSONObject(java.io.File(path).readText())) }
                .onSuccess { msg -> DiagLog.log("restore", "cli applied " + msg); SeeleToast.makeText(this, msg, android.widget.Toast.LENGTH_LONG).show() }
                .onFailure { e -> DiagLog.log("restore", "cli failed " + e.message) }
        }, 1200L)
    }

    private fun importNow(uri: android.net.Uri) {
        runCatching {
            val text = contentResolver.openInputStream(uri)?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }
                ?: throw RuntimeException("读不到文件")
            applyBackup(org.json.JSONObject(text))
        }.onSuccess { msg ->
            DiagLog.log("restore", "applied " + msg)
            SeeleToast.makeText(this, msg, android.widget.Toast.LENGTH_LONG).show()
            recreate()
        }.onFailure { e ->
            SeeleToast.makeText(this, "导入失败：" + e.message, android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun pickImport() {
        val i = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "application/json"
        }
        startActivityForResult(i, 2012)
    }

    private fun maybeAutoRestore() {
        uiHandler.postDelayed({
            if (kioskOn) return@postDelayed
            val autoSp = getSharedPreferences("seele_auto_restore", MODE_PRIVATE)
            if (autoSp.getBoolean("done", false)) return@postDelayed
            val empty = prefs.memoryCity.isBlank() && prefs.memoryDrink.isBlank() &&
                prefs.memorySleep.isBlank() && prefs.memoryFocus.isBlank() && prefs.memoryNote.isBlank()
            DiagLog.log("restore", "check empty=" + empty + " city=" + prefs.memoryCity + " mem=" + memory.snapshot().size)
            if (!empty) return@postDelayed
            val dir = getExternalFilesDir(null) ?: return@postDelayed
            val f = dir.listFiles { x -> x.name.startsWith("seele-backup-") && x.name.endsWith(".json") }
                ?.maxByOrNull { it.lastModified() } ?: run { DiagLog.log("restore", "no backup file"); return@postDelayed }
            DiagLog.log("restore", "prompt " + f.name)
            android.app.AlertDialog.Builder(this)
                .setTitle("发现备份")
                .setMessage("检测到 " + f.name + "，要恢复记忆与设置吗？")
                .setPositiveButton("恢复") { _, _ ->
                    runCatching { applyBackup(org.json.JSONObject(f.readText())) }
                        .onSuccess { msg ->
                            DiagLog.log("restore", "auto applied " + msg)
                            getSharedPreferences("seele_auto_restore", MODE_PRIVATE).edit().putBoolean("done", true).apply()
                            SeeleToast.makeText(this, msg, android.widget.Toast.LENGTH_LONG).show(); recreate()
                        }
                        .onFailure { e -> SeeleToast.makeText(this, "恢复失败：" + e.message, android.widget.Toast.LENGTH_SHORT).show() }
                }
                .setNegativeButton("忽略", null)
                .show()
        }, 1600)
    }

    private fun encryptBackup(json: String, pass: String): String {
        val keyBytes = java.security.MessageDigest.getInstance("SHA-256").digest(("seele:" + pass).toByteArray())
        val key = javax.crypto.spec.SecretKeySpec(keyBytes, "AES")
        val iv = ByteArray(12).also { java.security.SecureRandom().nextBytes(it) }
        val cipher = javax.crypto.Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(javax.crypto.Cipher.ENCRYPT_MODE, key, javax.crypto.spec.GCMParameterSpec(128, iv))
        val ct = cipher.doFinal(json.toByteArray())
        val all = iv + ct
        return "SEELE1:" + android.util.Base64.encodeToString(all, android.util.Base64.NO_WRAP)
    }

    private fun syncWebdav(onDone: (Boolean, String) -> Unit) {
        val url = prefs.webdavUrl.trim().trimEnd('/')
        val user = prefs.webdavUser
        val pass = prefs.webdavPass
        if (url.isBlank()) { onDone(false, "WebDAV 地址为空"); return }
        Thread {
            runCatching {
                val body = encryptBackup(exportJson().toString(), pass).toByteArray()
                val conn = java.net.URL(url + "/seele-backup.enc").openConnection() as java.net.HttpURLConnection
                conn.requestMethod = "PUT"
                conn.doOutput = true
                conn.connectTimeout = 8000
                conn.readTimeout = 8000
                conn.setRequestProperty("Content-Type", "text/plain; charset=utf-8")
                if (user.isNotBlank() || pass.isNotBlank()) {
                    val auth = android.util.Base64.encodeToString((user + ":" + pass).toByteArray(), android.util.Base64.NO_WRAP)
                    conn.setRequestProperty("Authorization", "Basic " + auth)
                }
                conn.outputStream.use { it.write(body) }
                val code = conn.responseCode
                conn.disconnect()
                if (code !in 200..299) throw RuntimeException("HTTP " + code)
            }.onSuccess {
                val now = System.currentTimeMillis()
                prefs.lastSyncAt = now
                runOnUiThread { onDone(true, "已同步 · " + java.text.SimpleDateFormat("MM-dd HH:mm", java.util.Locale.CHINA).format(java.util.Date(now))) }
            }.onFailure {
                runOnUiThread { onDone(false, "同步失败：" + (it.message ?: "网络错误")) }
            }
        }.start()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = Prefs(this)
        prefs.migrateQuietDefaultOff()
        prefs.fixFullDayQuiet()
        prefs.skinIndex = SpineSkins.normalize(prefs.skinIndex)
        Theme.character = SpineSkins.currentCharacter(prefs)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        registerWeatherRx()
        runCatching { UpdateGuard.check(this) }
        if (intent?.getBooleanExtra("updateForceTest", false) == true) {
            uiHandler.postDelayed({
                val cur = runCatching {
                    packageManager.getPackageInfo(packageName, 0).versionName
                }.getOrNull() ?: "?"
                runCatching { UpdateGuard.showForced(this, cur, "9.9.9") }
            }, 1500L)
        }
        intent?.getStringExtra("debugGame")?.let { prefs.gameMode = it }
        intent?.getStringExtra("debugSkin")?.toIntOrNull()?.let { prefs.skinIndex = it }
        intent?.getStringExtra("debugStarTheme")?.let { prefs.starTheme = it }
        intent?.getStringExtra("debugStarPower")?.toIntOrNull()?.let { pw ->
            HubRuntime.starPower = pw
            HubRuntime.starMax = intent.getStringExtra("debugStarMax")?.toIntOrNull() ?: 240
            HubRuntime.starAt = System.currentTimeMillis()
            if (intent.getBooleanExtra("debugVoiceStar", false)) {
                val who = if (Theme.star) "elysia" else "seele"
                StandbyVoiceBank.playText(this, who, "开拓者，你的体力溢出啦，快上车！", onMood = { })
                uiHandler.postDelayed({ StandbyVoiceBank.playText(this, who, "新的一周，要记得去打模拟宇宙哦~", onMood = { }) }, 6000L)
            }
        }
        Theme.starTheme = prefs.starTheme
        Theme.star = prefs.gameMode == "starrail"
        if (Theme.star) {
            val skin = SpineSkins.byIndex(prefs.skinIndex)
            if (skin.assetBase.contains("march")) prefs.starTheme = "march"
            if (skin.assetBase.contains("firefly")) prefs.starTheme = "firefly"
            Theme.starTheme = prefs.starTheme
        }
        if (Theme.star) {
            // 星铁模式下也允许自由切皮肤：以前这里把非 star_ 皮肤强制改成不存在的 10，
            // 导致点任何希儿/爱莉希雅皮肤都被重置（表现为“皮肤切换不了”）。
            Theme.character = SpineSkins.currentCharacter(prefs)
        }
        runCatching {
            registerReceiver(object : android.content.BroadcastReceiver() {
                override fun onReceive(c: android.content.Context?, i: android.content.Intent?) { recreate() }
            }, android.content.IntentFilter("com.seele.agest.GAME_MODE"))
        }
        runCatching {
            registerReceiver(object : android.content.BroadcastReceiver() {
                override fun onReceive(c: android.content.Context?, i: android.content.Intent?) {
                    val list = EventRepository.events.value
                    adapter.submitList(list)
                    binding.recycler.scrollToPosition(0)
                    binding.tvEmpty.visibility = if (list.isEmpty()) View.VISIBLE else View.GONE
                }
            }, android.content.IntentFilter("com.seele.agest.EVENT_REFRESH"))
        }
        startChargeTicker()
        ChargeNotifier.register(this)
        if (Theme.elysia) {
            val tint = View(this).apply {
                tag = "pinkThemeTint"
                isClickable = false
                background = android.graphics.drawable.GradientDrawable(
                    android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                    intArrayOf(0x33FFB8D2, 0x14FF9EC4, 0x0AFFE0EC)
                )
            }
            (binding.root as android.view.ViewGroup).addView(tint, 1, android.view.ViewGroup.LayoutParams(-1, -1))
        }
        // 宽屏（真我 Q3 等 2400×1080）把主内容列放宽，日志流不再挤在左窄条里。
        if (resources.displayMetrics.widthPixels >= 2300) {
            binding.contentPanel?.let { panel ->
                panel.layoutParams = panel.layoutParams.apply {
                    width = (resources.displayMetrics.widthPixels * 0.56f).toInt()
                }
            }
        }
        // 精简顶部 HUD：只保留天气、电量、网速；设备温度不再展示。
        (binding.tvDeviceTemp?.parent as? View)?.visibility = View.GONE
        AppContextHolder.init(this)
        DiagLog.log("app", "onCreate version=${AppInfo.shortVersion}")
        AgentTools.attach(this)
        if (android.os.Build.VERSION.SDK_INT >= 28) {
            window.attributes = window.attributes.apply {
                layoutInDisplayCutoutMode = android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_DEFAULT
            }
        }
        applyContentInsets()
        intent?.getStringExtra("importPath")?.let { ip -> runCliImport(ip) }
        intent?.getStringExtra("fakeMinHub")?.let { fm ->
            uiHandler.postDelayed({ HubRuntime.minHub = fm; refreshHubBanner() }, 3500L)
        }
        intent?.getStringExtra("fakeHubVersion")?.let { fv ->
            HubRuntime.hubVersion = fv
            uiHandler.postDelayed({ refreshHubBanner() }, 1200L)
        }
        if (intent?.getBooleanExtra("quietDialog", false) == true) {
            uiHandler.postDelayed({ if (!isFinishing) showQuietDialog() }, 1500L)
        }
        if (intent?.getBooleanExtra("testEvent", false) == true) {
            uiHandler.postDelayed({ if (!isFinishing) sendTest() }, 1800L)
        }
        // 调试：`--es weatherCoords "34.57024,105.88965"` 直接把天气对齐到 PC 同点。
        // 调试：`--es careTest rain|cold|snow` 直接播关怀语（验证角色原声）。
        intent?.getStringExtra("careTest")?.let { kind ->
            uiHandler.postDelayed({
                if (isFinishing) return@postDelayed
                when (kind) {
                    "cold" -> careSay("外面只有 3℃，记得添件外套。", "外面有点冷，记得添件外套。")
                    "snow" -> careSay("下雪啦，出门注意路滑，穿暖一点。")
                    "rain" -> careSay("今天有雨，出门记得带伞。", "记得带伞，路上小心。")
                }
            }, 2000L)
        }
        intent?.getStringExtra("weatherCoords")?.let { v ->
            prefs.weatherCoords = v
            uiHandler.postDelayed({ runCatching { WeatherRefresh.refreshNow(this) { } } }, 1200L)
        }
        intent?.getStringExtra("asrWav")?.let { wp ->
            Thread {
                val dir = java.io.File(wp)
                val files = if (dir.isDirectory) dir.listFiles()?.filter { it.extension == "wav" }?.sortedBy { it.name } ?: emptyList() else listOf(dir)
                for (f in files) {
                    val bytes = runCatching { f.readBytes() }.getOrNull()
                    val t = if (bytes == null) null else SherpaAsrEngine.transcribe(this, bytes)
                    val fixed = t?.let { SpeechTextNormalizer.fix(it) }
                    DiagLog.log("asr", "test file=" + f.name + " raw=" + (t ?: "<null>") + " fixed=" + (fixed ?: "<null>"))
                }
                runOnUiThread { SeeleToast.makeText(this, "ASR test done: " + files.size, android.widget.Toast.LENGTH_LONG).show() }
            }.start()
        }
        intent?.getStringExtra("exportPath")?.let { ep ->
            uiHandler.postDelayed({
                runCatching { java.io.File(ep).writeText(exportJson().toString(2)) }
                    .onSuccess { DiagLog.log("restore", "cli exported " + ep) }
                    .onFailure { e -> DiagLog.log("restore", "cli export failed " + e.message) }
            }, 1600L)
        }
        if (intent?.getBooleanExtra("clearAdmin", false) == true) {
            runCatching {
                val dpm = getSystemService(android.app.admin.DevicePolicyManager::class.java)
                dpm.clearDeviceOwnerApp(packageName)
                dpm.removeActiveAdmin(android.content.ComponentName(this, SeeleDeviceAdminReceiver::class.java))
                DiagLog.log("kiosk", "admin cleared by hook")
            }.onFailure { e -> DiagLog.log("kiosk", "clear admin failed: " + e.message) }
        }
        maybeAutoRestore()

        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        applyImmersive()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            window.attributes = window.attributes.apply {
                layoutInDisplayCutoutMode =
                    WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
        }

        prefs = Prefs(this)
        prefs.migrateQuietDefaultOff()

        Theme.dark = prefs.uiDark
        // 离线桌宠模式不会启动 AssistantService；Activity 也注册一份，保证插电有角色提示音。
        ChargeNotifier.register(this)
        runCatching { MemoryStore.get(this).purgeBadAsr() }

        // GLSurfaceView 蹇呴???setContentView 涔??悗鎸傚埌 avatarHost??
        val glView = initializeForView(this)
        binding.avatarHost.addView(
            glView,
            0,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        glView.isClickable = false
        binding.petTouchArea?.setOnClickListener {
            when {
                currentMood == "SPEAK" -> interruptSpeechAndListen()
                prefs.petMode -> petTap()
                uiState == "STANDBY" -> enterListening("touch")
            }
        }

        AppState.kioskUnlockRequest = {
            runOnUiThread {
                DiagLog.log("hub", "收到 unlock_phone，kioskLocked=${prefs.kioskLocked}")
                if (prefs.kioskLocked) runCatching { unlockKiosk("hub") }
            }
        }
        // 自动化测试入口：adb shell am start -n com.seele.agest/.MainActivity --ez kiosk_lock true
        if (intent?.getBooleanExtra("kiosk_lock", false) == true && !prefs.kioskLocked) {
            prefs.kioskLocked = true
            DiagLog.log("hub", "kiosk_lock extra: 进入锁定")
        }
        initOfflineCompanion()
        if (prefs.kioskLocked) binding.root.post { restoreKioskOverlay() }
        maybeRequestBatteryOptimization()

        binding.recycler.layoutManager = LinearLayoutManager(this)
        binding.recycler.adapter = adapter

        binding.btnMenu.setOnClickListener { toggleTopMenu() }
        binding.root.setOnClickListener {
            when {
                currentMood == "SPEAK" -> interruptSpeechAndListen()
                prefs.petMode -> petTap()
                uiState == "STANDBY" -> enterListening("touch")
            }
        }
        binding.standbyTouchArea?.setOnClickListener {
            if (currentMood == "SPEAK") interruptSpeechAndListen()
            else if (!prefs.petMode && uiState == "STANDBY") enterListening("touch")
        }

        if (prefs.wakeEnabled && !prefs.petMode) startWakeService()

        if (prefs.petMode != prefs.localTts) prefs.localTts = prefs.petMode
        initVoice()
        VoiceCenter.ensureLoaded(this)
        VoiceCenter.dnd = prefs.dnd
        memory = ConversationMemory(this)
        initAgent()
        handleWakeIntent(intent)
        debugVoiceGate(intent)
        if (intent?.getBooleanExtra("localSpeakTest", false) == true) {
            binding.root.postDelayed({ speakLocal("电脑那边的连接断开了，我会陪着你的。") }, 1600)
        }
        intent?.getStringExtra("speakText")?.takeIf { it.isNotBlank() }?.let { line ->
            binding.root.postDelayed({ speakLocal(line) }, 1600)
        }
        focusEndAt = prefs.focusEndAt
        if (focusEndAt > System.currentTimeMillis()) scheduleFocusFinish()
        binding.root.postDelayed({ showBriefingIfNeeded() }, 1500)
        binding.root.postDelayed({ showFestivalIfNeeded() }, 3200)

        scope.launch {
            EventRepository.events.collect { list ->
                if (prefs.petMode) {
                    adapter.submitList(emptyList())
                    binding.tvCount.text = ""
                    binding.tvEmpty.visibility = View.VISIBLE
                    return@collect
                }
                // 新事件插到 index 0 时，RecyclerView 会保持「原首条」可见，把新卡顶到视口上方；
                // 判断当前是否停在顶部（0/1），是就把视口拉回 0，保证新卡立刻可见。
                val lmNow = binding.recycler.layoutManager as? androidx.recyclerview.widget.LinearLayoutManager
                val nearTop = (lmNow?.findFirstVisibleItemPosition() ?: 0) <= 1
                adapter.submitList(list) {
                    if (nearTop && list.isNotEmpty()) binding.recycler.scrollToPosition(0)
                }
                binding.tvEmpty.visibility = if (list.isEmpty()) View.VISIBLE else View.GONE
                binding.tvCount.text = ""

                val newest = list.firstOrNull()
                if (firstEventScan) {
                    firstEventScan = false
                    lastAnimatedId = newest?.id ?: -1
                    return@collect
                }
                if (newest != null && newest.id != lastAnimatedId && uiState == "STANDBY" && !prefs.petMode) {
                    lastAnimatedId = newest.id
                    transient("事件：${newest.message}", 2800L)
                    // 卡片到达时角色做一个开心的动作（睁眼/微笑的 cheer 动作），与语音播报同步。
                    Gdx.app?.postRunnable { runCatching { spine.cheer() } }
                    DiagLog.log("voice", "evt gate id=" + newest.id + " state=" + uiState + " pet=" + prefs.petMode)
                    if (VoiceCenter.isDuplicate(newest.event, newest.message)) {
                        return@collect
                    }
                    if (newest.event == "KIOSK_UNLOCK") {
                        val did = android.provider.Settings.Secure.getString(
                            contentResolver, android.provider.Settings.Secure.ANDROID_ID
                        ) ?: ""
                        if (newest.message.trim() == "$did:seele-kiosk") {
                            unlockKiosk("pc")
                        } else {
                            DiagLog.log("kiosk", "pc unlock rejected did=" + did.take(6))
                        }
                        return@collect
                    }
                    if (kioskOn) {
                        kioskNote(newest.event.removePrefix("BETTERGI_") + ": " + newest.message.take(24))
                        if (newest.priority == "high" || newest.event.contains("STUCK") ||
                            newest.event.contains("ERROR")
                        ) {
                            speak("电脑那边：" + newest.message.take(20))
                        }
                        return@collect
                    }
                    if (newest.message.length > 40 && !newest.event.startsWith("device.") &&
                        newest.event != "reminder" && newest.event != "mihoyo.roster"
                    ) {
                        lightOnly("事件：${newest.message.take(60)}")
                        if (newest.priority == "high") VoiceCenter.beep(this@MainActivity, "warn")
                        return@collect
                    }
                    if (prefs.dnd || VoiceCenter.dnd) {
                        lightOnly("事件：" + newest.message.take(40))
                        return@collect
                    }
                    val act = VoiceCenter.takeAction(this@MainActivity, newest.event, newest.message)
                    if (act != null) {
                        DiagLog.log(
                            "notify",
                            "id=" + act.ruleId + " mode=" + act.mode + " ev=" + newest.event.take(20)
                        )
                        if (act.mode == "silent") {
                            flashBlue()
                            return@collect
                        }
                        if (act.vibrate) vibrateShort(35)
                        if (act.beep) VoiceCenter.beep(this@MainActivity, "ok")
                        if (act.mode == "stuck") {
                            setMood("WORRIED")
                            showSweat()
                            Gdx.app?.postRunnable { runCatching { spine.think() } }
                        } else {
                            setMood(if (newest.priority == "high") "ANNOYED" else "SPEAK")
                        }
                        if (act.line != null) {
                            if (prefs.eventVoice && !inQuietHours()) speak(act.line)
                            else lightOnly("事件：" + newest.message.take(40))
                        }
                        if (newest.event.startsWith("device.") || newest.event == "reminder") scheduleStandby(4000L)
                        return@collect
                    }
                    when {
                        newest.event.startsWith("device.") || newest.event == "reminder" -> {
                            setMood("SPEAK")
                            val ann = eventAnnouncement(newest)
                            // 优先用角色语音包播报；没有录音才退回系统 TTS。
                            if (!StandbyVoiceBank.playAny(this@MainActivity, SpineSkins.currentCharacter(prefs), listOf(ann))) speak(ann)
                            scheduleStandby(4000L)
                        }
                        newest.event == "mihoyo.roster" -> {
                            setMood("HAPPY")
                            scheduleStandby(3000L)
                        }
                        else -> {
                            val line = eventSpeakLine(newest)
                            if (line != null && prefs.eventVoice && !inQuietHours()) {
                                setMood("SPEAK")
                                speak(line)
                            } else {
                                lightOnly("事件：" + newest.message.take(40))
                            }
                        }
                    }
                    return@collect
                }
                if (newest != null && newest.id != lastAnimatedId && ::spine.isInitialized) {
                    lastAnimatedId = newest.id
                    if (newest.event == "KIOSK_UNLOCK") {
                        val did = android.provider.Settings.Secure.getString(
                            contentResolver, android.provider.Settings.Secure.ANDROID_ID
                        ) ?: ""
                        if (newest.message.trim() == "$did:seele-kiosk") unlockKiosk("pc")
                        return@collect
                    }
                    if (kioskOn) {
                        kioskNote(newest.event.removePrefix("BETTERGI_") + ": " + newest.message.take(24))
                        if (newest.priority == "high" || newest.event.contains("STUCK") ||
                            newest.event.contains("ERROR")
                        ) speak("电脑那边：" + newest.message.take(20))
                        return@collect
                    }
                    when {
                        newest.priority == "high" -> {
                            setMood("ANNOYED")
                            speak(
                                if (isElysia()) {
                                    listOf("我在这里哦～", "出错啦，要一起看看吗？").random()
                                } else {
                                    listOf("我在这里。", "出错了，要看看吗？").random()
                                }
                            )
                        }
                        newest.event.contains("reward") || newest.event.contains("end") -> {
                            setMood("HAPPY")
                            speak(
                                if (isElysia()) {
                                    listOf("完成啦，真棒～", "辛苦啦，给你一朵小花。").random()
                                } else {
                                    listOf("完成了，辛苦了。", "辛苦了，真的很努力了。").random()
                                }
                            )
                        }
                        newest.event.contains("start") -> {
                            setMood("SPEAK")
                            speak(lineFor("开始啦，我在这儿。", "开始啦，我陪着你～"))
                        }
                        newest.event.contains("screenshot") || newest.event.contains("shot") -> {
                            setMood("THINK")
                            speak(lineFor("看到了。", "我看到啦～"))
                        }
                        else -> {
                            setMood("WAVE")
                            speak(lineFor("有新的动静。", "有新的动静呢～"))
                        }
                    }
                }
            }
        }

        startAssistant()
        updateStatus()
        // 中枢状态由服务层异步维护，UI 定期轻量刷新（不触发网络探测）
        offlineHandler.postDelayed(object : Runnable {
            override fun run() {
                runCatching { updateStatus() }
                offlineHandler.postDelayed(this, 10_000L)
            }
        }, 5_000L)
        updatePetUi()
        enterStandby("launch")
    }

    // ---------------- Spine / libGDX ----------------

    override fun create() {
        batch = PolygonSpriteBatch()
        camera = OrthographicCamera()
        viewport = ExtendViewport(VIEW_W, VIEW_H, camera)
        viewport.update(Gdx.graphics.width, Gdx.graphics.height, true)
        camera.position.set(viewport.worldWidth / 2f, viewport.worldHeight / 2f, 0f)
        camera.update()

        spine = buildSpine(prefs.skinIndex)
        loadBgFrame(0)
    }

    private fun isElysia(): Boolean =
        SpineSkins.currentCharacter(prefs) == "elysia"

    /** 语音包按皮肤细分：黑希使用独立模型。 */
    private fun voicePackCharacter(): String = when {
        isElysia() -> "elysia"
        prefs.skinIndex == 2 -> "seele_black"
        else -> "seele"
    }

    /** 同一句话按当前角色取不同说法，禁止爱莉希雅说希儿专属台词。 */
    private fun lineFor(seele: String, elysia: String): String =
        if (isElysia()) elysia else seele

    private var bgFrame = 0
    private var bgClock = 0f
    private var bgTexture: com.badlogic.gdx.graphics.Texture? = null
    private var bgPixmap: com.badlogic.gdx.graphics.Pixmap? = null
    private var bgLoading = false
    private var bgGen = 0
    private val bgExecutor = java.util.concurrent.Executors.newSingleThreadExecutor()

    private fun bgCharKey(): String = when (SpineSkins.currentCharacter(prefs)) {
        "elysia" -> "hall"
        else -> "sea"
    }

    private fun bgDir(): String {
        val dir = "bg/" + bgCharKey()
        val exists = runCatching { assets.list(dir)?.isNotEmpty() == true }.getOrDefault(false)
        return if (exists) dir else "bg/sea"
    }

    private fun bgFrameCount(): Int = if (bgDir() == "bg/sea") 242 else 1

    private fun requestBgFrame(index: Int) {
        if (Gdx.app == null || bgLoading) return
        bgLoading = true
        val gen = bgGen
        val name = String.format("f_%06d.jpg", (index % bgFrameCount()) + 1)
        val path = bgDir() + "/" + name
        bgExecutor.execute {
            val pm = runCatching { com.badlogic.gdx.graphics.Pixmap(Gdx.files.internal(path)) }.getOrNull()
            bgLoading = false
            if (pm == null) return@execute
            if (gen != bgGen) {
                pm.dispose()
                return@execute
            }
            Gdx.app.postRunnable {
                if (gen != bgGen) {
                    pm.dispose()
                } else {
                    bgPixmap?.dispose()
                    bgPixmap = pm
                }
            }
        }
    }

    private fun pumpBgTexture() {
        val pm = bgPixmap ?: return
        bgPixmap = null
        if (bgTexture == null) {
            bgTexture = com.badlogic.gdx.graphics.Texture(pm.width, pm.height, com.badlogic.gdx.graphics.Pixmap.Format.RGB888).apply {
                setFilter(
                    com.badlogic.gdx.graphics.Texture.TextureFilter.Linear,
                    com.badlogic.gdx.graphics.Texture.TextureFilter.Linear
                )
            }
        }
        bgTexture?.draw(pm, 0, 0)
        pm.dispose()
        uiBg = bgTexture
        requestBgFrame(bgFrame + 1)
    }

    private fun loadBgFrame(index: Int) {
        bgFrame = index % bgFrameCount()
        requestBgFrame(bgFrame)
    }

    private var starCard: android.widget.TextView? = null
    private val starTick = object : Runnable {
        override fun run() {
            updateStarCard()
            if (!isFinishing && starCard?.visibility == android.view.View.VISIBLE) uiHandler.postDelayed(this, 15000L)
        }
    }

    private fun applyStarCard() {
        starCard?.visibility = android.view.View.GONE; return
        if (starCard == null) {
            val tv = android.widget.TextView(this).apply {
                textSize = 12f
                setTextColor(Theme.ink)
                setPadding(dp(18), dp(12), dp(18), dp(12))
                background = HoloMemoryPanelDrawable(this@MainActivity)
            }
            val lp = android.widget.FrameLayout.LayoutParams(dp(220), android.widget.FrameLayout.LayoutParams.WRAP_CONTENT).apply {
                leftMargin = dp(36); topMargin = dp(196)
            }
            (binding.root as android.view.ViewGroup).addView(tv, lp)
            starCard = tv
        }
        starCard!!.visibility = android.view.View.VISIBLE
        updateStarCard()
        uiHandler.removeCallbacks(starTick)
        uiHandler.postDelayed(starTick, 15000L)
    }

    private fun updateStarCard() {
        val tv = starCard ?: return
        val p = HubRuntime.starPower
        val m = HubRuntime.starMax
        val rec = HubRuntime.starRecoverSec
        val left = if (p >= 0 && m > 0) "${p}/${m}" else "--/--"
        val eta = when {
            p < 0 || m <= 0 -> "等待中枢数据"
            p >= m -> "已溢出"
            rec > 0 -> {
                val sec = ((m - p).coerceAtLeast(1) * rec).toLong()
                val h = sec / 3600; val mm = (sec % 3600) / 60
                "约 ${h}h${mm}m 回满"
            }
            else -> "恢复中"
        }
        tv.text = "开拓力\n$left\n$eta\n${HubRuntime.starUid.ifBlank { "未绑定 UID" }}"
    }

    private fun updateBackground(delta: Float) {
        pumpBgTexture()
        bgClock += delta
        if (bgClock < 1f / 8f) return
        bgClock = 0f
        bgFrame = (bgFrame + 1) % bgFrameCount()
        if (bgPixmap == null) requestBgFrame(bgFrame)
    }

    private fun toggleBackground() {
        // 目前只保留量子之海；终焉之茧已下线，后续加背景时再恢复切换。
        prefs.phoneBg = 1
    }

    private fun buildSpine(index: Int): SpineBundle {
        val skin = SpineSkins.byIndex(index)
        val bundle = try {
            val json = Gdx.files.internal("spine/${skin.assetBase}.json")
            if (json.exists()) {
                SpineBundle(Gdx.files.internal("spine/${skin.assetBase}.atlas"), json, true)
            } else {
                SpineBundle(
                    Gdx.files.internal("spine/${skin.assetBase}.atlas"),
                    Gdx.files.internal("spine/${skin.assetBase}.skel")
                )
            }
        } catch (t: Throwable) {
            DiagLog.log("spine", "build fail skin=$index ${skin.assetBase}: ${t.message}")
            if (index == 4) throw t
            prefs.skinIndex = 4
            return buildSpine(4)
        }
        bundle.playIdle()
        bundle.advance(0f)
        fitSpine(bundle)
        return bundle
    }

    /** 所有角色/皮肤统一按“头骨—脚骨”身体高度与脚底锚点定位。 */
    /** 所有皮肤统一按可见包围盒：同一顶部、同一高度、同一水平中心。 */
    private fun fitSpine(bundle: SpineBundle) {
        // 脚底统一；Elysia 的头部骨骼离头顶更远，按同一身体骨高会显得偏小，单独补 18%。
        val bodyScale = if (isElysia()) {
            // 爱愿妖精的裙摆/头饰更宽，单独缩一档
            if (prefs.skinIndex == 5) 0.85f else 1.0f
        } else 1.0f
        bundle.fitToBoneAtFeet(
            viewport.worldWidth * 0.84f,
            VIEW_H * 0.09f,
            VIEW_H * 0.38f * bodyScale
        )
        com.badlogic.gdx.Gdx.app.log("SeeleAgest", "fitSpine skin=${prefs.skinIndex} elysia=${isElysia()} bodyScale=$bodyScale")
    }

    private fun setSkin(index: Int) {
        if (!::spine.isInitialized || Gdx.app == null) return
        if (::voice.isInitialized) {
            voice.shutdown()
            initVoice()
        }
        Gdx.app.postRunnable {
            val old = spine
            spine = buildSpine(index)
            old.dispose()
            currentMood = "IDLE"
        }
    }

    private fun showSkinPicker() {
        if (skinOverlay != null) return
        menuOverlay?.let { (binding.root as ViewGroup).removeView(it) }
        menuOverlay = null
        val density = resources.displayMetrics.density
        val screenW = resources.displayMetrics.widthPixels
        val screenH = resources.displayMetrics.heightPixels
        fun dp(v: Int) = (v * density).toInt()

        // 左 55% 完全留给 Spine 模型：overlay 不铺任何遮罩
        val overlay = FrameLayout(this).apply {
            isClickable = true
            setOnClickListener { dismissSkinPicker() }
        }
        val panelW = (screenW * 0.45f).toInt()

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(this@MainActivity)
            setPadding(dp(14), dp(12), dp(12), dp(12))
            isClickable = true
        }

        // 头部：< 在最左，然后标题
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val back = TextView(this).apply {
            text = ""
            setCompoundDrawablesWithIntrinsicBounds(R.drawable.ic_back, 0, 0, 0)
            setTextColor(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF1B2534.toInt())
            compoundDrawables.forEach { it?.setTint(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF1B2534.toInt()) }
            textSize = 26f
            gravity = Gravity.CENTER
            setPadding(0, 0, dp(8), 0)
            setOnClickListener { dismissSkinPicker(); reopenDrawer() }
        }
        header.addView(back, LinearLayout.LayoutParams(dp(30), dp(36)))
        header.addView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(TextView(this@MainActivity).apply {
                text = "选择皮肤"
                setTextColor(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF1B2534.toInt())
                textSize = 17f
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            addView(TextView(this@MainActivity).apply {
                text = "点选即预览"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 8.5f
            })
        }, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(header)
        val tvSkinNow = TextView(this@MainActivity).apply {
            text = ""
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ice))
            textSize = 8.5f
            visibility = View.GONE
        }
        root.addView(tvSkinNow)

        root.addView(View(this).apply {
            setBackgroundColor(ContextCompat.getColor(this@MainActivity, R.color.line))
        }, LinearLayout.LayoutParams(-1, dp(1)).apply {
            topMargin = dp(6)
            bottomMargin = dp(4)
        })

        val scroll = GlowScrollView(this).apply {
            isFillViewport = true
            glowEnabled = false
            isVerticalScrollBarEnabled = false
            isHorizontalScrollBarEnabled = false
            setScrollbarFadingEnabled(true)
        }
        val grid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val accents = intArrayOf(R.color.green, R.color.gold, R.color.rose, R.color.ice)
        fun sectionHeader(text: String): TextView = TextView(this).apply {
            this.text = text
            textSize = 11f
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setPadding(dp(4), dp(8), 0, dp(2))
        }
        val cardViews = mutableListOf<Triple<Int, LinearLayout, TextView>>()
        val rows = SpineSkins.all.chunked(2)
        rows.forEachIndexed { rowIndex, pair ->
            if (rowIndex == 0) grid.addView(sectionHeader("希儿"))
            if (pair.first().index >= 4 && (rowIndex == 0 || rows[rowIndex - 1].first().index < 4)) {
                grid.addView(sectionHeader("爱莉希雅"))
            }
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER
            }
            pair.forEach { skin ->
                val selected = prefs.skinIndex == skin.index
                val card = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(dp(8), dp(6), dp(8), dp(6))
                    background = HoloMemoryPanelDrawable(this@MainActivity)
                    isClickable = true
                    isFocusable = true
                    setOnClickListener {
                        if (prefs.skinIndex != skin.index) {
                            val oldChar = SpineSkins.currentCharacter(prefs)
                            val oldTheme = prefs.starTheme
                            prefs.skinIndex = skin.index
                            if (skin.assetBase.contains("firefly")) prefs.starTheme = "firefly"
                            if (skin.assetBase.contains("march")) prefs.starTheme = "march"
                            setSkin(skin.index)
                            // 背景按角色/星铁主题区分：选皮肤后一律重建，保证背景与主色立即切换。
                            recreate()
                        }
                        cardViews.forEach { (index, view, use) ->
                            use.text = if (prefs.skinIndex == index) "使用中" else ""
                        }
                        tvSkinNow.text = skin.name
                    }
                }
                val badgeRow = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = Gravity.CENTER_VERTICAL
                }
                badgeRow.addView(TextView(this).apply {
                    text = String.format(java.util.Locale.US, "%02d", skin.index + 1)
                    textSize = 8f
                    setTextColor(ContextCompat.getColor(this@MainActivity, accents[skin.index % accents.size]))
                    background = android.graphics.drawable.GradientDrawable().apply {
                        cornerRadius = dp(5).toFloat()
                        setColor(if (Theme.dark) 0x33FFFFFF.toInt() else 0x22000000.toInt())
                    }
                    setPadding(dp(4), dp(1), dp(4), dp(1))
                })
                val use = TextView(this).apply {
                    text = if (selected) "使用中" else ""
                    textSize = 8f
                    gravity = Gravity.END
                    setTextColor(ContextCompat.getColor(this@MainActivity, accents[skin.index % accents.size]))
                }
                badgeRow.addView(use, LinearLayout.LayoutParams(0, -2, 1f))
                card.addView(badgeRow)
                card.addView(TextView(this).apply {
                    text = skin.name
                    textSize = 11f
                    maxLines = 1
                    ellipsize = android.text.TextUtils.TruncateAt.END
                    setTextColor(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF1B2534.toInt())
                    setTypeface(typeface, android.graphics.Typeface.BOLD)
                    setPadding(0, dp(4), 0, 0)
                })
                row.addView(card, LinearLayout.LayoutParams(0, dp(56), 1f).apply {
                    marginStart = dp(3)
                    marginEnd = dp(3)
                    topMargin = dp(3)
                    bottomMargin = dp(3)
                })
                cardViews += Triple(skin.index, card, use)
            }
            if (pair.size == 1) {
                row.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
            }
            grid.addView(row)
        }
        scroll.addView(grid)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))

        overlay.addView(root, FrameLayout.LayoutParams(panelW - dp(8), (screenH * 0.92f).toInt(), Gravity.START or Gravity.TOP).apply {
            leftMargin = dp(8)
            topMargin = dp(12)
            bottomMargin = dp(8)
        })
        overlay.layoutParams = FrameLayout.LayoutParams(-1, -1)
        binding.tvStatus.visibility = View.GONE
        binding.tvBase.visibility = View.GONE
        (binding.root as ViewGroup).addView(overlay, ViewGroup.LayoutParams(-1, -1))
        skinOverlay = overlay
    }

    private fun dismissSkinPicker() {
        skinOverlay?.let { (binding.root as ViewGroup).removeView(it) }
        skinOverlay = null
        binding.tvStatus.visibility = View.VISIBLE
        binding.tvBase.visibility = View.VISIBLE
        resetRootGeometry()
    }

    /** 亮度跟随系统，不再覆盖用户设置。 */
    @Suppress("UNUSED_PARAMETER")
    private fun setScreenBrightness(value: Float) {
        window.attributes = window.attributes.apply {
            screenBrightness = WindowManager.LayoutParams.BRIGHTNESS_OVERRIDE_NONE
        }
    }

    private fun setStatusHierarchy(label: String, value: String, valueColorRes: Int) {
        stopStatusPulse()
        val raw = "$label · $value"
        val sp = SpannableString(raw)
        val labelEnd = label.length + 3
        sp.setSpan(
            ForegroundColorSpan(ContextCompat.getColor(this, R.color.muted)),
            0, labelEnd, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        )
        sp.setSpan(
            ForegroundColorSpan(ContextCompat.getColor(this, valueColorRes)),
            labelEnd, raw.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        )
        binding.tvStatus.text = sp
    }

    private var statusPulse: android.animation.ObjectAnimator? = null

    /** 未连上中枢时：文字呼吸闪烁，替代"桥已断开"这种开发者口吻。 */
    private fun setSearchingStatus() {
        val text = SpannableString("正在寻找中枢…")
        text.setSpan(
            ForegroundColorSpan(ContextCompat.getColor(this, R.color.muted)),
            0, text.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        )
        binding.tvStatus.text = text
        if (statusPulse == null) {
            statusPulse = android.animation.ObjectAnimator
                .ofFloat(binding.tvStatus, "alpha", 1f, 0.45f)
                .apply {
                    duration = 900L
                    repeatMode = android.animation.ValueAnimator.REVERSE
                    repeatCount = android.animation.ValueAnimator.INFINITE
                    start()
                }
        }
    }

    private fun stopStatusPulse() {
        statusPulse?.cancel()
        statusPulse = null
        binding.tvStatus.alpha = 1f
    }

    private fun setModeHierarchy(value: String) {
        val label = "待机"
        val raw = "$label · $value"
        val sp = SpannableString(raw)
        val labelEnd = label.length + 3
        sp.setSpan(
            ForegroundColorSpan(ContextCompat.getColor(this, R.color.muted)),
            0, labelEnd, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        )
        sp.setSpan(
            ForegroundColorSpan(ContextCompat.getColor(this, R.color.ice)),
            labelEnd, raw.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        )
        binding.tvMode?.text = sp
    }

    @Suppress("UNUSED_PARAMETER")
    private fun enterStandby(_reason: String) {
        if (prefs.petMode) return
        uiHandler.removeCallbacks(standbyAction)
        uiState = "STANDBY"
        setScreenBrightness(0.18f)
        binding.tvMode?.text = "轻触唤醒"
        binding.standbyTouchArea?.isClickable = true
        if (::spine.isInitialized && Gdx.app != null) {
            Gdx.app.postRunnable { spine.playIdle() }
        }
        uiHandler.removeCallbacks(standbyIdleAction)
        if (prefs.standbyActions) uiHandler.postDelayed(standbyIdleAction, 12_000L)
        uiHandler.removeCallbacks(standbyVoiceAction)
        if (prefs.standbyVoice) uiHandler.postDelayed(standbyVoiceAction, 25_000L)
    }

    private fun enterListening(trigger: String, announce: String? = null) {
        if (prefs.petMode) {
            petTap()
            return
        }
        if (uiState == "LISTENING" && recording) return
        uiHandler.removeCallbacks(standbyAction)
        uiHandler.removeCallbacks(standbyIdleAction)
        uiHandler.removeCallbacks(standbyVoiceAction)
        uiState = "LISTENING"
        Log.d("SeeleAgest", "conversation enter trigger=$trigger announce=${announce != null}")
        if (announce == null) {
            conversationActive = prefs.continuousMode
            conversationTurns = 0
            conversationEmptyTurns = 0
        } else {
            conversationActive = false
        }
        prefs.lastWakeAt = System.currentTimeMillis()
        setScreenBrightness(1f)
        binding.standbyTouchArea?.isClickable = false
        binding.tvMode?.text = when (trigger) {
            "event" -> "事件唤醒 · 聆听中…"
            "audio" -> "语音唤醒 · 聆听中…"
            "touch" -> "触屏唤醒 · 聆听中…"
            else -> "聆听中…"
        }
        if (::spine.isInitialized && Gdx.app != null) {
            Gdx.app.postRunnable { spine.playListening() }
        }
        if (announce != null) {
            listenAfterSpeech = true
            speak(announce)
        } else {
            listenAfterSpeech = false
            startListening()
        }
        uiHandler.postDelayed(standbyAction, 30_000L)
    }

    private fun scheduleStandby(delayMs: Long) {
        if (prefs.petMode) return
        uiHandler.removeCallbacks(standbyAction)
        uiHandler.postDelayed(standbyAction, delayMs)
    }

    private fun togglePetMode() {
        if (autoLocal) {
            SeeleToast.makeText(this, "当前是断网陪伴模式，联网后可手动切换", Toast.LENGTH_SHORT).show()
            return
        }
        prefs.petMode = !prefs.petMode
        prefs.localTts = prefs.petMode
        if (prefs.petMode) {
            stopService(Intent(this, AssistantService::class.java))
            if (WakeWordService.isRunning) stopWakeService()
        } else {
            startAssistant()
            if (prefs.wakeEnabled) startWakeService()
        }
        voice.shutdown()
        initVoice()
        agent.shutdown()
        initAgent()
        updateStatus()
        updatePetUi()
        if (prefs.petMode) {
            petTap()
            setScreenBrightness(0.6f)
            setStatusHierarchy("陪伴模式", "本地", R.color.ice)
            setModeHierarchy("轻触互动")
            SeeleToast.makeText(this, "已进入陪伴模式", Toast.LENGTH_SHORT).show()
        } else {
            setStatusHierarchy("中枢", "寻找中", R.color.muted)
            Offline.active = true
            setModeHierarchy("轻触唤醒")
            enterStandby("pet-off")
            SeeleToast.makeText(this, "已回到在线模式", Toast.LENGTH_SHORT).show()
        }
    }

    private fun updatePetUi() {
        binding.petTouchArea?.isClickable = true
        binding.root.isClickable = true
        binding.standbyTouchArea?.isClickable = !prefs.petMode
        if (prefs.petMode) {
            binding.tvCount.text = ""
            binding.tvEmpty.text = ""
            binding.tvEmpty.visibility = View.VISIBLE
            adapter.submitList(emptyList())
        } else {
            val list = EventRepository.events.value
            adapter.submitList(list)
            binding.tvEmpty.text = ""
            binding.tvCount.text = ""
            binding.tvEmpty.visibility = if (list.isEmpty()) View.VISIBLE else View.GONE
        }
    }

    private val petLines = listOf(
        "我在这里。今天想先做什么？" to "SPEAK",
        "那就休息一下吧，我守着你。" to "HAPPY",
        "先挑一件最想做的，我陪你。" to "SPEAK",
        "完成了，辛苦了。" to "HAPPY",
        "没听清，再说一次？" to "THINK",
        "我在这里，慢慢来。" to "SPEAK",
        "今天也要照顾好自己。" to "HAPPY",
        "要不要先休息一会儿？" to "SPEAK",
        "我会一直陪着你的。" to "HAPPY",
        "别怕，有我在。" to "SPEAK",
        "辛苦了，真的很努力了。" to "HAPPY",
        "昙花一现，生死有序。" to "THINK",
        "布洛妮娅姐姐……啊，没什么。" to "THINK",
        "再试一次吧，我等你。" to "SPEAK",
        "无论多远，我都会回来。" to "HAPPY",
        "开始了，我陪你看着。" to "SPEAK",
        "有新的动静。" to "WAVE",
        "看到了。" to "SPEAK",
        "别慌，我在。" to "SPEAK"
    )
    private var petIndex = 0

    private val elysiaPetLines = listOf(
        "哎呀，被你发现啦～" to "HAPPY",
        "今天的你，也很可爱呢。" to "HAPPY",
        "要不要和我一起，去花海里走走？" to "SPEAK",
        "别急，慢慢来，我陪着你。" to "SPEAK",
        "嗯哼～这个姿势，好看吗？" to "HAPPY",
        "累了就靠一会儿吧，我不会走开。" to "SPEAK",
        "你笑起来的样子，我最喜欢了。" to "HAPPY",
        "又是充满希望的一天呢。" to "HAPPY",
        "偷偷告诉你，我一直在看着你哦。" to "SPEAK",
        "手给我，我带你去个地方。" to "WAVE",
        "今天的风，很适合散步。" to "SPEAK",
        "不许皱眉，笑一个嘛。" to "HAPPY",
        "我数到三，烦恼就飞走啦。" to "HAPPY",
        "嗯……在想什么呢？" to "THINK",
        "无论多少次，我都会来到你身边。" to "SPEAK",
        "要记得照顾好自己，不然我会担心的。" to "SPEAK"
    )

    private fun petTap() {
        if (!prefs.petMode) return
        val lines = if (SpineSkins.currentCharacter(prefs) == "elysia") elysiaPetLines else petLines
        val (line, mood) = lines[petIndex % lines.size]
        petIndex++
        binding.tvDialog.text = line
        binding.tvDialog.visibility = View.VISIBLE
        setMood(mood)
        if (Gdx.app != null) {
            Gdx.app.postRunnable { spine.playInteraction(petIndex) }
        }
        speak(line)
        Log.d("SeeleAgest", "pet tap: $line")
    }


    private fun toggleWake() {
        if (prefs.petMode) {
            SeeleToast.makeText(this, "陪伴模式下请先退出本地陪伴", Toast.LENGTH_SHORT).show()
            return
        }
        val enable = !prefs.wakeEnabled
        prefs.wakeEnabled = enable
        prefs.wakeAutoDisabled = false
        if (enable) {
            startWakeService()
            SeeleToast.makeText(this, "唤醒已开", Toast.LENGTH_SHORT).show()
        } else {
            stopWakeService()
            SeeleToast.makeText(this, "唤醒已关", Toast.LENGTH_SHORT).show()
        }
    }

    @Suppress("DEPRECATION")
    private fun applyFullScreenFill() {
        immersiveOn = false
        WindowCompat.setDecorFitsSystemWindows(window, true)
        window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        window.decorView.systemUiVisibility = 0
        window.navigationBarColor = Theme.accentDeep.toInt()
        window.navigationBarDividerColor = Theme.accentDeep.toInt()
        WindowCompat.getInsetsController(window, window.decorView).apply {
            show(WindowInsetsCompat.Type.statusBars())
            show(WindowInsetsCompat.Type.navigationBars())
        }
    }

    private var immersiveOn = true

    private fun enterFullImmersive() {
        immersiveOn = true
        WindowCompat.setDecorFitsSystemWindows(window, false)
        window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        window.attributes = window.attributes.apply {
            layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        }
        window.decorView.setPadding(0, 0, 0, 0)
        // 必须带 LAYOUT_FULLSCREEN / LAYOUT_HIDE_NAVIGATION，否则会覆盖掉 setDecorFitsSystemWindows(false)
        // 写入的布局标志，窗口又按系统栏内缩，表现为整屏向右下偏移一个状态栏高度。
        window.decorView.systemUiVisibility = (
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
            View.SYSTEM_UI_FLAG_FULLSCREEN or
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            )
        applyContentInsets()
        // Android 8.1 从系统栏可见态切回沉浸态时不一定立刻重排，补一次强制布局。
        window.decorView.post { runCatching { window.decorView.requestLayout(); window.decorView.requestApplyInsets() } }
    }

    private fun exitToNormal() {
        immersiveOn = false
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
        WindowCompat.getInsetsController(window, window.decorView).show(WindowInsetsCompat.Type.systemBars())
    }

    private fun applyImmersive() = enterFullImmersive()

    

    private fun applyContentInsets() {
        ViewCompat.setOnApplyWindowInsetsListener(binding.root) { _, insets ->
            val d = resources.displayMetrics.density
            val bars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            val cut = insets.getInsets(WindowInsetsCompat.Type.displayCutout())
            val immersive = immersiveOn
            binding.root.setPadding(0, 0, 0, 0)
            if (immersiveOn) {
                // 沉浸态下也要避让挖孔：左侧安全边距至少 26dp，不能贴物理边缘。
                binding.contentPanel?.setPaddingRelative(
                    maxOf(cut.left, (26 * d).toInt()), (10 * d).toInt(),
                    maxOf(cut.right, (12 * d).toInt()), (12 * d).toInt())
            } else {
                binding.contentPanel?.setPaddingRelative(
                    bars.left + cut.left + (26 * d).toInt(),
                    bars.top + cut.top + (10 * d).toInt(),
                    bars.right + cut.right + (12 * d).toInt(),
                    bars.bottom + cut.bottom + (16 * d).toInt())
            }
            insets
        }
        ViewCompat.requestApplyInsets(binding.root)
    }

    private fun toggleTopMenu() {
        if (menuOverlay != null) dismissMenu() else showTopMenu()
    }

    private fun showTopMenu() {
        if (isFinishing || isDestroyed) return
        val b = DrawerMenuBinding.inflate(layoutInflater)
        val density = resources.displayMetrics.density
        val metrics = resources.displayMetrics
        val drawerWidth = minOf((320 * density).toInt(), (metrics.widthPixels * 0.46f).toInt())

        b.tvMenuName.text = prefs.profileName
        applyAvatar(b.ivMenuAvatar)
        b.ivMenuAvatar.isClickable = true
        b.ivMenuAvatar.setOnClickListener {
            dismissMenuThen { uiHandler.postDelayed({ showProfile() }, 120L) }
        }
        b.drawerScroll.glowEnabled = false
        b.btnDrawerClose.setOnClickListener { dismissMenu() }
        b.tvSkin.text = SpineSkins.byIndex(prefs.skinIndex).name
        b.rowBg.visibility = View.GONE
        b.rowBg.setOnClickListener {
            toggleBackground()
            dismissMenuThen { }
        }
        b.tvScene.text = SceneMode.byId(prefs.sceneMode).label
        b.rowScene.setOnClickListener {
            dismissMenuThen { uiHandler.postDelayed({ showSceneDialog() }, 120L) }
        }
        b.tvFocus.text = focusLabel()
        b.rowFocus.setOnClickListener {
            dismissMenuThen { uiHandler.postDelayed({ showFocusDialog() }, 120L) }
        }
        b.tvLocalMemory.text = if (LocalMemory.prompt(this).isBlank()) "查看" else "已保存"
        b.rowLocalMemory.setOnClickListener {
            dismissMenuThen { uiHandler.postDelayed({ showLocalMemoryDialog() }, 120L) }
        }
        b.tvWake.isChecked = prefs.wakeEnabled
        b.tvPet.isChecked = prefs.petMode
        listOf(
            b.rowTools, b.rowListen, b.rowScene, b.rowFocus, b.rowReminder, b.rowLocalMemory,
            b.rowSkin, b.rowBg, b.rowStandby, b.rowStandbyVoice, b.rowNightVoice, b.rowDnd, b.rowPet, b.rowWake,
            b.rowConnect, b.rowTest, b.rowMemory, b.rowAbout, b.rowHelp, b.rowLegal,
            b.rowPrivacy, b.rowChangelog, b.rowLock
        ).forEach { it.background = HoloMemoryPanelDrawable(this) }
        b.tvPopupVersion.text = "${AppInfo.versionName} (${AppInfo.versionCode}) · 查看更新"

        b.tvHomepage.setOnClickListener {
            dismissMenuThen { showProfile() }
        }
        b.rowProfile.visibility = android.view.View.GONE
        b.rowReminder.setOnClickListener {
            dismissMenuThen { showReminderDialog() }
        }
        b.rowListen.setOnClickListener {
            dismissMenuThen { enterListening("menu") }
        }
        b.rowTools.setOnClickListener {
            dismissMenuThen {
                // 等菜单 overlay 完全移除再弹工具盒，避免同一次抬手穿透到第一行。
                uiHandler.postDelayed({ ToolboxUi.show(this) }, 120L)
            }
        }
        b.rowTest.visibility = View.GONE
        b.rowTest.setOnClickListener {
            dismissMenuThen { sendTest() }
        }
        b.rowConnect.setOnClickListener {
            dismissMenuThen { showSettings() }
        }
        b.rowSkin.setOnClickListener {
            dismissMenu()
            uiHandler.postDelayed({ if (!isFinishing && !isDestroyed) showSkinPicker() }, 220)
        }
        listOf(b.rowStandby, b.rowStandbyVoice, b.rowNightVoice).forEach { it.visibility = android.view.View.GONE }
        b.tvStandby.isChecked = prefs.standbyActions
        b.rowStandby.setOnClickListener {
            prefs.standbyActions = !prefs.standbyActions
            val on = prefs.standbyActions
            b.tvStandby.isChecked = on
            if (on && ::spine.isInitialized && Gdx.app != null) {
                Gdx.app.postRunnable { spine.playStandbyAction() }
            }
        }
        b.tvStandbyVoice.isChecked = prefs.standbyVoice
        b.rowStandbyVoice.setOnClickListener {
            prefs.standbyVoice = !prefs.standbyVoice
            val on = prefs.standbyVoice
            b.tvStandbyVoice.isChecked = on
            uiHandler.removeCallbacks(standbyVoiceAction)
            if (on) uiHandler.postDelayed(standbyVoiceAction, 8_000L)
            SeeleToast.makeText(
                this,
                if (on) "待机语音已开启" else "待机语音已关闭",
                Toast.LENGTH_SHORT
            ).show()
        }
        b.tvDnd.isChecked = prefs.dnd
        b.tvNightVoice.isChecked = prefs.nightVoice
        b.rowDnd.setOnClickListener {
            val on = !prefs.dnd
            prefs.dnd = on
            VoiceCenter.dnd = on
            b.tvDnd.isChecked = on
            if (on) SeeleToast.makeText(this, "终端已静音，只点亮不发声", Toast.LENGTH_SHORT).show()
        }

        b.rowNightVoice.setOnClickListener {
            prefs.nightVoice = !prefs.nightVoice
            b.tvNightVoice.isChecked = prefs.nightVoice
            SeeleToast.makeText(
                this,
                if (prefs.nightVoice) "深夜分级语音已开" else "深夜分级语音已关",
                Toast.LENGTH_SHORT
            ).show()
        }
        b.rowWake.setOnClickListener {
            toggleWake()
            b.tvWake.isChecked = prefs.wakeEnabled
        }
        b.rowPet.setOnClickListener {
            togglePetMode()
            b.tvPet.isChecked = prefs.petMode
        }
        b.rowMemory.setOnClickListener {
            dismissMenuThen {
                confirmDanger("清空对话记忆", "清空后希儿将忘记最近的对话上下文，但不会清除本地记忆与设置。", "清空记忆") {
                    memory.clear()
                    binding.tvDialog.visibility = View.GONE
                    SeeleToast.makeText(this, "对话记忆已清空", Toast.LENGTH_SHORT).show()
                }
            }
        }
        b.rowHelp.setOnClickListener {
            dismissMenuThen { showHelp() }
        }
        b.rowAbout.setOnClickListener {
            dismissMenuThen { uiHandler.postDelayed({ showAbout() }, 120L) }
        }
        b.rowLegal.setOnClickListener {
            dismissMenuThen { showDoc("法律与版权", "LEGAL.md") }
        }
        b.rowPrivacy.setOnClickListener {
            dismissMenuThen { showDoc("隐私说明", "PRIVACY.md") }
        }
        b.rowChangelog.setOnClickListener {
            dismissMenuThen { showDoc("更新日志", "CHANGELOG.md") }
        }
        (b.rowLock.getChildAt(1) as? TextView)?.setTextColor(0xFFFF5A6E.toInt())
        b.rowLock.setOnClickListener {
            dismissMenuThen { confirmLockTerminal() }
        }
        b.tvPopupVersion.setOnClickListener {
            dismissMenuThen { showDoc("更新日志", "CHANGELOG.md") }
        }

        fun paintRow(row: View) {
            if (row !is ViewGroup) return
            for (i in 0 until row.childCount) {
                val c = row.getChildAt(i)
                when (c) {
                    is TextView -> c.setTextColor(if (i == 0) Theme.ink else Theme.muted)
                    is ImageView -> c.setColorFilter(Theme.muted)
                }
            }
        }
        listOf(b.rowTools, b.rowListen, b.rowScene, b.rowFocus, b.rowReminder, b.rowLocalMemory, b.rowSkin, b.rowBg, b.rowStandby, b.rowStandbyVoice, b.rowNightVoice, b.rowPet, b.rowWake, b.rowConnect, b.rowTest, b.rowMemory, b.rowAbout, b.rowHelp, b.rowLegal, b.rowPrivacy, b.rowChangelog, b.rowLock).forEach { paintRow(it) }
        (b.rowLock.getChildAt(1) as? TextView)?.setTextColor(0xFFFF4D5E.toInt())
        b.tvMenuName.setTextColor(Theme.ink)
        b.tvHomepage.setTextColor(Theme.muted)
        b.tvPopupVersion.setTextColor(Theme.muted)
        bindMenuGroups(b)
        spreadMenuRows(b)

        // ??Activity 鍐呯??overlay锛屼笉鍐嶅紑 PopupWindow??
        // PopupWindow ????绔??獥鍙ｏ紝鎵撳紑鏃朵細璁╁崕涓虹殑 display cutout 閲嶆柊鍙?????
        val root = binding.root as ViewGroup
        menuOverlay?.let { if (it.parent != null) root.removeView(it) }
        menuOverlay = null

        val insets = ViewCompat.getRootWindowInsets(root)?.let {
            it.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
            )
        }
        val insetLeft = insets?.left ?: 0
        val insetTop = insets?.top ?: 0
        val insetBottom = insets?.bottom ?: 0

        val overlay = FrameLayout(this).apply { isClickable = true }
        val scrim = View(this).apply {
            setBackgroundColor(0xCC03060D.toInt())
            alpha = 0f
            setOnClickListener { dismissMenu() }
        }
        overlay.addView(
            scrim,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )

        val panel = b.root
        panel.isClickable = false
        // 高不透明度玻璃 + 右侧 1px 微光边（左边贴屏幕不画线）
        panel.background = HoloMemoryPanelDrawable(this).apply { rightEdgeGlow = true; leftRadius = 30f * resources.displayMetrics.density }
        // 不要 elevation：阴影会让面板左侧看起来“悬空”，要求贴死屏幕左缘。
        panel.elevation = 0f
        // 背景贴屏幕最左侧（X=0）；内容只留一点呼吸，图标靠近刘海。
        val gutter = insetLeft + (8 * density).toInt()
        panel.setPadding(
            gutter,
            (2 * density).toInt(),
            (10 * density).toInt(),
            (4 * density).toInt() + insetBottom
        )
        panel.translationX = -drawerWidth.toFloat()
        val params = FrameLayout.LayoutParams(
            drawerWidth,
            ViewGroup.LayoutParams.MATCH_PARENT
        ).apply {
            leftMargin = 0
        }
        overlay.addView(panel, params)
        root.addView(
            overlay,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        // root 带 fitsSystemWindows 内边距，抽屉要贴物理边缘就得反向抵消并放宽到整屏。
        root.clipToPadding = false
        root.clipChildren = false
        overlay.translationX = -root.paddingLeft.toFloat()
        overlay.translationY = -root.paddingTop.toFloat()
        (overlay.layoutParams as? FrameLayout.LayoutParams)?.let {
            it.width = root.width + root.paddingLeft + root.paddingRight
            it.height = root.height + root.paddingTop + root.paddingBottom
        }
        menuOverlay = overlay
        menuPanel = panel
        scrim.animate().alpha(1f).setDuration(200L).start()
        panel.animate().translationX(0f).setDuration(240L)
            .setInterpolator(DecelerateInterpolator(1.6f)).start()
    }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        if (kioskOn) return
        if (ToolboxUi.closeTopOverlay()) return
        if (settingsOverlay != null) {
            dismissSettings()
        } else if (skinOverlay != null) {
            dismissSkinPicker()
        } else if (menuOverlay != null) {
            dismissMenu()
        } else {
            super.onBackPressed()
        }
    }

    /**
     * 菜单项少时（多个分组折叠）底部会空出一大块；把剩余高度按可见行均摊到行间距，
     * 让列表自然撑满面板，版本号继续贴最底边。上限 10dp/行，避免行间距失控。
     */
    private fun spreadMenuRows(b: DrawerMenuBinding) {
        b.drawerScroll.post {
            if (menuOverlay == null) return@post
            val density = resources.displayMetrics.density
            val viewport = b.drawerScroll.height - b.drawerScroll.paddingTop - b.drawerScroll.paddingBottom
            val content = b.drawerContent.height
            if (viewport <= 0 || content >= viewport) return@post
            val rows = listOf(
                b.rowListen, b.rowTools, b.rowScene, b.rowFocus, b.rowReminder, b.rowLocalMemory,
                b.rowSkin, b.rowBg, b.rowStandby, b.rowStandbyVoice, b.rowNightVoice, b.rowDnd,
                b.rowPet, b.rowWake, b.rowConnect, b.rowTest, b.rowMemory, b.rowAbout,
                b.rowHelp, b.rowLegal, b.rowPrivacy, b.rowChangelog, b.rowLock
            ).filter { it.visibility == View.VISIBLE && it.height > 0 }
            if (rows.isEmpty()) return@post
            val extra = ((viewport - content) / rows.size).coerceAtMost((10 * density).toInt())
            if (extra <= 0) return@post
            rows.forEach { row ->
                val lp = row.layoutParams as? LinearLayout.LayoutParams ?: return@forEach
                lp.topMargin += extra
                row.layoutParams = lp
            }
        }
    }

    private fun bindMenuGroups(b: DrawerMenuBinding) {        val sp = getSharedPreferences("seele_menu", MODE_PRIVATE)
        val pad = (4 * resources.displayMetrics.density).toInt()
        val groups = listOf(
            Triple("menu_common", b.headerCommon, b.groupCommon),
            Triple("menu_appearance", b.headerAppearance, b.groupAppearance),
            Triple("menu_control", b.headerControl, b.groupControl),
            Triple("menu_connect", b.headerConnect, b.groupConnect),
            Triple("menu_safety", b.headerSafety, b.groupSafety)
        )
        groups.forEach { (key, header, group) ->
            var expanded = sp.getBoolean(key, true)
            fun render() {
                group.visibility = if (expanded) View.VISIBLE else View.GONE
                header.compoundDrawablePadding = pad
                header.setCompoundDrawablesRelativeWithIntrinsicBounds(
                    R.drawable.bg_section_tick,
                    0,
                    if (expanded) R.drawable.ic_section_expanded else R.drawable.ic_section_collapsed,
                    0
                )
            }
            render()
            header.setOnClickListener {
                expanded = !expanded
                sp.edit().putBoolean(key, expanded).apply()
                render()
            }
        }
    }

    /**
     * 二级页退出后强制复位主界面几何：Android 8.1 上窗口 inset/焦点切换偶尔会残留 translation 或 padding，
     * 表现为整屏向右下偏移约一个状态栏/导航栏的宽度；这里统一清零并重新下发 insets。
     */
    fun resetRootGeometry() {
        val r = binding.root
        if (r.translationX != 0f) r.translationX = 0f
        if (r.translationY != 0f) r.translationY = 0f
        binding.contentPanel?.let { p ->
            if (p.translationX != 0f) p.translationX = 0f
            if (p.translationY != 0f) p.translationY = 0f
        }
        applyImmersive()
        androidx.core.view.ViewCompat.requestApplyInsets(r)

    }
    private fun dismissMenu() {
        val overlay = menuOverlay ?: return
        menuOverlay = null
        val panel = menuPanel
        menuPanel = null
        val root = binding.root as ViewGroup
        if (panel == null || overlay.parent == null) {
            if (overlay.parent != null) root.removeView(overlay)
            return
        }
        panel.animate()
            .translationX(-(panel.width + (24 * resources.displayMetrics.density)).toFloat())
            .setDuration(170L)
            .setInterpolator(DecelerateInterpolator())
            .start()
        overlay.getChildAt(0)?.animate()?.alpha(0f)?.setDuration(170L)?.start()
        uiHandler.postDelayed({ if (overlay.parent != null) root.removeView(overlay) }, 190L)
        uiHandler.postDelayed({ resetRootGeometry() }, 210L)
    }

    private inline fun dismissMenuThen(action: () -> Unit) {
        dismissMenu()
        action()
    }

    /** 3 级详情页点「‹」后回到 2 级抽屉，而不是直接回主界面。 */
    private fun reopenDrawer() {
        uiHandler.postDelayed({
            if (!isFinishing && !isDestroyed && menuOverlay == null) showTopMenu()
        }, 160L)
    }

    private var profileAvatar: android.widget.ImageView? = null
    private var profileName: android.widget.TextView? = null
    private var profileSignature: android.widget.TextView? = null

    private fun showProfile() {
        val dialog = PageShell()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(this@MainActivity)
            setPadding(dp(26), dp(16), dp(26), dp(22))
        }

        val head = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val back = TextView(this).apply {
            text = "<"
            textSize = 18f
            setTextColor(Theme.ink)
            gravity = Gravity.CENTER
            background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(if (Theme.dark) 0x24FFFFFF else 0x18000000)
                setStroke(dp(1), if (Theme.dark) 0x33FFFFFF else 0x22000000)
            }
            setOnClickListener { dialog.dismiss(); reopenDrawer() }
        }
        head.addView(back, LinearLayout.LayoutParams(dp(38), dp(38)))
        root.addView(head)

        val body = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, dp(10), 0, 0)
        }

        val left = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
        }
        val avatarPx = dp(104)
        val avatar = android.widget.ImageView(this).apply {
            setImageResource(R.drawable.avatar_profile)
            contentDescription = "头像"
            scaleType = android.widget.ImageView.ScaleType.CENTER_CROP
            setBackgroundResource(if (Theme.elysia) R.drawable.bg_avatar_halo_pink else R.drawable.bg_avatar_halo)
            setPadding(dp(5), dp(5), dp(5), dp(5))
            clipToOutline = true
            outlineProvider = object : ViewOutlineProvider() {
                override fun getOutline(view: View, outline: Outline) {
                    outline.setOval(0, 0, view.width, view.height)
                }
            }
            setOnClickListener { showAvatarPicker() }
        }
        applyAvatar(avatar)
        profileAvatar = avatar
        left.addView(avatar, LinearLayout.LayoutParams(avatarPx, avatarPx))
        body.addView(left, LinearLayout.LayoutParams(0, -1, 0.30f))

        val textCol = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_VERTICAL or Gravity.START
            setPadding(dp(24), 0, dp(2), 0)
        }

        fun line(textV: String, size: Float, color: Int, bold: Boolean, top: Int): TextView = TextView(this).apply {
            text = textV
            textSize = size
            gravity = Gravity.START
            includeFontPadding = false
            setTextColor(color)
            if (bold) typeface = Typeface.DEFAULT_BOLD
            setPadding(0, dp(top), 0, 0)
            layoutParams = LinearLayout.LayoutParams(-1, -2)
        }

        val nameRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val title = TextView(this).apply {
            text = prefs.profileName
            textSize = 24f
            gravity = Gravity.START
            includeFontPadding = false
            setTextColor(Theme.ink)
            typeface = Typeface.DEFAULT_BOLD
        }
        profileName = title
        nameRow.addView(title, LinearLayout.LayoutParams(-2, -2))
        nameRow.addView(TextView(this).apply {
            text = "✎"
            textSize = 15f
            includeFontPadding = false
            setPadding(dp(10), 0, 0, dp(2))
            setTextColor(if (Theme.dark) 0xFF9FB3CC.toInt() else 0xFF5A6B80.toInt())
            setOnClickListener { editProfileName() }
        }, LinearLayout.LayoutParams(-2, -2))
        textCol.addView(nameRow)

        textCol.addView(line("米游姬 · 当前主控：" + prefs.profileName, 14f,
            if (Theme.dark) 0xFF9FB3CC.toInt() else 0xFF5A6B80.toInt(), false, 12))

        val signView = TextView(this).apply {
            text = "“" + prefs.profileSign + "”"
            textSize = 16f
            gravity = Gravity.START
            includeFontPadding = false
            typeface = Typeface.create(Typeface.DEFAULT, Typeface.ITALIC)
            setTextColor(if (Theme.dark) 0xFF7FD4FF.toInt() else 0xFF0E6E8C.toInt())
            setPadding(0, dp(12), 0, 0)
            layoutParams = LinearLayout.LayoutParams(-1, -2)
            setOnClickListener { editProfileSign() }
        }
        textCol.addView(signView)

        textCol.addView(TextView(this).apply {
            text = AppInfo.versionLabel
            textSize = 10f
            gravity = Gravity.END
            includeFontPadding = false
            setTextColor(if (Theme.dark) 0xFF5C6675.toInt() else 0xFF9AA3AF.toInt())
            setPadding(0, dp(18), 0, 0)
            layoutParams = LinearLayout.LayoutParams(-1, -2)
        })
        body.addView(textCol, LinearLayout.LayoutParams(0, -1, 0.70f))
        root.addView(body, LinearLayout.LayoutParams(-1, -2))

        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
            dialog.window?.setDimAmount(0.72f)
            dialog.window?.setLayout(
                minOf(dp(700), (resources.displayMetrics.widthPixels * 0.70f).toInt()),
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        }
        dialog.show()
        fitTheme(dialog.window)
    }

    private fun editProfileName() {
        val input = android.widget.EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(prefs.profileName)
            filters = arrayOf(android.text.InputFilter.LengthFilter(12))
            setSingleLine(true)
        }
        PageShell().apply {
            val box = LinearLayout(this@MainActivity).apply {
                orientation = LinearLayout.VERTICAL
                background = HoloMemoryPanelDrawable(this@MainActivity)
                setPadding(dp(24), dp(20), dp(24), dp(20))
            }
            box.addView(TextView(this@MainActivity).apply {
                text = "设备名 / 主控名"
                textSize = 14f
                setTextColor(Theme.muted)
            })
            box.addView(input, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(12) })
            box.addView(TextView(this@MainActivity).apply {
                text = "保存"
                textSize = 15f
                gravity = Gravity.CENTER
                setTextColor(if (Theme.dark) 0xFF06202A.toInt() else 0xFFFFFFFF.toInt())
                background = android.graphics.drawable.GradientDrawable().apply {
                    cornerRadius = dp(14).toFloat()
                    setColor(Theme.accent)
                }
                setPadding(0, dp(10), 0, dp(10))
                setOnClickListener {
                    val v = input.text.toString().trim()
                    if (v.isNotEmpty()) {
                        prefs.profileName = v.take(12)
                        reopenDrawer()
                    }
                    dismiss()
                    showProfile()
                }
            }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(16) })
            setContentView(box)
            setOnShowListener {
                window?.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
                window?.setDimAmount(0.65f)
                window?.setLayout(minOf(dp(560), (resources.displayMetrics.widthPixels * 0.62f).toInt()), ViewGroup.LayoutParams.WRAP_CONTENT)
            }
            show()
            fitTheme(window)
        }
    }

    private fun editProfileSign() {
        val input = android.widget.EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(prefs.profileSign)
            filters = arrayOf(android.text.InputFilter.LengthFilter(24))
            setSingleLine(true)
        }
        PageShell().apply {
            val box = LinearLayout(this@MainActivity).apply {
                orientation = LinearLayout.VERTICAL
                background = HoloMemoryPanelDrawable(this@MainActivity)
                setPadding(dp(24), dp(20), dp(24), dp(20))
            }
            box.addView(TextView(this@MainActivity).apply {
                text = "签名（最多 24 字）"
                textSize = 14f
                setTextColor(Theme.muted)
            })
            box.addView(input, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(12) })
            box.addView(TextView(this@MainActivity).apply {
                text = "保存"
                textSize = 15f
                gravity = Gravity.CENTER
                setTextColor(if (Theme.dark) 0xFF06202A.toInt() else 0xFFFFFFFF.toInt())
                background = android.graphics.drawable.GradientDrawable().apply {
                    cornerRadius = dp(14).toFloat()
                    setColor(Theme.accent)
                }
                setPadding(0, dp(10), 0, dp(10))
                setOnClickListener {
                    val v = input.text.toString().trim()
                    prefs.profileSign = if (v.isEmpty()) "仅本机使用 · 能提供建议但不代打" else v.take(24)
                    dismiss()
                    showProfile()
                }
            }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(16) })
            setContentView(box)
            setOnShowListener {
                window?.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
                window?.setDimAmount(0.65f)
                window?.setLayout(minOf(dp(560), (resources.displayMetrics.widthPixels * 0.62f).toInt()), ViewGroup.LayoutParams.WRAP_CONTENT)
            }
            show()
            fitTheme(window)
        }
    }

    private fun applyAvatar(view: android.widget.ImageView) {
        val key = prefs.avatarPath
        val bmp = try {
            if (key.startsWith("asset:")) {
                assets.open(key.removePrefix("asset:")).use { input ->
                    android.graphics.BitmapFactory.decodeStream(input)
                }
            } else if (key.isNotBlank()) {
                android.graphics.BitmapFactory.decodeFile(key)
            } else null
        } catch (_: Throwable) {
            null
        }
        val source = bmp ?: android.graphics.BitmapFactory.decodeResource(resources, R.drawable.avatar_profile)
        view.setImageBitmap(circleBitmap(source))
    }

    private fun circleBitmap(source: android.graphics.Bitmap): android.graphics.Bitmap {
        val edge = minOf(source.width, source.height)
        val square = android.graphics.Bitmap.createBitmap(
            source,
            (source.width - edge) / 2,
            (source.height - edge) / 2,
            edge,
            edge
        )
        val out = android.graphics.Bitmap.createBitmap(edge, edge, android.graphics.Bitmap.Config.ARGB_8888)
        val canvas = android.graphics.Canvas(out)
        val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            shader = android.graphics.BitmapShader(
                square,
                android.graphics.Shader.TileMode.CLAMP,
                android.graphics.Shader.TileMode.CLAMP
            )
        }
        canvas.drawCircle(edge / 2f, edge / 2f, edge / 2f, paint)
        return out
    }

    private fun showAvatarPicker() {
        val presets = listOf(
            "avatars/avatar_01.png", "avatars/avatar_02.jpg", "avatars/avatar_03.jpg",
            "avatars/avatar_04.jpg", "avatars/avatar_05.png", "avatars/avatar_06.png",
            "avatars/avatar_07.jpg", "avatars/avatar_08.png", "avatars/avatar_09.jpg",
            "avatars/avatar_10.png", "avatars/avatar_11.webp", "avatars/avatar_12.webp",
            "avatars/avatar_13.png", "avatars/avatar_14.jpg", "avatars/avatar_15.png"
        )
        val roots = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(10, 10, 10, 10)
        }
        var row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_HORIZONTAL
        }
        var count = 0
        for (asset in presets) {
            val iv = android.widget.ImageView(this).apply {
                scaleType = android.widget.ImageView.ScaleType.CENTER_CROP
                adjustViewBounds = false
                setPadding(4, 4, 4, 4)
                setBackgroundResource(R.drawable.bg_skin_card)
                setOnClickListener {
                    prefs.avatarPath = "asset:$asset"
                    profileAvatar?.let { applyAvatar(it) }
                    dismissAvatarDialog?.dismiss()
                }
            }
            val bmp = try {
                assets.open(asset).use { android.graphics.BitmapFactory.decodeStream(it) }
            } catch (_: Throwable) { null }
            if (bmp != null) iv.setImageBitmap(bmp)
            val size = (78 * resources.displayMetrics.density).toInt()
            row.addView(iv, LinearLayout.LayoutParams(size, size))
            count++
            if (count % 5 == 0) {
                roots.addView(row)
                row = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = Gravity.CENTER_HORIZONTAL
                }
            }
        }
        if (row.childCount > 0) roots.addView(row)
        val scroll = GlowScrollView(this)
        scroll.addView(roots, FrameLayout.LayoutParams(-1, -2))
        val dialog = PageShell()
        val rootLayout = LinearLayout(this)
        rootLayout.orientation = LinearLayout.VERTICAL
        rootLayout.setPadding(dp(16), dp(12), dp(16), dp(12))
        rootLayout.addView(helpHeader("选择头像") { dialog.dismiss(); reopenDrawer() })
        rootLayout.addView(
            scroll,
            LinearLayout.LayoutParams(-1, 0, 1f).apply { topMargin = dp(8) }
        )
        val gallery = TextView(this)
        gallery.text = "从相册选择 ›"
        gallery.setTextColor(ContextCompat.getColor(this, R.color.ice))
        gallery.textSize = 13f
        gallery.gravity = Gravity.END
        gallery.isClickable = true
        gallery.setOnClickListener {
            dialog.dismiss()
            pickAvatar()
        }
        rootLayout.addView(
            gallery,
            LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) }
        )
        dialog.setContentView(rootLayout)
        dismissAvatarDialog = dialog
        dialog.setOnShowListener {
            // 与工具箱/本地记忆等二级页统一：透明窗口 + 同一块全息毛玻璃底板。
            dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
            dialog.window?.setDimAmount(0.5f)
            val w = minOf(
                (470 * resources.displayMetrics.density).toInt(),
                resources.displayMetrics.widthPixels - dp(40)
            )
            dialog.window?.setLayout(
                w,
                (resources.displayMetrics.heightPixels * 0.72f).toInt()
            )
        }
        dialog.show()
        fitTheme(dialog.window)
    }

    private var dismissAvatarDialog: PageShell? = null

    private fun pickAvatar() {
        val intent = Intent(Intent.ACTION_GET_CONTENT).apply {
            type = "image/*"
            addCategory(Intent.CATEGORY_OPENABLE)
        }
        startActivityForResult(Intent.createChooser(intent, "选择图片"), 2002)
    }
    private fun startQrPairing() {
        if (!ensureCameraForScan()) return
        runCatching {
            com.google.zxing.integration.android.IntentIntegrator(this)
                .setDesiredBarcodeFormats(com.google.zxing.integration.android.IntentIntegrator.QR_CODE)
                .setPrompt("扫描电脑端「米游姬中枢」配对页二维码")
                .setBeepEnabled(true)
                .setOrientationLocked(true)
                .initiateScan()
        }.onFailure {
            SeeleToast.makeText(this, "无法启动扫码：${it.javaClass.simpleName}", Toast.LENGTH_SHORT).show()
        }
    }
    private fun ensureCameraForScan(): Boolean {
        if (android.os.Build.VERSION.SDK_INT < 23) return true
        if (checkSelfPermission(android.Manifest.permission.CAMERA) == android.content.pm.PackageManager.PERMISSION_GRANTED) {
            return true
        }
        requestPermissions(arrayOf(android.Manifest.permission.CAMERA), 0x5151)
        return false
    }

    private fun applyPairingText(raw: String) {
        val text = raw.trim()
        if (!text.startsWith("MIYOUJI_HUB:", ignoreCase = true) &&
            !text.startsWith("http://", ignoreCase = true) &&
            !text.startsWith("https://", ignoreCase = true)) {
            SeeleToast.makeText(this, "不是中枢配对码：" + text.take(24), Toast.LENGTH_LONG).show()
            return
        }
        if (text.startsWith("http", ignoreCase = true)) {
            prefs.hubEndpoint = text.trim().removePrefix("http://").removePrefix("https://").trimEnd('/')
            rememberHub("扫码中枢", prefs.hubEndpoint, prefs.hubToken)
            restartAssistant()
            SeeleToast.makeText(this, "已按网址写入中枢：" + prefs.hubEndpoint, Toast.LENGTH_SHORT).show()
            return
        }
        val parts = text.substringAfter("MIYOUJI_HUB:").split(":")
        if (parts.size < 3) {
            SeeleToast.makeText(this, "配对码格式不完整", Toast.LENGTH_SHORT).show()
            return
        }
        val host = parts[0].trim()
        val port = parts[1].trim().toIntOrNull()
        val token = parts.drop(2).joinToString(":").trim()
        if (host.isBlank() || port == null || port !in 1..65535 || token.isBlank()) {
            SeeleToast.makeText(this, "配对码内容无效", Toast.LENGTH_SHORT).show()
            return
        }
        prefs.hubEndpoint = "$host:$port"
        prefs.hubToken = token
        HubRuntime.forceRediscover = false
        HubRuntime.hubLog("paired via QR $host:$port")
        restartAssistant()
        updateStatus()
        SeeleToast.makeText(this, "已配对中枢 $host:$port", Toast.LENGTH_SHORT).show()
    }

    private fun showHubDiagnostics() {
        val dlg = PageShell()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(16), dp(20), dp(12))
            background = HoloMemoryPanelDrawable(this@MainActivity)
        }
        fun fmtAge(at: Long): String {
            if (at <= 0L) return "—"
            val sec = ((System.currentTimeMillis() - at) / 1000L).coerceAtLeast(0L)
            return if (sec < 60) "${sec}s 前" else "${sec / 60}m 前"
        }
        val ep = prefs.hubEndpoint.ifBlank { "（未发现）" }
        val latency = if (HubRuntime.latencyMs >= 0) "${HubRuntime.latencyMs} ms" else "—"
        val lines = buildList {
            add("中枢：${HubRuntime.hubName.ifBlank { "未知" }} · 协议 v${HubRuntime.proto.coerceAtLeast(1)}")
            add("地址：$ep")
            add("状态：${if (BridgeLink.online && HubRuntime.connected) "已连接" else "离线"}")
            add("WS 延迟：$latency")
            add("心跳：${fmtAge(HubRuntime.lastMsgAt)}")
            add("重连次数：${HubRuntime.reconnectCount}")
            add("最近日志（20 条）：")
            val logs = HubRuntime.hubLogs()
            if (logs.isEmpty()) add("（暂无，连接成功后开始记录）") else logs.forEach { add(it) }
        }
        val title = TextView(this).apply {
            text = "连接诊断"
            textSize = 18f
            setTextColor(Theme.ink)
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        }
        root.addView(title)
        val body = TextView(this).apply {
            text = lines.joinToString("\n")
            textSize = 10.5f
            setTextColor(Theme.muted)
            setPadding(0, dp(8), 0, dp(10))
            setTextIsSelectable(true)
        }
        val scroll = android.widget.ScrollView(this).apply { addView(body) }
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = android.view.Gravity.CENTER }
        row.addView(TextView(this).apply {
            text = "复制"
            textSize = 13f
            gravity = android.view.Gravity.CENTER
            setTextColor(Theme.solidInk)
            background = solidBgLocal()
            setPadding(dp(18), dp(9), dp(18), dp(9))
            isClickable = true
            setOnClickListener {
                val cm = getSystemService(android.content.Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager
                cm.setPrimaryClip(android.content.ClipData.newPlainText("seele-hub-diag", lines.joinToString("\n")))
                SeeleToast.makeText(this@MainActivity, "诊断信息已复制", Toast.LENGTH_SHORT).show()
            }
        }, LinearLayout.LayoutParams(0, -2, 1f).apply { marginEnd = dp(8) })
        row.addView(TextView(this).apply {
            text = "重新发现"
            textSize = 13f
            gravity = android.view.Gravity.CENTER
            setTextColor(Theme.accent)
            background = ghostBgLocal()
            setPadding(dp(18), dp(9), dp(18), dp(9))
            isClickable = true
            setOnClickListener {
                prefs.hubEndpoint = ""
                HubRuntime.forceRediscover = true
                restartAssistant()
                dlg.dismiss()
                SeeleToast.makeText(this@MainActivity, "已开始重新发现中枢", Toast.LENGTH_SHORT).show()
            }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(row, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })
        root.addView(TextView(this).apply {
            text = "发送测试事件"
            textSize = 13f
            gravity = android.view.Gravity.CENTER
            setTextColor(Theme.accentSoft)
            background = ghostBgLocal()
            setPadding(dp(18), dp(9), dp(18), dp(9))
            isClickable = true
            setOnClickListener {
                sendTest()
                SeeleToast.makeText(this@MainActivity, "已生成测试事件，返回事件列表查看", Toast.LENGTH_SHORT).show()
            }
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
        dlg.setContentView(root)
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.setLayout((resources.displayMetrics.widthPixels * 0.72f).toInt(), (resources.displayMetrics.heightPixels * 0.72f).toInt())
        dlg.window?.setDimAmount(0.5f)
        dlg.show()
    }

    private fun solidBgLocal(): android.graphics.drawable.GradientDrawable =
        android.graphics.drawable.GradientDrawable().apply {
            cornerRadius = dp(10).toFloat()
            setColor(Theme.accent)
        }

    private fun ghostBgLocal(): android.graphics.drawable.GradientDrawable =
        android.graphics.drawable.GradientDrawable().apply {
            cornerRadius = dp(10).toFloat()
            setStroke(dp(1), Theme.cardStroke)
            setColor(android.graphics.Color.TRANSPARENT)
        }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == 49374) {
            val content = com.google.zxing.integration.android.IntentIntegrator.parseActivityResult(requestCode, resultCode, data)
                ?.contents?.trim().orEmpty()
            if (content.isNotEmpty()) applyPairingText(content)
            return
        }
        if (requestCode == 2012 && resultCode == RESULT_OK) {
            data?.data?.let { importNow(it) }
            return
        }
        if (requestCode == 2010) {
            if (resultCode == RESULT_OK) data?.data?.let { ToolboxUi.onImagePicked(it) }
            return
        }
        if (requestCode == 2011) {
            ToolboxUi.onCameraResult(resultCode)
            return
        }
        if (requestCode == 2002 && resultCode == RESULT_OK) {
            val uri = data?.data ?: return
            try {
                val file = File(filesDir, "custom_avatar")
                contentResolver.openInputStream(uri)?.use { input ->
                    file.outputStream().use { output -> input.copyTo(output) }
                }
                prefs.avatarPath = file.absolutePath
                val bmp = android.graphics.BitmapFactory.decodeFile(file.absolutePath)
                if (bmp != null) profileAvatar?.setImageBitmap(bmp)
            } catch (_: Throwable) {
            }
        }
    }

    private fun startWakeService() {
        if (prefs.petMode) return
        if (WakeWordService.isRunning) return
        ContextCompat.startForegroundService(this, Intent(this, WakeWordService::class.java))
    }

    private fun stopWakeService() {
        stopService(Intent(this, WakeWordService::class.java))
    }

    private fun restartWakeIfNeeded() {
        if (prefs.wakeEnabled && !recording) startWakeService()
    }

    override fun render() {
        Gdx.gl.glClearColor(0.02f, 0.025f, 0.05f, 1f)
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT)
        val delta = Gdx.graphics.deltaTime.coerceAtMost(1f / 20f)
        spine.advance(delta)
        updateBackground(delta)

        val bg = uiBg
        if (bg != null) {
            val gc = gradientCamera ?: OrthographicCamera().also { gradientCamera = it }
            gc.setToOrtho(false, Gdx.graphics.width.toFloat(), Gdx.graphics.height.toFloat())
            gc.update()
            batch.projectionMatrix = gc.combined
            batch.begin()
            val bw = Gdx.graphics.width.toFloat(); val bh = Gdx.graphics.height.toFloat()
            // 原视频左边缘带录制 HUD，向左放大 8% 把边缘移出屏幕。
            batch.draw(bg, -bw * 0.08f, 0f, bw * 1.16f, bh)
            batch.end()
        }

        viewport.apply()
        // ShapeRenderer.end() 浼氬???blend锛汼pine ????鏄庡????熶細鍙樻垚鐭╁舰鑹插????
        // ??PolygonSpriteBatch 涔??墠鎭??娣峰悎鐘??????
        Gdx.gl.glEnable(GL20.GL_BLEND)
        // SeeleSpine04.atlas ??pma:true锛屽??椤荤敤棰??? alpha 鐨勬贩鍚堝嚱????
        Gdx.gl.glBlendFunc(GL20.GL_ONE, GL20.GL_ONE_MINUS_SRC_ALPHA)

        viewport.apply()
        batch.projectionMatrix = camera.combined
        batch.begin()
        spine.renderer.draw(batch, spine.skeleton)
        batch.end()
    }

    override fun resize(width: Int, height: Int) {
        viewport.update(width, height, true)
        if (::spine.isInitialized) {
            fitSpine(spine)
        }
    }

    override fun pause() = Unit
    override fun resume() = Unit

    override fun dispose() {
        gradient?.dispose()
        if (::batch.isInitialized) batch.dispose()
        if (::spine.isInitialized) spine.dispose()
    }

    /** 浜??欢鐘???鏈哄叆鍙ｏ細鎵€??Spine 璋冪敤閮藉垏??GL 绾跨???*/
    fun setMood(mood: String) {
        if (!::spine.isInitialized || Gdx.app == null) return
        currentMood = mood
        // 鏇撮????樺厛绾х殑鍔ㄤ?????闊冲厛鎵撴柇???闊??紝閬????涓ゅ彞璇濆彔鍦ㄤ竴璧???
        if (::voice.isInitialized && mood != "SPEAK" && mood != "IDLE") {
            voice.stop()
        }
        Gdx.app.postRunnable {
            currentMood = mood
            when (mood) {
                "SPEAK" -> {
                    spine.playIdle()
                    spine.setSpeaking(true)
                }
                "HAPPY" -> {
                    spine.setSpeaking(false)
                    spine.cheer()
                }
                "THINK" -> {
                    spine.setSpeaking(false)
                    spine.think()
                }
                "ANNOYED" -> {
                    spine.setSpeaking(false)
                    spine.crossArms()
                }
                "WAVE", "NOTIFY" -> {
                    spine.setSpeaking(false)
                    spine.wave()
                }
                else -> {
                    spine.setSpeaking(false)
                    spine.playIdle()
                }
            }
        }
    }

    // ---------------- UI / service ----------------

    override fun dispatchTouchEvent(ev: MotionEvent): Boolean {
        if (ev.actionMasked == MotionEvent.ACTION_DOWN) {
            // 菜单按钮命中区放大到 12dp 余量，避免点偏时被下面的唤醒层吃掉
            val pad = 12 * resources.displayMetrics.density
            val loc = IntArray(2)
            binding.btnMenu.getLocationInWindow(loc)
            val rect = android.graphics.Rect(
                (loc[0] - pad).toInt(),
                (loc[1] - pad).toInt(),
                (loc[0] + binding.btnMenu.width + pad).toInt(),
                (loc[1] + binding.btnMenu.height + pad).toInt()
            )
            if (rect.contains(ev.x.toInt(), ev.y.toInt())) {
                Log.d("SeeleAgest", "menu hit ${ev.x.toInt()},${ev.y.toInt()} state=$uiState")
                toggleTopMenu()
                return true
            }
        }
        return super.dispatchTouchEvent(ev)
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) runCatching { applyImmersive() }
    }

    override fun onResume() {
        applyImmersive()
        super.onResume()
        resetRootGeometry()
        // 清理可能残留的全屏透明覆盖层，避免吞掉菜单/返回点击
        runCatching {
            val r = binding.root as ViewGroup
            menuOverlay?.let { if (it.parent != null) r.removeView(it) }
            menuOverlay = null
            skinOverlay?.let { if (it.parent != null) r.removeView(it) }
            skinOverlay = null
        }
        WeatherRefresh.attach(this)
        intent?.let { if (it.getBooleanExtra("chargeTest", false)) uiHandler.postDelayed({ ChargeNotifier.handlePower(this, true) }, 1500L) }
        intent?.let { if (it.getBooleanExtra("chargePreview", false)) uiHandler.postDelayed({ ChargeNotifier.preview(this) }, 1500L) }
        if (consumeLockTest()) uiHandler.postDelayed({ if (!kioskOn) enterKiosk() }, 800L)
        AppState.foreground = true
        startAssistant()
        updateStatus()
        // libGDX engine 尚未 create 时 uiState 还不是 STANDBY，延迟到首帧后再判断。
        uiHandler.postDelayed({
            if (uiState == "STANDBY" && !recording) {
                CompanionEngine.onForeground(this, voicePackCharacter()) { setMood(it) }
                maybeDeepNightSay()
            }
        }, 2_500L)
        if (prefs.pendingKioskAdmin && isKioskAdmin()) {
            prefs.pendingKioskAdmin = false
            if (!kioskOn) uiHandler.postDelayed({ if (!kioskOn) enterKiosk() }, 400L)
        }
        armProactive()
        runCatching { WeatherRefresh.onResume(this@MainActivity) }
        statusHandler.removeCallbacks(statusTick)
        statusHandler.postDelayed(statusTick, 15_000L)
        settingsRefresh?.invoke()
    }

    override fun onPause() {
        exitToNormal()
        AppState.foreground = false
        if (kioskOn && !isFinishing && !isDestroyed) {
            uiHandler.postDelayed({
                if (kioskOn && !isFinishing && !isDestroyed) {
                    val i = Intent(this@MainActivity, MainActivity::class.java)
                    i.addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
                    runCatching { startActivity(i) }
                }
            }, 320L)
        }
        statusHandler.removeCallbacks(statusTick)
        super.onPause()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (intent.getBooleanExtra("kiosk_lock", false) && !prefs.kioskLocked) {
            intent.removeExtra("kiosk_lock")
            prefs.kioskLocked = true
            DiagLog.log("hub", "kiosk_lock intent: 进入锁定")
            binding.root.post { restoreKioskOverlay() }
        }
        intent.getStringExtra("importPath")?.let { runCliImport(it) }
        handleWakeIntent(intent)
        debugVoiceGate(intent)
        if (intent?.getBooleanExtra("localSpeakTest", false) == true) {
            binding.root.postDelayed({ speakLocal("电脑那边的连接断开了，我会陪着你的。") }, 1600)
        }
        intent?.getStringExtra("speakText")?.takeIf { it.isNotBlank() }?.let { line ->
            binding.root.postDelayed({ speakLocal(line) }, 1600)
        }
        intent.getStringExtra("asrWav")?.let { wp ->
            Thread {
                val bytes = runCatching { java.io.File(wp).readBytes() }.getOrNull()
                val t = if (bytes == null) null else SherpaAsrEngine.transcribe(this, bytes)
                DiagLog.log("asr", "test file=" + wp + " bytes=" + (bytes?.size ?: 0) + " text=" + (t ?: "<null>"))
                runOnUiThread { SeeleToast.makeText(this, "ASR: " + (t ?: "null"), android.widget.Toast.LENGTH_LONG).show() }
            }.start()
        }

    }

    private fun handleWakeIntent(intent: Intent?) {
        if (intent == null) return
        if (intent?.getBooleanExtra("quietDialog", false) == true) {
            uiHandler.postDelayed({ if (!isFinishing) showQuietDialog() }, 500L)
        }
        val focusEvent = intent?.getStringExtra("focusEvent").orEmpty()
        if (focusEvent.isNotBlank()) {
            binding.root.postDelayed({
                SeeleToast.makeText(this, "事件卡片：" + focusEvent, android.widget.Toast.LENGTH_SHORT).show()
                binding.recycler?.scrollToPosition(0)
            }, 1000L)
        }
        if (intent.getBooleanExtra("listen", false)) {
            binding.root.postDelayed({
                enterListening("notification")
                SeeleToast.makeText(this, "正在聆听…", Toast.LENGTH_SHORT).show()
            }, 400)
            return
        }
        if (intent.getBooleanExtra("status", false)) {
            binding.root.postDelayed({
                val text = DeviceStatus.speakable(this)
                binding.tvDialog.text = text
                binding.tvDialog.visibility = View.VISIBLE
                setMood("SPEAK")
                // 文本状态不朗读：问答/状态只显示文字
            }, 400)
            return
        }
        if (!intent.getBooleanExtra("wake", false)) return
        binding.root.postDelayed({
            if (currentMood == "SPEAK") {
                interruptSpeechAndListen()
                return@postDelayed
            }
            enterListening("audio")
            SeeleToast.makeText(this, "正在聆听…", Toast.LENGTH_SHORT).show()
        }, 400)
    }


    override fun onConfigurationChanged(newConfig: android.content.res.Configuration) {
        super.onConfigurationChanged(newConfig)
        if (newConfig.orientation == android.content.res.Configuration.ORIENTATION_LANDSCAPE) applyImmersive() else exitToNormal()
    }

    override fun onDestroy() {
        runCatching { unregisterReceiver(weatherRx) }
        chargeHandler.removeCallbacksAndMessages(null)
        ChargeNotifier.unregister(this)
        AgentTools.detach(this)
        // ??鍑鸿矾??????浠?????澶勫紓甯搁兘涓嶅簲璁╂暣????????穿鎺???
        runCatching { scope.cancel() }
        runCatching { focusHandler.removeCallbacksAndMessages(null) }
        runCatching { voice.shutdown() }
        runCatching { agent.shutdown() }
        runCatching { audioExecutor.shutdownNow() }
        super.onDestroy()
    }

    private fun startAssistant() {
        if (prefs.petMode) return
        ContextCompat.startForegroundService(
            this,
            Intent(this, AssistantService::class.java)
        )
    }

    private fun restartAssistant() {
        stopService(Intent(this, AssistantService::class.java))
        startAssistant()
    }

    private var discoveryTried = false
    private var lastBridgeTryAt = 0L
    private var lastStatusMotionKey: String? = null
    private val statusHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private var chargeTickerStarted = false
    private fun startChargeTicker() {
        if (chargeTickerStarted) return
        chargeTickerStarted = true
        chargeHandler.postDelayed(chargeTick, 10_000L)
    }
    private val chargeHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val chargeTick = object : Runnable {
        override fun run() {
            runCatching { ChargeNotifier.check(this@MainActivity) }
            chargeHandler.postDelayed(this, 1_500L)
        }
    }
    private val statusTick = object : Runnable {
        override fun run() {
            runCatching { ChargeNotifier.check(this@MainActivity) }
            if (!prefs.petMode) {
                updateStatus()
                val snap = DeviceStatus.snapshot(this@MainActivity)
                autoSceneTick()
                autoPowerTick(snap)
                // 闊抽噺鎭掑畾 50%锛氬墠鍙版瘡 15 绉掓牎??ｄ????
                        if (uiState == "STANDBY" && !recording) {
                    val alerts = DeviceStatus.check(this@MainActivity, prefs)
                    if (alerts.isNotEmpty()) DeviceStatus.publish(this@MainActivity, alerts)
                }
                runCatching { showBriefingIfNeeded() }
            }
            statusHandler.postDelayed(this, 15_000L)
        }
    }

    private fun showFestivalIfNeeded() {
        val fest = Festivals.today() ?: return
        val key = fest.id + "|" + java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.US).format(java.util.Date())
        if (prefs.festDay == key) return
        prefs.festDay = key
        val dlg = android.app.Dialog(this)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(22), dp(20), dp(22), dp(16))
            background = HoloMemoryPanelDrawable(this@MainActivity)
        }
        root.addView(TextView(this).apply {
            text = fest.title
            textSize = 20f
            setTextColor(Theme.ink)
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = fest.greeting
            textSize = 13f
            setTextColor(Theme.accent)
            setPadding(0, dp(12), 0, dp(6))
            setLineSpacing(dp(6).toFloat(), 1f)
        })
        root.addView(TextView(this).apply {
            text = "—— " + if (fest.id == "seele_birthday") "希儿" else if (fest.id == "elysia_birthday") "爱莉希雅" else assistantName()
            textSize = 11f
            setTextColor(Theme.muted)
            gravity = android.view.Gravity.END
        })
        root.addView(TextView(this).apply {
            text = "知道了"
            textSize = 13f
            gravity = android.view.Gravity.CENTER
            setTextColor(Theme.solidInk)
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.accent)
            }
            setPadding(0, dp(9), 0, dp(9))
            isClickable = true
            setOnClickListener { dlg.dismiss() }
            setPadding(0, dp(11), 0, dp(11))
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(14) })
        dlg.setContentView(root)
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.window?.setLayout((resources.displayMetrics.widthPixels * 0.62f).toInt(), -2)
        dlg.window?.setDimAmount(0.5f)
        dlg.show()
    }

    private fun perceptionMorning() {
        val cal = java.util.Calendar.getInstance()
        val h = cal.get(java.util.Calendar.HOUR_OF_DAY)
        val day = java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.US).format(cal.time)
        if (h in 6..9 && prefs.morningDay != day) {
            prefs.morningDay = day
            speak("早上好，该清体力啦。")
        }
        if ((h >= 23 || h < 4) && prefs.nightDay != day) {
            prefs.nightDay = day
            speak("还不睡吗？早点休息。")
        }
    }

    private fun updateStatus() {
        runCatching { WeatherRefresh.applyTo(this) }
        perceptionMorning()
        if (focusEndAt > System.currentTimeMillis()) { if (focusPill == null) showFocusPill() } else if (focusPill != null) { hideFocusPill() }
        runCatching {
            val snap = DeviceStatus.snapshot(this)
            val speed = DeviceStatus.speed()
            // 只保留「·满」提示；充电中不再加闪电前缀（图标已有动效）。
            val pctText = if (snap.battery >= 0) "${snap.battery}%" else "--"
            binding.tvBatteryStatus?.text = if (snap.full) "$pctText·满" else pctText
        // 去掉闪电后靠图标颜色区分：充电中亮青、满电金色、未充电保持灰白。
        binding.ivBattery?.setColorFilter(
            when {
                snap.full -> 0xFFF2C879.toInt()
                snap.charging -> 0xFF8CF3FF.toInt()
                else -> (if (Theme.dark) 0xFF8FA3BF else 0xFF52627A).toInt()
            }
        )
            binding.tvNetStatus?.text = "↓${speed.down}"
            binding.tvDeviceTemp?.text =
                if (snap.tempC > 0f) String.format(java.util.Locale.US, "%.0f°C", snap.tempC) else "--°C"
            // HUD 只留「天气 + 温度」：地点已在天气弹窗里，长串会把 HUD 推到角色身上。
        val hudWxRaw = prefs.weatherSummary.ifBlank { prefs.weatherCity }
        val hudWx = hudWxRaw.removePrefix(prefs.weatherCity).trim().ifBlank { hudWxRaw }
        binding.tvWeatherStatus?.text = hudWx
            runCatching { deviceCare(snap) }
            val next = ReminderCenter.next(this)
            binding.tvReminderStatus?.text = if (next != null) ReminderCenter.format(next.at) else ""
            binding.reminderCell?.visibility = if (next != null) View.VISIBLE else View.GONE
            binding.weatherCell?.setOnClickListener { showWeatherDialog() }
            binding.reminderCell?.setOnClickListener { showReminderList() }
        }
        if (prefs.petMode) {
            setStatusHierarchy("陪伴模式", "本地", R.color.ice)
            if (autoLocal) {
                updateLocalBadge(if (recovering) "SYNC" else "OFFLINE")
            } else {
                val wasLocal = binding.tvBase.text?.toString()?.contains("LOCAL") == true
                if (!wasLocal) {
                    binding.tvBase.alpha = 1f
                    binding.tvBase.setTextColor(ContextCompat.getColor(this, R.color.muted))
                    binding.tvBase.text = "本地陪伴 · 待机"
                }
            }
            return
        }
        val online = BridgeLink.online
        if (!online && !BridgeLink.known) {
            setSearchingStatus()
        } else {
            setStatusHierarchy(
                "中枢",
                if (online) "已连接" else "离线",
                if (online) R.color.green else R.color.rose
            )
        }
        setModeHierarchy("轻触唤醒")
        binding.tvBase.text = hubLabel()
        runCatching { refreshHubBanner() }
        runCatching { refreshMiyousheCard() }
        binding.tvStatus.setOnClickListener { showSettings() }
        binding.tvBase.setOnClickListener { showSettings() }
        Offline.active = !online
        if (!online) {
            if (bridgeDownSinceAt == 0L) {
                bridgeDownSinceAt = System.currentTimeMillis()
                offlineHandler.postDelayed({
                    if (bridgeDownSinceAt > 0L && !bridgeDownSpoken) onBridgeDownTimeout()
                }, 30_000L)
            }
        } else if (bridgeDownSinceAt != 0L) {
            bridgeDownSinceAt = 0L
            if (bridgeDownSpoken) recoverBridgeLink()
        }
    }

    // ---------------- 断网陪伴（本地模式） ----------------

    private fun isNetworkUp(): Boolean {
        return runCatching {
            val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            val caps = cm.getNetworkCapabilities(cm.activeNetwork) ?: return false
            caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
        }.getOrDefault(true)
    }

    private var thinkingOverlay: FrameLayout? = null
    private var thinkingBlink: ObjectAnimator? = null

    private fun showThinking() {
        if (thinkingOverlay != null || isFinishing || isDestroyed) return
        val ctx = this
        val box = LinearLayout(ctx).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(16), dp(9), dp(18), dp(9))
            background = CyberPanelDrawable(ctx)
            elevation = dp(8).toFloat()
        }
        val dot = TextView(ctx).apply {
            text = "◐"
            textSize = 15f
            setTextColor(ContextCompat.getColor(ctx, R.color.ice))
            setShadowLayer(14f, 0f, 0f, ContextCompat.getColor(ctx, R.color.ice))
        }
        box.addView(
            dot,
            LinearLayout.LayoutParams(dp(22), ViewGroup.LayoutParams.WRAP_CONTENT).apply { marginEnd = dp(8) }
        )
        val label = TextView(ctx).apply {
            text = "希儿在云端想一想…"
            textSize = 11f
            setTextColor(ContextCompat.getColor(ctx, R.color.ice))
        }
        box.addView(label)
        val overlay = FrameLayout(ctx).apply {
            alpha = 0f
            addView(
                box,
                FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT,
                    ViewGroup.LayoutParams.WRAP_CONTENT,
                    Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
                ).apply { bottomMargin = dp(96) }
            )
        }
        (binding.root as ViewGroup).addView(
            overlay,
            ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
        )
        overlay.animate().alpha(1f).setDuration(180).start()
        thinkingBlink = ObjectAnimator.ofFloat(dot, "alpha", 1f, 0.25f).apply {
            duration = 620L
            repeatMode = ObjectAnimator.REVERSE
            repeatCount = ObjectAnimator.INFINITE
        }.also { it.start() }
        thinkingOverlay = overlay
    }

    private fun hideThinking() {
        val overlay = thinkingOverlay ?: return
        thinkingOverlay = null
        thinkingBlink?.cancel()
        thinkingBlink = null
        overlay.animate().alpha(0f).setDuration(160).withEndAction {
            (overlay.parent as? ViewGroup)?.removeView(overlay)
        }.start()
    }

    private fun initOfflineCompanion() {
        val dim = View(this).apply {
            setBackgroundColor(Color.argb(51, 0, 0, 0))
            alpha = 0f
            isClickable = false
            isFocusable = false
        }
        dimView = dim
        (binding.root as? ViewGroup)?.addView(
            dim, ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
        )
        netAvailable = isNetworkUp()
        runCatching {
            val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            cm.registerDefaultNetworkCallback(object : ConnectivityManager.NetworkCallback() {
                override fun onAvailable(network: Network) { runOnUiThread { onNetChanged(true) } }
                override fun onLost(network: Network) {
                    runOnUiThread { if (!isNetworkUp()) onNetChanged(false) }
                }
            })
        }
        if (!netAvailable) onNetChanged(false)
    }

    private fun onNetChanged(up: Boolean) {
        if (up == netAvailable) {
            if (up && autoLocal) recoverFromLocal()
            return
        }
        netAvailable = up
        if (!up) {
            if (autoLocal) return
            pendingOfflineConfirm?.let { offlineHandler.removeCallbacks(it) }
            val confirm = Runnable { if (!netAvailable && !autoLocal) enterLocal("net") }
            pendingOfflineConfirm = confirm
            offlineHandler.postDelayed(confirm, 10_000L)
        } else {
            pendingOfflineConfirm?.let { offlineHandler.removeCallbacks(it) }
            pendingOfflineConfirm = null
            if (autoLocal) recoverFromLocal()
        }
    }

    private fun enterLocal(reason: String) {
        if (autoLocal) return
        autoLocal = true
        linkMode = LinkMode.LOCAL
        Offline.active = true
        localReason = reason
        localSinceAt = System.currentTimeMillis()
        localVoiceSpoken = false
        manualPetBeforeLocal = prefs.petMode
        if (!prefs.petMode) {
            prefs.petMode = true
            prefs.localTts = true
        }
        updateLocalBadge("OFFLINE")
        scheduleStandbyClock()
        dimView?.animate()?.alpha(1f)?.setDuration(700)?.start()
        runCatching { Gdx.graphics.setForegroundFPS(24) }
        updatePetUi()
        setStatusHierarchy("陪伴模式", "本地", R.color.ice)
        setModeHierarchy("本地相伴")
        val voice = Runnable {
            if (autoLocal && !localVoiceSpoken) {
                localVoiceSpoken = true
                if (localReason == "net") speakLocal("网络不在了，我还在。")
            }
        }
        pendingLocalVoice = voice
        offlineHandler.postDelayed(voice, 20_000L)
    }

    private var standbyClock: View? = null
    private val clockHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val clockRunnable = Runnable { showStandbyClock() }
    private val CLOCK_DELAY_MS = 4 * 60_000L

    private fun scheduleStandbyClock() {
        clockHandler.removeCallbacks(clockRunnable)
        if (standbyClock == null) clockHandler.postDelayed(clockRunnable, CLOCK_DELAY_MS)
    }

    private fun cancelStandbyClock() {
        clockHandler.removeCallbacks(clockRunnable)
        standbyClock?.let { (it.parent as? android.view.ViewGroup)?.removeView(it) }
        standbyClock = null
    }

    private fun showStandbyClock() {
        if (!autoLocal || standbyClock != null || isFinishing) return
        val host = findViewById<android.view.ViewGroup>(android.R.id.content) ?: return
        val root = android.widget.FrameLayout(this).apply {
            setBackgroundColor(0xE6000000.toInt())
            isClickable = true
            setOnClickListener { cancelStandbyClock() }
        }
        val now = java.text.SimpleDateFormat("HH:mm", java.util.Locale.CHINA).format(java.util.Date())
        val date = java.text.SimpleDateFormat("M月d日 EEEE", java.util.Locale.CHINA).format(java.util.Date())
        val col = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            gravity = android.view.Gravity.CENTER
        }
        col.addView(android.widget.TextView(this).apply {
            text = now
            setTextColor(0xFFF3F7FF.toInt())
            textSize = 96f
            includeFontPadding = false
        })
        col.addView(android.widget.TextView(this).apply {
            text = date
            setTextColor(0xCCF3F7FF.toInt())
            textSize = 16f
            setPadding(0, android.util.TypedValue.applyDimension(android.util.TypedValue.COMPLEX_UNIT_DIP, 8f, resources.displayMetrics).toInt(), 0, 0)
        })
        root.addView(col, android.widget.FrameLayout.LayoutParams(-2, -2).apply { gravity = android.view.Gravity.CENTER })
        host.addView(root, android.widget.FrameLayout.LayoutParams(-1, -1))
        standbyClock = root
    }

    private fun updateLocalBadge(state: String) {
        badgeBlink?.cancel()
        binding.tvBase.alpha = 1f
        binding.tvBase.text = "⎔ LOCAL / $state"
        binding.tvBase.setTextColor(ContextCompat.getColor(this, R.color.ice))
        badgeBlink = ObjectAnimator.ofFloat(binding.tvBase, "alpha", 1f, 0.45f).apply {
            duration = 1500
            repeatMode = ObjectAnimator.REVERSE
            repeatCount = ObjectAnimator.INFINITE
            start()
        }
    }

    private fun clearLocalBadge() {
        badgeBlink?.cancel()
        badgeBlink = null
        binding.tvBase.alpha = 1f
        binding.tvBase.setTextColor(ContextCompat.getColor(this, R.color.muted))
        binding.tvBase.text = baseLabel()
    }

    /** 右上角地址行：只显示中枢端点。 */
    private fun baseLabel(): String = hubLabel()

    private fun recoverFromLocal() {
        if (recovering) return
        recovering = true
        pendingLocalVoice?.let { offlineHandler.removeCallbacks(it) }
        pendingLocalVoice = null
        val offlineMs = if (localSinceAt > 0) System.currentTimeMillis() - localSinceAt else 0L
        updateLocalBadge("SYNC")
        scope.launch {
            autoLocal = false
            cancelStandbyClock()
        linkMode = LinkMode.ONLINE
            Offline.active = false
            localVoiceSpoken = false
            localSinceAt = 0L
            prefs.petMode = manualPetBeforeLocal
            prefs.localTts = manualPetBeforeLocal
            runCatching { Gdx.graphics.setForegroundFPS(60) }
            dimView?.animate()?.alpha(0f)?.setDuration(600)?.start()
            clearLocalBadge()
            updatePetUi()
            updateStatus()
            if (offlineMs >= 60_000L) {
                speakLocal("我回来了。")
            }
            recovering = false
        }
    }

    private var batteryWarnAt = 0L
    private var coldWarnAt = 0L
    private var rainWarnAt = 0L
    private var lastCareAt = 0L

    private fun deviceCare(snap: DeviceStatus.Snapshot) {
        val now = System.currentTimeMillis()
        if (now - lastCareAt < 20_000L) return
        val summary = prefs.weatherSummary
        if (summary.isBlank()) return
        val temp = Regex("(-?\\d+(?:\\.\\d+)?)\\s*°").find(summary)?.groupValues?.get(1)?.toFloatOrNull()
        val rainy = Regex("雨|雪|雷|冰雹").containsMatchIn(summary)
        if (temp != null && temp <= 8f && now - coldWarnAt > 6 * 3600_000L) {
            coldWarnAt = now
            // gen_400~403 已用角色权重重录（2026-12-11），音色与角色一致。
            careSay("外面只有 ${temp.toInt()}℃，记得添件外套。", "外面有点冷，记得添件外套。")
        } else if (rainy && now - rainWarnAt > 6 * 3600_000L) {
            rainWarnAt = now
            if (summary.contains("雪")) careSay("下雪啦，出门注意路滑，穿暖一点。", "下雪啦，出门注意路滑，穿暖一点。")
            else careSay("今天有雨，出门记得带伞。", "记得带伞，路上小心。")
        }
    }

    private fun careSay(text: String, speakAs: String = text) {
        lastCareAt = System.currentTimeMillis()
        binding.tvDialog.text = text
        binding.tvDialog.visibility = View.VISIBLE
        setMood("SPEAK")
        if (!prefs.eventVoice || prefs.dnd || VoiceCenter.dnd) return
        runCatching {
            StandbyVoiceBank.playText(this, voicePackCharacter(), speakAs, onMood = { mood -> runOnUiThread { setMood(mood) } })
        }
        Log.d("SeeleAgest", "device care: $text")
        return
        Log.d("SeeleAgest", "device care: $text")
    }

    /** 调试门禁：`--ez dndTest true` / `--ez quietTest true` 直接置状态并播一条，便于无 UI 点击的声学复验。 */
    private fun debugVoiceGate(intent: android.content.Intent?) {
        val clearGate = intent?.getBooleanExtra("clearGate", false) == true
        if (clearGate) {
            prefs.dnd = false
            prefs.quietEnabled = false
            prefs.petMode = false
        }
        val dndTest = intent?.getBooleanExtra("dndTest", false) == true
        val quietTest = intent?.getBooleanExtra("quietTest", false) == true
        if (!dndTest && !quietTest && !clearGate) return
        if (quietTest) {
            prefs.quietEnabled = true
            prefs.quietStart = "00:00"
            prefs.quietEnd = "23:59"
        }
        prefs.dnd = dndTest
        binding.root.postDelayed({
            DiagLog.log(
                "gate",
                "debug dnd=" + prefs.dnd + " quiet=" + prefs.inQuietHours() +
                    " quietEnabled=" + prefs.quietEnabled + " eventVoice=" + prefs.eventVoice + " pet=" + prefs.petMode
            )
            // 走真实事件路径（EventRepository → collector → voice gate），比直接 speak() 更能覆盖门禁逻辑。
            // 走真实事件路径；连发两条，第二条才会触发 voice gate（首条被 firstEventScan 吞掉）。
            repeat(2) { n ->
                EventRepository.add(
                    listOf(
                        SeeleEvent(
                            id = HubRuntime.nextEventId(),
                            event = "AUTOMATION.STARRAIL",
                            message = "一条龙完成：门禁调试" + if (n == 0) "" else "2",
                            receivedAt = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.getDefault())
                                .format(java.util.Date()),
                            screenshotUrl = null,
                            screenshotQuality = null,
                            priority = "normal"
                        )
                    )
                )
            }
        }, 2800)
    }
    private fun speakLocal(text: String) {
        // 系统提示同样说人声：先查离线角色语音包，命中就播录音；缺句才退 TTS。
        val character = voicePackCharacter()
        val played = runCatching {
            StandbyVoiceBank.playText(
                context = this,
                character = character,
                text = text,
                onDone = { runOnUiThread { finishSpeech(speechSeq) } }
            )
        }.getOrDefault(false)
        if (played) return
        val skin = SpineSkins.byIndex(prefs.skinIndex)
        val engine = localTtsEngine ?: SystemTtsEngine(this, skin.voicePitch, skin.voiceSpeed).also { localTtsEngine = it }
        engine.speak(text, {}, {})
    }
    private fun onBridgeDownTimeout() {
        if (autoLocal || !netAvailable || prefs.petMode) return
        if (bridgeDownSpoken) return
        bridgeDownSpoken = true
        updateLocalBadge("OFFLINE")
        speakLocal("电脑那边的连接断开了，我会陪着你的。")
    }

    private fun recoverBridgeLink() {
        bridgeDownSpoken = false
        badgeBlink?.cancel()
        badgeBlink = null
        binding.tvBase.alpha = 1f
        binding.tvBase.setTextColor(ContextCompat.getColor(this, R.color.muted))
        binding.tvBase.text = baseLabel()
    }
    private fun hubLabel(): String {
        val ep = prefs.hubEndpoint
        return if (ep.isBlank()) "中枢 · 搜索中" else "中枢 · $ep"
    }

    private fun hubStatusText(): String = buildString {
        val ep = prefs.hubEndpoint.ifBlank { "尚未发现" }
        append("中枢 ").append(ep)
        append(if (BridgeLink.online) " · 已连接" else " · 未连接")
        if (HubRuntime.clients > 0) append(" · ${HubRuntime.clients} 台设备")
        if (HubRuntime.resin >= 0) append(" · 树脂 ${HubRuntime.resin}")
    }

    private fun cmpVersion(a: String, b: String): Int {
        val x = a.trim().split(".").map { it.toIntOrNull() ?: 0 }
        val y = b.trim().split(".").map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(x.size, y.size)) {
            val d = (x.getOrElse(i) { 0 }) - (y.getOrElse(i) { 0 })
            if (d != 0) return d
        }
        return 0
    }

    private fun refreshHubBanner() {
        // 主页不再常驻「离线模式 / 正在重连」提示（用户要求删除）；
        // 只保留中枢版本过低的升级提醒，其余状态交给顶部「中枢 · 已连接/离线」与抽屉。
        val banner = findViewById<android.widget.TextView>(R.id.tvHubBanner) ?: return
        val minHub = HubRuntime.minHub.ifBlank { "0.0.1" }
        val hv = HubRuntime.hubVersion
        val code = HubRuntime.hubVersionCode
        val oldHub = if (code > 0L) {
            HubRuntime.minHubCode > 0L && code < HubRuntime.minHubCode
        } else {
            hv.isNotBlank() && cmpVersion(hv, minHub) < 0
        }
        banner.visibility = if (oldHub) android.view.View.VISIBLE else android.view.View.GONE
        if (oldHub) {
            val text = "中枢版本 v" + hv + " 过低，请升级 PC 端（≥ " + minHub + "）"
            if (banner.tag != text) {
                banner.tag = text
                banner.text = text
            }
        }
    }
    private fun recentHubs(): MutableList<Triple<String, String, String>> =
        prefs.hubRecent.lines().filter { it.isNotBlank() }.map {
            val p = it.split("\t")
            Triple(p.getOrElse(0) { "" }, p.getOrElse(1) { "" }, p.getOrElse(2) { "" })
        }.toMutableList()

    private fun renameHub(ep: String) {
        val list = recentHubs()
        val cur = list.firstOrNull { it.second == ep }?.first.orEmpty()
        val dlg = android.app.Dialog(this)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(22), dp(18), dp(22), dp(14))
            background = HoloMemoryPanelDrawable(this@MainActivity)
        }
        root.addView(TextView(this).apply {
            text = "备注中枢"
            textSize = 18f
            setTextColor(Theme.ink)
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = "给这个中枢起个好认的名字 · $ep"
            textSize = 11.5f
            setTextColor(Theme.muted)
            setPadding(0, dp(6), 0, dp(12))
        })
        val et = android.widget.EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(cur)
            hint = "家里 / 公司 / 测试机"
            setSingleLine(true)
            textSize = 15f
            setTextColor(Theme.ink)
            setHintTextColor(Theme.muted)
            setPadding(dp(8), dp(8), dp(8), dp(8))
        }
        root.addView(et, LinearLayout.LayoutParams(-1, -2))
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = android.view.Gravity.END
            setPadding(0, dp(14), 0, 0)
        }
        val cancel = TextView(this).apply {
            text = "取消"; textSize = 13f; gravity = android.view.Gravity.CENTER
            setTextColor(Theme.accentSoft)
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(20).toFloat(); setStroke(dp(1), Theme.accentSoft); setColor(0x00000000)
            }
            setPadding(dp(18), dp(9), dp(18), dp(9))
            setOnClickListener { dlg.dismiss() }
        }
        val save = TextView(this).apply {
            text = "保存"; textSize = 13f; gravity = android.view.Gravity.CENTER
            setTextColor(0xFF1A1A1A.toInt())
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(20).toFloat(); setColor(Theme.accent)
            }
            setPadding(dp(22), dp(9), dp(22), dp(9))
        }
        // 横屏全屏输入法会盖住对话框底部的「取消/保存」，键盘上的「完成」也要能提交，
        // 否则用户只能先按返回键收起输入法才点得到按钮（B3 真机复现）。
        val commit = {
            val nm = et.text.toString().trim().ifBlank { "中枢" }
            val out = list.map { if (it.second == ep) Triple(nm, it.second, it.third) else it }
            prefs.hubRecent = out.joinToString("\n") { it.first + "\t" + it.second + "\t" + it.third }
            dlg.dismiss()
            SeeleToast.makeText(this, "已改名：" + nm, Toast.LENGTH_SHORT).show()
            dismissSettings()
            uiHandler.postDelayed({ showSettings() }, 150)
        }
        save.setOnClickListener { commit() }
        et.imeOptions = android.view.inputmethod.EditorInfo.IME_ACTION_DONE
        et.setOnEditorActionListener { _, actionId, ev ->
            val done = actionId == android.view.inputmethod.EditorInfo.IME_ACTION_DONE ||
                (actionId == android.view.inputmethod.EditorInfo.IME_NULL &&
                    ev?.action == android.view.KeyEvent.ACTION_DOWN)
            if (done) { commit(); true } else false
        }
        row.addView(cancel, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = dp(10) })
        row.addView(save, LinearLayout.LayoutParams(-2, -2))
        root.addView(row, LinearLayout.LayoutParams(-1, -2))
        dlg.setContentView(root)
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.window?.setSoftInputMode(
            android.view.WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE or
                android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
        )
        dlg.show()
    }

    private fun rememberHub(nameV: String, ep: String, tok: String) {
        if (ep.isBlank()) return
        val list = recentHubs().filter { it.second != ep }.toMutableList()
        list.add(0, Triple(nameV.ifBlank { HubRuntime.hubName.ifBlank { "中枢" } }, ep, tok))
        prefs.hubRecent = list.take(3).joinToString("\n") { it.first + "\t" + it.second + "\t" + it.third }
    }

    private fun refreshMiyousheCard() {
        val card = findViewById<android.view.View>(R.id.cardMiyoushe)
        card?.visibility = android.view.View.GONE
        val tvResin = findViewById<android.widget.TextView>(R.id.tvResin)
        val tvTasks = findViewById<android.widget.TextView>(R.id.tvTasks)
        val tvExp = findViewById<android.widget.TextView>(R.id.tvExpedition)
        val tvTag = findViewById<android.widget.TextView>(R.id.tvMiyousheTag)
        val tvTime = findViewById<android.widget.TextView>(R.id.tvMiyousheTime)
        val max = when {
            HubRuntime.maxResin > 0 -> HubRuntime.maxResin
            prefs.resinMax > 0 -> prefs.resinMax
            else -> -1
        }
        val r = if (HubRuntime.resin >= 0) HubRuntime.resin else prefs.resinCache
        val star = false
        val tasks = when {
            HubRuntime.tasks.isNotBlank() -> HubRuntime.tasks
            prefs.taskCache >= 0 && prefs.taskTotal > 0 -> prefs.taskCache.toString() + "/" + prefs.taskTotal
            else -> ""
        }
        val sr = HubRuntime.starPower
        val sm = HubRuntime.starMax
        val srec = HubRuntime.starRecoverSec
        val starEta = when {
            sr < 0 || sm <= 0 -> "等待数据"
            sr >= sm -> "已溢出"
            srec > 0 -> {
                val sec = ((sm - sr).coerceAtLeast(1) * srec).toLong()
                "约 ${sec / 3600}h${(sec % 3600) / 60}m"
            }
            else -> "恢复中"
        }
        if (star) {
            tvResin?.text = "开拓力 " + (if (sr >= 0) sr.toString() else "--") + "/" + (if (sm > 0) sm.toString() else "--")
            tvTasks?.text = "恢复 " + starEta
            tvExp?.visibility = android.view.View.GONE
        } else {
            tvResin?.text = "树脂 " + (if (r >= 0) r.toString() else "--") + "/" + (if (max > 0) max.toString() else "--")
            tvTasks?.text = "委托 " + tasks.ifBlank { "-" }
            tvExp?.text = "探索 " + HubRuntime.expedition.ifBlank { "-" }
        }
        val at = if (HubRuntime.updatedAt > 0L) HubRuntime.updatedAt else prefs.resinAt
        val online = BridgeLink.online && HubRuntime.connected
        tvTag?.text = if (online) "在线" else "离线"
        tvTag?.setTextColor(ContextCompat.getColor(this, if (online) R.color.ice else R.color.rose))
        tvTime?.text = if (at > 0L)
            "更新 " + SimpleDateFormat("HH:mm", Locale.getDefault()).format(Date(at))
        else "未更新"
        val chip = findViewById<android.widget.TextView>(R.id.tvHubStats)
        if (chip != null) {
            val rs = if (r >= 0) r.toString() else "--"
            val mx = if (max > 0) max.toString() else "--"
            chip.text = if (star) "开拓力 ${if (sr >= 0) sr else "--"}/${if (sm > 0) sm else "--"} · $starEta" else "树脂 $rs/$mx · 委托 ${tasks.ifBlank { "-" }}"
            chip.setTextColor(ContextCompat.getColor(this, if (online) R.color.ice else R.color.rose))
        }
    }

    private fun inQuietHours(): Boolean = prefs.inQuietHours()
    /** 事件类播报模板：优先用当前角色音色。返回 null 表示不播报。 */
    private fun eventSpeakLine(ev: SeeleEvent): String? {
        val now = System.currentTimeMillis()
        val dk = ev.event.uppercase(Locale.US)
        if (now - (HubRuntime.lastSpoken[dk] ?: 0L) < 10 * 60 * 1000L) return null
        HubRuntime.lastSpoken[dk] = now
        val k = dk
        return when {
            k.contains("RESIN_FULL") -> lineFor("体力满了哦，再不清就浪费啦。", "体力满啦，再不清就浪费了哦～")
            k.contains("DRAGON_END") || k.contains("DRAGON") -> lineFor("一条龙跑完了，辛苦啦。", "一条龙完成啦，辛苦你啦～")
            k.contains("COMMISSION") -> lineFor("今天的委托都清完了。", "委托都清完啦，真棒～")
            k.contains("FISH_DONE") || k.contains("FISH") -> lineFor("钓鱼结束了，收获怎么样？", "钓鱼结束啦，收获怎么样呢～")
            k.contains("STUCK") -> lineFor("脚本卡住了，要去看一眼吗？", "脚本卡住了哦，要去看一下吗～")
            k.contains("EXPEDITION") -> lineFor("探索派遣完成了。", "探索派遣完成啦～")
            else -> null
        }
    }

    private fun showQuietDialog() {
        val dlg = PageShell()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(18), dp(20), dp(14))
            background = HoloMemoryPanelDrawable(this@MainActivity)
        }
        root.addView(TextView(this).apply {
            text = "静音时段"
            textSize = 18f
            setTextColor(Theme.ink)
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = "此时段内事件只显示卡片，不播报。格式 HH:mm，可跨零点。"
            textSize = 12f
            setTextColor(Theme.muted)
            setPadding(0, dp(6), 0, dp(10))
        })
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = android.view.Gravity.CENTER_VERTICAL
        }
        val etA = android.widget.EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(prefs.quietStart)
            hint = "23:00"
            textSize = 14f
            setTextColor(Theme.ink)
            setPadding(dp(6), dp(4), dp(6), dp(4))
        }
        val etB = android.widget.EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(prefs.quietEnd)
            hint = "08:00"
            textSize = 14f
            setTextColor(Theme.ink)
            setPadding(dp(6), dp(4), dp(6), dp(4))
        }
        row.addView(etA, LinearLayout.LayoutParams(dp(88), -2))
        row.addView(TextView(this).apply {
            text = " 至 "
            textSize = 13f
            setTextColor(Theme.muted)
        })
        row.addView(etB, LinearLayout.LayoutParams(dp(88), -2))
        root.addView(row, LinearLayout.LayoutParams(-1, -2))
        val switchRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = android.view.Gravity.CENTER_VERTICAL
            setPadding(0, dp(10), 0, 0)
        }
        switchRow.addView(TextView(this).apply {
            text = "启用静音时段"
            textSize = 13f
            setTextColor(Theme.ink)
        }, LinearLayout.LayoutParams(0, -2, 1f))
        val sw = android.widget.Switch(this).apply { isChecked = prefs.quietEnabled }
        switchRow.addView(sw)
        root.addView(switchRow, LinearLayout.LayoutParams(-1, -2))
        root.addView(TextView(this).apply {
            text = "保存"
            textSize = 14f
            gravity = android.view.Gravity.CENTER
            setTextColor(Theme.solidInk)
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.accent)
            }
            isClickable = true
            setPadding(0, dp(10), 0, dp(10))
            setOnClickListener {
                val a = etA.text.toString().trim()
                val b = etB.text.toString().trim()
                fun ok(v: String) = Regex("^([01]?\\d|2[0-3]):[0-5]\\d$").matches(v)
                if (!ok(a) || !ok(b)) {
                    SeeleToast.makeText(this@MainActivity, "格式应为 HH:mm", Toast.LENGTH_SHORT).show()
                    return@setOnClickListener
                }
                prefs.quietStart = a
                prefs.quietEnd = b
                prefs.quietEnabled = sw.isChecked
                dlg.dismiss()
                showSettings()
            }
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(14) })
        dlg.setContentView(root)
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.window?.setLayout((resources.displayMetrics.widthPixels * 0.62f).toInt(), -2)
        dlg.window?.setDimAmount(0.5f)
        dlg.show()
    }

    private fun sendTest() {
        if (prefs.petMode) {
            SeeleToast.makeText(this, "陪伴模式下不发送事件", Toast.LENGTH_SHORT).show()
            return
        }
        val now = System.currentTimeMillis()
        val ev = SeeleEvent(
            id = -(now / 1000).toInt(),
            event = "dragon.end",
            message = "一条龙完成（本地测试）",
            receivedAt = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.getDefault()).format(Date(now)),
            screenshotUrl = null,
            screenshotQuality = null,
            priority = "normal"
        )
        EventRepository.add(listOf(ev))
        SeeleToast.makeText(this, "已生成本地测试事件", Toast.LENGTH_SHORT).show()
    }

    private fun initVoice() {
        val skin = SpineSkins.byIndex(prefs.skinIndex)
        val hubHost = prefs.hubEndpoint.substringBeforeLast(':', "")
        val base = GptSoVitsEngine(
            this,
            if (hubHost.isBlank()) "" else "http://$hubHost:8088",
            prefs.hubToken,
            SystemTtsEngine(this, skin.voicePitch, skin.voiceSpeed),
            offline = prefs.petMode,
            pitch = skin.voicePitch,
            speed = skin.voiceSpeed,
            useCache = skin.character != "elysia"
        )
        voice = base
    }

    private fun initAgent() {
        agent = if (prefs.petMode) {
            MockAgentEngine()
        } else {
            DeepSeekAgentEngine(
                apiKey = prefs.deepseekKey,
                model = prefs.agentModel,
                baseUrl = Prefs.DEFAULT_AGENT_BASE,
                fallback = MockAgentEngine()
            )
        }
    }

    /** 说话中再点一下：立刻停下并开口，避免必须等整句播完。 */
    private fun interruptSpeechAndListen() {
        speechSeq++
        listenAfterSpeech = false
        StandbyVoiceBank.stop()
        if (::voice.isInitialized) voice.stop()
        setSpeakingOnly(false)
        setMood("IDLE")
        WakeBus.muted = false
        WakeBus.bargeIn = false
        WakeBus.quiet = false
        enterListening("interrupt")
    }

    private fun setSpeakingOnly(on: Boolean) {
        if (::spine.isInitialized && Gdx.app != null) {
            Gdx.app.postRunnable { spine.setSpeaking(on) }
        }
    }
    private fun startListening() {
        CompanionEngine.noteInteraction(this)
        // 再次说话即打断正在播报的台词（barge-in）
        runCatching { StandbyVoiceBank.stop() }
        if (prefs.petMode) {
            SeeleToast.makeText(this, "陪伴模式下请先退出本地陪伴", Toast.LENGTH_SHORT).show()
            return
        }
        if (recording) return
        if (ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.RECORD_AUDIO
            ) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1001)
            return
        }
        recording = true
        Log.d("SeeleAgest", "listen begin active=$conversationActive turns=$conversationTurns")
        WakeBus.muted = true
        if (WakeWordService.isRunning) stopWakeService()
        WavRecorder.reset()
        if (!conversationActive && binding.tvDialog.text.startsWith("事件：")) {
            binding.tvDialog.visibility = View.GONE
        }
        SeeleToast.makeText(this, "请说话（最多 8 秒）", Toast.LENGTH_SHORT).show()
        audioExecutor.execute {
            val deadline = System.currentTimeMillis() + 1500
            while ((WakeWordService.isRunning || !WakeWordService.micReleased) && System.currentTimeMillis() < deadline) {
                Thread.sleep(20)
            }
            val wav = WavRecorder.recordSmart(8)
            runOnUiThread { handleWav(wav) }
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == WEATHER_LOC_RC) {
            val ok = grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED
            if (ok) weatherLocateAfterGrant?.invoke()
            else SeeleToast.makeText(this, "未授权定位，请手动输入城市", Toast.LENGTH_SHORT).show()
            weatherLocateAfterGrant = null
            return
        }
        if (requestCode == 1001) {
            recording = false
            val ok = grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED
            SeeleToast.makeText(
                this,
                if (ok) "已授权" else "未授权",
                Toast.LENGTH_SHORT
            ).show()
        }
    }

    private fun handleWav(wav: ByteArray?) {
        if (wav == null) {
            recording = false
            WakeBus.muted = false
            SeeleToast.makeText(this, "没有录到声音", Toast.LENGTH_SHORT).show()
            if (conversationActive) {
                handleEmptyConversationTurn()
            } else {
                restartWakeIfNeeded()
                scheduleStandby(2000L)
            }
            return
        }
        scope.launch {
            // 璇嗗???:asr ????杩涚▼鎵??锛沄osk 鍘熺敓宕╂簝????缁撴????ヨ繘绋??紝涓嶄細??鍑哄簲鐢???
            val heard = AsrIpc.transcribe(this@MainActivity, wav)
            val text = heard?.takeIf { it.isNotBlank() }
                ?.let { SpeechTextNormalizer.fix(it) }
                ?.takeUnless { SpeechTextNormalizer.isHallucination(it) }
            Log.d(
                "SeeleAgest",
                "asr source=local raw=${heard?.take(40)} fixed=${text?.take(40)}"
            )
            DiagLog.log(
                "asr",
                "source=local heardLen=${heard?.length ?: 0} fixedLen=${text?.length ?: 0}"
            )
            if (text == null) {
                binding.tvDialog.text = "没听清，再说一次？"
                binding.tvDialog.visibility = View.VISIBLE
                setMood("SPEAK")
                recording = false
                if (conversationActive) {
                    handleEmptyConversationTurn()
                } else {
                    speak(lineFor("我在这里。", "我在这里哦～"))
                }
            } else if (conversationActive && isConversationExit(text)) {
                conversationActive = false
                listenAfterSpeech = false
                binding.tvDialog.text = "你：$text\n好，需要我再叫我。"
                binding.tvDialog.visibility = View.VISIBLE
                setMood("SPEAK")
                recording = false
                speak(lineFor("好，开始了。", "好呀，下次再叫我～"))
            } else {
                conversationEmptyTurns = 0
                val learned = LocalMemory.observe(this@MainActivity, text)
                if (learned) SeeleToast.makeText(this@MainActivity, "记下了", Toast.LENGTH_SHORT).show()
                val local = runCatching { handleLocalIntent(text) }.getOrNull()
                if (local != null) {
                    binding.tvDialog.text = "你：$text\n$local"
                    binding.tvDialog.visibility = View.VISIBLE
                    setMood("SPEAK")
                    prepareConversationReply()
                    continueConversationAfterText()
                } else {
                    val ctx = AgentContext(
                        recentEvents = EventRepository.events.value.take(5).map {
                            "${it.event}: ${it.message}"
                        } + listOfNotNull(
                            DeviceStatus.summary(this@MainActivity),
                            prefs.mihoyoRoster.ifBlank { null }
                        ),
                        history = memory.snapshot(),
                        memory = LocalMemory.prompt(this@MainActivity, text),
                        knowledge = GenshinKnowledge.prompt(text),
                        character = SpineSkins.currentCharacter(prefs)
                    )
                    showThinking()
                    val reply = runCatching {
                        val deep = agent as? DeepSeekAgentEngine
                        if (deep != null && deep.isConfigured) {
                            val prefix = "你：$text\n"
                            binding.tvDialog.text = prefix
                            binding.tvDialog.visibility = View.VISIBLE
                            deep.replyStream(text, ctx) { delta ->
                                runOnUiThread {
                                    if (!isFinishing && !isDestroyed) {
                                        val current = binding.tvDialog.text.toString()
                                            .removePrefix(prefix)
                                        binding.tvDialog.text = prefix + current + delta
                                    }
                                }
                            }
                        } else {
                            agent.reply(text, ctx)
                        }
                    }.getOrElse {
                        AgentReply(LocalAgent.reply(text))
                    }
                    hideThinking()
                    memory.addUser(text)
                    memory.addAssistant(reply.text)
                    Log.d(
                        "SeeleAgest",
                        "agent source=${reply.source} history=${ctx.history.size} len=${reply.text.length}"
                    )
                    binding.tvDialog.text = "你：$text\n${reply.text}"
                    binding.tvDialog.visibility = View.VISIBLE
                    setMood(reply.mood)
                    prepareConversationReply()
                    continueConversationAfterText()
                }
            }
            recording = false
        }
    }

    /**
     * 快速本地指令：天气、提醒、音量、设备状态、时间。
     * 命中就返回本地回复，未命中返回 null 交给 DeepSeek。
     */
    private suspend fun handleLocalIntent(text: String): String? {
        val t = text.trim()
        if (t.isBlank()) return null

        if (t.contains("音量")) {
            return "音量跟随系统，直接按手机侧键调就好。"
        }
        if (t.contains("电量") || t.contains("网络") || t.contains("设备状态") ||
            t.contains("手机状态") || t.contains("机身温度") || t.contains("电池温度")
        ) {
            return DeviceStatus.speakable(this)
        }
        if (t.contains("天气") || t.contains("气温") || t.contains("下雨") ||
            t.contains("多少度")
        ) {
            val city = extractCity(t)
            val result = Weather.fetch(city)
            return result.fold(
                onSuccess = {
                    prefs.weatherCity = it.city
                    prefs.weatherSummary = "${it.city} ${it.temp}°C"
                    Weather.speech(it)
                },
                onFailure = { "天气没查到，可能网络不通。" }
            )
        }
        if (t.contains("记一下") || t.contains("记下来") || t.contains("记录一下") || t.contains("帮我记")) {
            var body = t.replace(Regex("^(帮我|请|麻烦)?(记一下|记下来|记录一下|记住)[，,：:、\\s]*"), "").trim()
            if (body.isBlank()) body = t
            val parsed = parseReminder(body)
            if (parsed != null) {
                ReminderCenter.add(this, parsed.first, parsed.second)
                MemoryStore.get(this).remember(ReminderCenter.format(parsed.first) + " " + parsed.second, "note", "reminder")
                return "好，记下了：" + parsed.second + "。" + ReminderCenter.format(parsed.first) + "我叫你。"
            }
            val dayMatch = Regex("^(今天|明天|后天|今晚)").find(body)
            if (dayMatch != null) {
                val cal = java.util.Calendar.getInstance()
                cal.set(java.util.Calendar.HOUR_OF_DAY, if (dayMatch.value == "今晚") 20 else 9)
                cal.set(java.util.Calendar.MINUTE, 0)
                cal.set(java.util.Calendar.SECOND, 0)
                cal.set(java.util.Calendar.MILLISECOND, 0)
                when (dayMatch.value) {
                    "明天" -> cal.add(java.util.Calendar.DAY_OF_MONTH, 1)
                    "后天" -> cal.add(java.util.Calendar.DAY_OF_MONTH, 2)
                }
                if (cal.timeInMillis <= System.currentTimeMillis()) cal.add(java.util.Calendar.DAY_OF_MONTH, 1)
                val what = body.substring(dayMatch.value.length).trim().ifBlank { body }
                ReminderCenter.add(this, cal.timeInMillis, what)
                MemoryStore.get(this).remember(ReminderCenter.format(cal.timeInMillis) + " " + what, "note", "reminder")
                return "好，记下了：" + what + "。" + ReminderCenter.format(cal.timeInMillis) + "提醒你。"
            }
            MemoryStore.get(this).remember(body, "note")
            return "好，记下了：" + body + "。"
        }
        if (t.contains("提醒我") || t.contains("叫我") || t.contains("提醒")) {
            val parsed = parseReminder(t)
                ?: return "要什么时候提醒你？可以说“10 分钟后提醒我喝水”。"
            ReminderCenter.add(this, parsed.first, parsed.second)
            return "好，${ReminderCenter.format(parsed.first)} 提醒你${parsed.second}。"
        }
        if (t.contains("几点") || t.contains("现在的时间") || t.contains("现在时间")) {
            return "现在是 " + java.text.SimpleDateFormat(
                "HH:mm",
                java.util.Locale.getDefault()
            ).format(java.util.Date()) + "。"
        }
        return null
    }

    private fun extractCity(text: String): String {
        val stop = setOf("今天", "明天", "现在", "这里", "外面", "查一下", "看看", "天气", "多少度")
        Regex("(?:查一下|看看)\\s*([\\u4e00-\\u9fa5]{2,8}?)(?:的)?天气").find(text)
            ?.groupValues?.get(1)?.trim()?.let { if (it.length in 2..8 && it !in stop) return it }
        Regex("([\\u4e00-\\u9fa5]{2,8}?)(?:今天|明天|现在)?(?:天气|气温|多少度|下雨)").find(text)
            ?.groupValues?.get(1)?.trim()?.let { if (it.length in 2..8 && it !in stop) return it }
        return prefs.weatherCity
    }

    private fun parseReminder(text: String): Pair<Long, String>? {
        val now = System.currentTimeMillis()
        Regex("([0-9一二两三四五六七八九十]+)\\s*分钟(?:后|以后)?\\s*(?:提醒我?|叫我)?\\s*(.*)").find(text)?.let { m ->
            val n = parseCnInt(m.groupValues[1]) ?: return@let
            val what = m.groupValues[2].trim().trimEnd('。', '！', '!', '.').ifBlank { "提醒" }
            return (now + n * 60_000L) to what
        }
        Regex("([0-9一二两三四五六七八九十]+)\\s*个?小时(?:后|以后)?\\s*(?:提醒我?|叫我)?\\s*(.*)").find(text)?.let { m ->
            val n = parseCnInt(m.groupValues[1]) ?: return@let
            val what = m.groupValues[2].trim().trimEnd('。', '！', '!', '.').ifBlank { "提醒" }
            return (now + n * 3_600_000L) to what
        }
        Regex("([0-9一二两三四五六七八九十]+)\\s*秒(?:后|以后)?\\s*(?:提醒我?|叫我)?\\s*(.*)").find(text)?.let { m ->
            val n = parseCnInt(m.groupValues[1]) ?: return@let
            val what = m.groupValues[2].trim().trimEnd('。', '！', '!', '.').ifBlank { "提醒" }
            return (now + n * 1_000L) to what
        }
        Regex("(今天|明天|后天)?\\s*([0-9]{1,2}|[一二两三四五六七八九十]{1,3})\\s*[点:：]\\s*([0-9]{1,2}|[一二两三四五六七八九十]{1,3}|半)?\\s*分?\\s*(?:提醒我?|叫我)?\\s*(.*)").find(text)?.let { m ->
            val day = m.groupValues[1]
            val hour = parseCnInt(m.groupValues[2]) ?: return@let
            val rawMin = m.groupValues[3]
            val minute = if (rawMin == "半") 30 else rawMin.takeIf { it.isNotBlank() }?.let { parseCnInt(it) } ?: 0
            if (hour > 23 || minute > 59) return@let
            val cal = java.util.Calendar.getInstance()
            cal.set(java.util.Calendar.HOUR_OF_DAY, hour)
            cal.set(java.util.Calendar.MINUTE, minute)
            cal.set(java.util.Calendar.SECOND, 0)
            cal.set(java.util.Calendar.MILLISECOND, 0)
            if (day == "明天") cal.add(java.util.Calendar.DAY_OF_MONTH, 1)
            if (day == "后天") cal.add(java.util.Calendar.DAY_OF_MONTH, 2)
            if (cal.timeInMillis <= now) cal.add(java.util.Calendar.DAY_OF_MONTH, 1)
            val what = m.groupValues[4].trim().trimEnd('。', '！', '!', '.').ifBlank { "提醒" }
            return cal.timeInMillis to what
        }
        return null
    }

    /** 中文/阿拉伯数字 → Int；支持 0-9、一/二/两/…/九、十、X十、十X、X十Y。 */
    private fun parseCnInt(raw: String): Int? {
        val s = raw.trim()
        if (s.isEmpty()) return null
        s.toIntOrNull()?.let { return it }
        val digits = mapOf(
            '零' to 0, '一' to 1, '二' to 2, '两' to 2, '三' to 3, '四' to 4,
            '五' to 5, '六' to 6, '七' to 7, '八' to 8, '九' to 9
        )
        if (s == "十") return 10
        val tenIdx = s.indexOf('十')
        if (tenIdx >= 0) {
            val tens = if (tenIdx == 0) 1 else digits[s[tenIdx - 1]] ?: return null
            if (tenIdx == s.lastIndex) return tens * 10
            val ones = digits[s[tenIdx + 1]] ?: return null
            return tens * 10 + ones
        }
        if (s.length == 1) return digits[s[0]]
        return null
    }

    private fun assistantName(): String = SpineSkins.characterName(prefs)

    private fun showBriefingIfNeeded() {
        val period = Briefing.due(this) ?: return
        Briefing.mark(prefs, period)
        val text = Briefing.build(this, prefs, period)
        binding.tvDialog.text = text
        binding.tvDialog.visibility = View.VISIBLE
        setMood("SPEAK")
        // 简报只显示文字
    }

    private fun showSceneDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(this@MainActivity)
            setPadding(dp(18), dp(12), dp(18), dp(14))
        }
        val dialog = PageShell()
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        header.addView(TextView(this).apply {
            text = ""
            setCompoundDrawablesWithIntrinsicBounds(R.drawable.ic_back, 0, 0, 0)
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 26f
            gravity = Gravity.CENTER
            setPadding(dp(2), dp(2), dp(10), dp(2))
            setOnClickListener { dialog.dismiss(); reopenDrawer() }
        })
        header.addView(TextView(this).apply {
            text = "选择场景"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 20f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        }, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(header)
        root.addView(TextView(this).apply {
            text = "只调整亮度与提示，不操作游戏。"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 9f
            setPadding(0, dp(2), 0, dp(8))
        })
        val grid = GridLayout(this).apply {
            columnCount = 2
            rowCount = 2
            alignmentMode = GridLayout.ALIGN_BOUNDS
        }
        var scenePulse: android.animation.ObjectAnimator? = null
        for (mode in SceneMode.values()) {
            val selected = prefs.sceneMode == mode.id
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                setPadding(dp(8), dp(4), dp(8), dp(4))
                background = GradientDrawable().apply {
                    cornerRadius = dp(12).toFloat()
                    setColor(if (selected) Theme.navSel else Theme.cardBg)
                    setStroke(dp(if (selected) 2 else 1), if (selected) Theme.accent else Theme.cardStroke)
                }
                isClickable = true
                setOnClickListener {
                    applyScene(mode)
                    reactToScene(mode)
                    dialog.dismiss()
                }
            }
            if (selected) {
                scenePulse = android.animation.ObjectAnimator.ofFloat(card, "alpha", 1f, 0.82f).apply {
                    duration = 1100L
                    repeatCount = android.animation.ValueAnimator.INFINITE
                    repeatMode = android.animation.ValueAnimator.REVERSE
                    start()
                }
            }
            val iconBox = FrameLayout(this).apply {
                background = GradientDrawable().apply {
                    cornerRadius = dp(8).toFloat()
                    setColor(Theme.soft)
                    setStroke(dp(1), Theme.divider)
                }
            }
            iconBox.addView(ImageView(this).apply {
                setImageResource(
                    when (mode) {
                        SceneMode.DAILY -> R.drawable.ic_scene_day
                        SceneMode.WORK -> R.drawable.ic_scene_work
                        SceneMode.GAME -> R.drawable.ic_scene_game
                        SceneMode.SLEEP -> R.drawable.ic_scene_sleep
                    }
                )
                setColorFilter(
                    ContextCompat.getColor(
                        this@MainActivity,
                        if (selected) R.color.ice else R.color.muted
                    )
                )
            }, FrameLayout.LayoutParams(dp(22), dp(22), Gravity.CENTER))
            card.addView(iconBox, LinearLayout.LayoutParams(dp(38), dp(38)).apply {
                gravity = Gravity.CENTER_HORIZONTAL
                bottomMargin = dp(6)
            })
            card.addView(TextView(this).apply {
                text = mode.label
                setTextColor(
                    ContextCompat.getColor(
                        this@MainActivity,
                        if (selected) R.color.ice else R.color.ink
                    )
                )
                textSize = 15f
                gravity = Gravity.CENTER
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            }, LinearLayout.LayoutParams(-1, -2))
            card.addView(TextView(this).apply {
                text = when (mode) {
                    SceneMode.DAILY -> "我会正常提醒你的哦"
                    SceneMode.WORK -> "专注 · 免打扰"
                    SceneMode.SLEEP -> "极暗 · 静音"
                    SceneMode.GAME -> "中枢开启 · 强提醒"
                }
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 10f
                maxLines = 1
                gravity = Gravity.CENTER
            }, LinearLayout.LayoutParams(-1, -2))
            val lp = GridLayout.LayoutParams(
                GridLayout.spec(GridLayout.UNDEFINED),
                GridLayout.spec(GridLayout.UNDEFINED, 1f)
            ).apply {
                width = 0
                height = dp(92)
                setMargins(dp(5), dp(5), dp(5), dp(5))
            }
            grid.addView(card, lp)
        }
        root.addView(grid)
        dialog.setContentView(root)
        dialog.setOnShowListener {
            val dm = resources.displayMetrics
            val w = minOf(dp(640), (dm.widthPixels * 0.76f).toInt())
            dialog.setLayout(w, 0)
        }
        dialog.setOnDismissListener { scenePulse?.cancel() }
        dialog.show()

    }

    /** 供工具页调用：想一想到歪头。 */
    fun spineTiltHead() {
        if (!::spine.isInitialized || Gdx.app == null) return
        Gdx.app.postRunnable { runCatching { spine.think() } }
    }

    private fun reactToScene(mode: SceneMode) {
        if (!::spine.isInitialized || Gdx.app == null) return
        Gdx.app.postRunnable {
            runCatching {
                when (mode) {
                    SceneMode.DAILY -> spine.wave()
                    SceneMode.WORK -> spine.think()
                    SceneMode.SLEEP -> spine.crossArms()
                    SceneMode.GAME -> spine.cheer()
                }
            }
        }
    }

    fun applyAgentScene(scene: String, minutes: Int) {
        runOnUiThread {
            if (scene == "focus") {
                startFocus(minutes)
            } else {
                applyScene(SceneMode.byId(scene))
            }
        }
    }

    private fun applyScene(mode: SceneMode, auto: Boolean = false) {
        prefs.sceneMode = mode.id
        prefs.sceneAutoApplied = auto
        when (mode) {
            SceneMode.SLEEP -> setScreenBrightness(0.12f)
            SceneMode.DAILY -> setScreenBrightness(0.55f)
            SceneMode.WORK -> setScreenBrightness(0.45f)
            SceneMode.GAME -> setScreenBrightness(0.55f)
        }
        SeeleToast.makeText(this, "场景已切换", Toast.LENGTH_SHORT).show()
        if (uiState == "STANDBY") binding.tvMode?.text = "轻触唤醒"
    }

    private fun autoSceneTick() {
        if (prefs.petMode) return
        val cal = java.util.Calendar.getInstance()
        val minutes = cal.get(java.util.Calendar.HOUR_OF_DAY) * 60 + cal.get(java.util.Calendar.MINUTE)
        val sleepTime = minutes >= 23 * 60 + 30 || minutes < 7 * 60
        val mode = SceneMode.byId(prefs.sceneMode)
        if (sleepTime && mode == SceneMode.DAILY) {
            applyScene(SceneMode.SLEEP, auto = true)
        } else if (!sleepTime && mode == SceneMode.SLEEP && prefs.sceneAutoApplied) {
            applyScene(SceneMode.DAILY, auto = true)
        }
    }

    private fun autoPowerTick(snap: DeviceStatus.Snapshot) {
        if (prefs.petMode) return
        if (snap.battery in 0..20 && !snap.charging && prefs.wakeEnabled) {
            prefs.wakeEnabled = false
            prefs.wakeAutoDisabled = true
            stopWakeService()
            SeeleToast.makeText(this, "电量偏低，唤醒已关闭", Toast.LENGTH_SHORT).show()
        } else if (prefs.wakeAutoDisabled && (snap.charging || snap.battery >= 25)) {
            prefs.wakeAutoDisabled = false
            prefs.wakeEnabled = true
            startWakeService()
            SeeleToast.makeText(this, "电量恢复，唤醒已重新开启", Toast.LENGTH_SHORT).show()
        }
        val hot = snap.tempC >= 45f
        if (hot && !prefs.thermalThrottled) {
            prefs.thermalThrottled = true
            Gdx.app?.postRunnable { Gdx.graphics.setForegroundFPS(30) }
        } else if (!hot && prefs.thermalThrottled) {
            prefs.thermalThrottled = false
            Gdx.app?.postRunnable { Gdx.graphics.setForegroundFPS(60) }
        }
    }

    private fun focusLabel(): String {
        val left = focusEndAt - System.currentTimeMillis()
        if (left <= 0L) return "专注模式"
        val sec = left / 1000L
        return String.format(java.util.Locale.US, "%02d:%02d", sec / 60, sec % 60)
    }

    private fun showFocusDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val active = focusEndAt > System.currentTimeMillis()
        var selected = 25
        val dialog = PageShell()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(14), dp(20), dp(16))
        }
        root.addView(navHeader("专注模式") { dialog.dismiss(); reopenDrawer() })
        val status = TextView(this).apply {
            text = if (active) "专注进行中 · 别分心哦" else "选择时长，开始一段安静时间"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10.5f
            setPadding(dp(46), dp(2), 0, dp(10))
        }
        root.addView(status)
        val body = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val left = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, dp(10), 0)
        }
        left.addView(TextView(this).apply {
            text = "时长"
            setTextColor(Theme.accent)
            textSize = 10f
            letterSpacing = 0.18f
        })
        left.addView(TextView(this).apply {
            text = "MIN"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 8f
            setPadding(0, 0, 0, dp(6))
        })
        val chipMinutes = listOf(15, 25, 45, 60)
        val chips = GridLayout(this).apply { columnCount = 2 }
        val chipViews = mutableListOf<TextView>()

        val right = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
        }
        val ringBox = FrameLayout(this)
        val ring = FocusRingView(this)
        ringBox.addView(ring, FrameLayout.LayoutParams(dp(150), dp(150), Gravity.CENTER))
        val timer = TextView(this).apply {
            text = if (active) "00:00" else "25:00"
            setTextColor(Theme.accent)
            textSize = 30f
            gravity = Gravity.CENTER
            setTypeface(android.graphics.Typeface.MONOSPACE, android.graphics.Typeface.BOLD)
        }
        ringBox.addView(timer, FrameLayout.LayoutParams(-2, -2, Gravity.CENTER))
        right.addView(ringBox, LinearLayout.LayoutParams(dp(150), dp(150)))
        right.addView(TextView(this).apply {
            text = "·  ·  ·  ·  ·  ·  ·  ·  ·  ·"
            setTextColor(if (Theme.dark) Color.parseColor("#3E5A80") else Color.parseColor("#A7B6C6"))
            textSize = 12f
            gravity = Gravity.CENTER
            setPadding(0, dp(6), 0, dp(2))
        })
        val action = Button(this).apply {
            isAllCaps = false
            textSize = 13f
            text = if (active) "停止专注" else "开始专注"
            setTextColor(if (active) ContextCompat.getColor(this@MainActivity, R.color.rose) else Theme.solidInk)
            background = GradientDrawable().apply {
                cornerRadius = dp(12).toFloat()
                if (active) {
                    setColor(0x14FF6B81)
                    setStroke(dp(1), 0x66FF6B81)
                } else {
                    setColor(Theme.accent)
                    setStroke(dp(1), Theme.accent)
                }
            }
            setOnClickListener {
                if (active) {
                    stopFocus()
                } else {
                    focusTotalMs = selected * 60_000L
                    startFocus(selected)
                }
                dialog.dismiss()
            }
        }
        right.addView(action, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(8) })

        fun paintChips() {
            chipViews.forEachIndexed { idx, tv ->
                val on = chipMinutes[idx] == selected
                if (Theme.dark) {
                    tv.setTextColor(Color.parseColor(if (on) "#08111F" else "#8FA3BF"))
                    tv.background = GradientDrawable().apply {
                        cornerRadius = dp(14).toFloat()
                        setColor(Color.parseColor(if (on) "#7FD8F0" else "#0E1626"))
                        setStroke(dp(1), Color.parseColor(if (on) "#A9C3E6" else "#22304A"))
                    }
                } else {
                    tv.setTextColor(Color.parseColor(if (on) "#08222B" else "#1B2534"))
                    tv.background = GradientDrawable().apply {
                        cornerRadius = dp(14).toFloat()
                        setColor(Color.parseColor(if (on) "#63C3DF" else "#FFFFFF"))
                        setStroke(dp(1), Color.parseColor(if (on) "#4FA9C4" else "#C9D6E2"))
                    }
                }
            }
        }
        for (minutes in chipMinutes) {
            val tv = TextView(this).apply {
                text = minutes.toString()
                gravity = Gravity.CENTER
                textSize = 15f
                setTypeface(android.graphics.Typeface.MONOSPACE, android.graphics.Typeface.BOLD)
                isClickable = !active
                setOnClickListener {
                    selected = minutes
                    timer.text = String.format(java.util.Locale.US, "%02d:00", minutes)
                    ring.progress = 1f
                    paintChips()
                }
            }
            chipViews.add(tv)
            chips.addView(tv, GridLayout.LayoutParams().apply {
                width = 0
                columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f)
                height = dp(44)
                setMargins(dp(2), dp(2), dp(2), dp(2))
            })
        }
        left.addView(chips)
        body.addView(left, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 0.4f))
        body.addView(right, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 0.6f))
        root.addView(body)
        timer.text = String.format(java.util.Locale.US, "%02d:00", selected)
        paintChips()

        val tick = object : Runnable {
            override fun run() {
                if (!dialog.isShowing) return
                val leftMs = focusEndAt - System.currentTimeMillis()
                if (leftMs > 0L) {
                    val sec = leftMs / 1000L
                    timer.text = String.format(java.util.Locale.US, "%02d:%02d", sec / 60, sec % 60)
                    val total = if (focusTotalMs > 0L) focusTotalMs.toFloat() else (selected * 60_000f)
                    ring.progress = (leftMs / total).coerceIn(0f, 1f)
                    status.text = "专注进行中 · 别分心哦"
                    uiHandler.postDelayed(this, 1000L)
                } else if (focusEndAt > 0L) {
                    timer.text = "00:00"
                    ring.progress = 0f
                    status.text = "完成 · 辛苦啦"
                }
            }
        }
        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.setLayout(dp(640), 0)
            if (active) {
                if (focusTotalMs <= 0L) {
                    val leftMs = (focusEndAt - System.currentTimeMillis()).coerceAtLeast(60_000L)
                    focusTotalMs = ((leftMs + 59_999L) / 60_000L) * 60_000L
                }
                tick.run()
            }
        }
        dialog.setOnDismissListener { uiHandler.removeCallbacks(tick) }
        dialog.show()

    }

    private fun startFocus(minutes: Int) {
        focusEndAt = System.currentTimeMillis() + minutes.coerceIn(1, 180) * 60_000L
        prefs.focusEndAt = focusEndAt
        scheduleFocusFinish()
        SeeleToast.makeText(this, "专注已开始", Toast.LENGTH_SHORT).show()
        showFocusPill()
        speak("这段时间交给我守着，专心工作吧。")
    }

    private fun stopFocus() {
        focusHandler.removeCallbacksAndMessages(null)
        focusEndAt = 0L
        prefs.focusEndAt = 0L
        hideFocusPill()
        SeeleToast.makeText(this, "专注已停止", Toast.LENGTH_SHORT).show()
    }

    private fun scheduleFocusFinish() {
        focusHandler.removeCallbacksAndMessages(null)
        val delay = (focusEndAt - System.currentTimeMillis()).coerceAtLeast(0L)
        focusHandler.postDelayed({ finishFocus() }, delay)
    }

    private fun finishFocus() {
        if (focusEndAt == 0L) return
        focusEndAt = 0L
        prefs.focusEndAt = 0L
        val text = "专注结束，起来活动一下，喝口水吧。"
        val event = SeeleEvent(
            id = -(System.currentTimeMillis() / 1000).toInt() - 50,
            event = "focus",
            message = text,
            receivedAt = java.text.SimpleDateFormat(
                "yyyy-MM-dd HH:mm:ss",
                java.util.Locale.getDefault()
            ).format(java.util.Date()),
            screenshotUrl = null,
            screenshotQuality = null,
            priority = "normal"
        )
        runCatching { EventRepository.add(listOf(event)) }
        runCatching { NotificationHelper.showEvent(this, event) }
        binding.tvDialog.text = text
        binding.tvDialog.visibility = View.VISIBLE
        setMood("SPEAK")
        hideFocusPill()
        runCatching {
            val content = findViewById<ViewGroup>(android.R.id.content)
            val flash = View(this).apply {
                setBackgroundColor(Color.WHITE)
                alpha = 0f
            }
            content.addView(flash, FrameLayout.LayoutParams(-1, -1))
            flash.animate().alpha(0.32f).setDuration(90).withEndAction {
                flash.animate().alpha(0f).setDuration(240).withEndAction {
                    content.removeView(flash)
                }.start()
            }.start()
        }
        runCatching {
            val tone = ToneGenerator(android.media.AudioManager.STREAM_NOTIFICATION, 70)
            tone.startTone(ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 600)
        }
        speak("辛苦啦，休息一下吧。")
    }

    private var focusPill: TextView? = null
    private var focusPillTick: Runnable? = null

    private fun showFocusPill() {
        if (focusPill != null) return
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val tv = TextView(this).apply {
            setTextColor(Color.parseColor("#9FE8FF"))
            textSize = 10.5f
            setTypeface(Typeface.create("monospace", Typeface.BOLD))
            background = GradientDrawable().apply {
                cornerRadius = dp(12).toFloat()
                setColor(Color.parseColor("#E60A101C"))
                setStroke(dp(1), Color.parseColor("#66A9C3E6"))
            }
            setPadding(dp(10), dp(6), dp(10), dp(6))
            isClickable = true
            setOnClickListener { showFocusDialog() }
        }
        val lp = FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.END).apply {
            topMargin = dp(104)
            marginEnd = dp(320)
        }
        (findViewById<ViewGroup>(android.R.id.content)).addView(tv, lp)
        focusPill = tv
        val tick = object : Runnable {
            override fun run() {
                if (focusPill == null) return
                val left = focusEndAt - System.currentTimeMillis()
                if (left > 0L) {
                    tv.text = String.format(
                        java.util.Locale.US,
                        "◔ 专注 %02d:%02d",
                        left / 60_000L,
                        (left / 1000L) % 60L
                    )
                    uiHandler.postDelayed(this, 1000L)
                } else {
                    hideFocusPill()
                }
            }
        }
        focusPillTick = tick
        tick.run()
    }

    private fun hideFocusPill() {
        focusPillTick?.let { uiHandler.removeCallbacks(it) }
        focusPillTick = null
        focusPill?.let { v ->
            runCatching { (v.parent as? ViewGroup)?.removeView(v) }
        }
        focusPill = null
    }

    /** 本地记忆面板：卡片式档案（城市/饮品/睡眠/专注 + 备注留言板），由对话自动回填。 */
    private fun showLocalMemoryDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val store = MemoryStore.get(this)
        val seenPrefs = getSharedPreferences("memory_seen", Context.MODE_PRIVATE)

        val keys = listOf("city", "drink", "sleep", "focus")
        val titles = listOf("城市", "饮品", "睡眠", "专注")
        val icons = listOf(
            R.drawable.ic_mem_pin,
            R.drawable.ic_mem_cup,
            R.drawable.ic_mem_moon,
            R.drawable.ic_mem_target
        )
        val storeKeys = mapOf(
            "city" to "city", "drink" to "drink", "sleep" to "schedule",
            "focus" to "focus", "note" to "note"
        )

        val values = HashMap<String, TextView>()
        val times = HashMap<String, TextView>()
        val backs = HashMap<String, MemoryCardDrawable>()
        val barFill = View(this)
        val barSpace = View(this)
        val barCount = TextView(this)
        var dirty = false
        var fullUnlocked = false

        fun read(key: String): String = when (key) {
            "city" -> prefs.memoryCity
            "drink" -> prefs.memoryDrink
            "sleep" -> prefs.memorySleep
            "focus" -> prefs.memoryFocus
            else -> prefs.memoryNote
        }

        fun write(key: String, value: String) {
            when (key) {
                "city" -> prefs.memoryCity = value
                "drink" -> prefs.memoryDrink = value
                "sleep" -> prefs.memorySleep = value
                "focus" -> prefs.memoryFocus = value
                else -> prefs.memoryNote = value
            }
            storeKeys[key]?.let { if (value.isNotBlank()) store.putProfile(it, value) }
            prefs.setMemTs(key, if (value.isBlank()) 0L else System.currentTimeMillis())
            dirty = true
        }

        fun renderCard(key: String) {
            val tv = values[key] ?: return
            val bg = backs[key] ?: return
            val raw = read(key).trim()
            val empty = raw.isEmpty()
            tv.text = if (empty) "等待记录…" else raw
            tv.setTextColor(ContextCompat.getColor(this@MainActivity, if (empty) R.color.muted else R.color.ink))
            tv.alpha = if (empty) 0.5f else 1f
            bg.empty = empty
            bg.invalidateSelf()
            val t = times[key]
            if (t != null) {
                val ts = prefs.memTs(key)
                if (empty || ts <= 0L) {
                    t.visibility = View.GONE
                } else {
                    t.visibility = View.VISIBLE
                    t.text = "更新 " + java.text.SimpleDateFormat("MM-dd HH:mm", java.util.Locale.CHINA)
                        .format(java.util.Date(ts))
                }
            }
        }

        fun refreshProgress() {
            val total = keys.size + 1
            val done = (keys + "note").count { read(it).isNotBlank() }
            val ratio = done.toFloat() / total
            (barFill.layoutParams as? LinearLayout.LayoutParams)?.let {
                it.weight = ratio.coerceAtLeast(0.02f)
                barFill.layoutParams = it
            }
            (barSpace.layoutParams as? LinearLayout.LayoutParams)?.let {
                it.weight = (1f - ratio).coerceAtLeast(0.02f)
                barSpace.layoutParams = it
            }
            barCount.text = "$done/$total"
            if (done == total && !fullUnlocked) {
                fullUnlocked = true
                barCount.setTextColor(ContextCompat.getColor(this@MainActivity, R.color.green))
                SeeleToast.makeText(this@MainActivity, "记忆完整 · 已解锁专属回应", Toast.LENGTH_SHORT).show()
                speak("你的事，我都记住了。")
            }
        }

        fun editField(key: String, title: String) {
            val editor = PageShell()
            val box = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(dp(16), dp(14), dp(16), dp(8))
            }
            box.addView(TextView(this).apply {
                text = title
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                textSize = 13.5f
                setTypeface(Typeface.DEFAULT_BOLD)
            })
            val input = EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
                setText(read(key))
                setHint(
                    when (key) {
                        "city" -> "住在哪座城市？"
                        "drink" -> "常喝的饮品？"
                        "sleep" -> "一般几点睡？"
                        "focus" -> "最近在忙什么？"
                        else -> "想让我记住的事…"
                    }
                )
                setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                textSize = 13f
                setBackgroundResource(R.drawable.bg_input_dark)
                setPadding(dp(10), dp(8), dp(10), dp(8))
                if (key == "note") {
                    minLines = 2
                    maxLines = 5
                    setSingleLine(false)
                } else {
                    setSingleLine(true)
                }
            }
            box.addView(input, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10) })

            val actions = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.END
            }
            actions.addView(TextView(this).apply {
                text = "取消"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 12.5f
                setPadding(dp(14), dp(10), dp(14), dp(10))
                isClickable = true
                setOnClickListener { editor.dismiss() }
            })
            actions.addView(TextView(this).apply {
                text = "保存"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ice))
                textSize = 12.5f
                setTypeface(Typeface.DEFAULT_BOLD)
                setPadding(dp(14), dp(10), dp(2), dp(10))
                isClickable = true
                setOnClickListener {
                    write(key, input.text.toString().trim())
                    renderCard(key)
                    refreshProgress()
                    editor.dismiss()
                }
            })
            box.addView(actions, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4) })

            editor.setContentView(box)
            editor.setOnShowListener {
                val dm = resources.displayMetrics
                val w = minOf(dp(330), (dm.widthPixels * 0.78f).toInt())
                editor.setLayout(w, 0)
                input.requestFocus()
                input.setSelection(input.text.length)
            }
            editor.show()

        }

        fun makeCard(key: String, title: String, iconRes: Int, wide: Boolean): LinearLayout {
            val bg = MemoryCardDrawable(this)
            backs[key] = bg
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                background = bg
                setPadding(dp(12), dp(8), dp(12), dp(8))
                minimumHeight = dp(if (wide) 70 else 62)
                isClickable = true
                isFocusable = true
            }
            val head = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            head.addView(ImageView(this).apply {
                setImageResource(iconRes)
                setColorFilter(ContextCompat.getColor(this@MainActivity, R.color.ice))
            }, LinearLayout.LayoutParams(dp(13), dp(13)))
            head.addView(TextView(this).apply {
                text = title
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.status_cyan))
                textSize = 10f
                letterSpacing = 0.08f
                setPadding(dp(6), 0, 0, 0)
            }, LinearLayout.LayoutParams(0, -2, 1f))
            head.addView(TextView(this).apply {
                text = "✎"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ice))
                textSize = 11f
                alpha = 0.5f
                setPadding(dp(8), 0, dp(1), 0)
                isClickable = true
                setOnClickListener { editField(key, title) }
            })
            card.addView(head)

            val tv = TextView(this).apply {
                textSize = if (wide) 12.5f else 14f
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                maxLines = if (wide) 4 else 2
                setLineSpacing(dp(2).toFloat(), 1.1f)
                setPadding(0, dp(7), 0, 0)
            }
            values[key] = tv
            card.addView(tv, LinearLayout.LayoutParams(-1, -2))
            val timeTv = TextView(this).apply {
                textSize = 8.5f
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                alpha = 0.8f
                setPadding(0, dp(2), 0, 0)
            }
            times[key] = timeTv
            card.addView(timeTv, LinearLayout.LayoutParams(-1, -2))
            card.setOnClickListener { editField(key, title) }
            card.setOnTouchListener { v, e ->
                when (e.actionMasked) {
                    MotionEvent.ACTION_DOWN ->
                        v.animate().scaleX(0.975f).scaleY(0.975f).setDuration(90).start()
                    MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL ->
                        v.animate().scaleX(1f).scaleY(1f).setDuration(140).start()
                }
                false
            }
            renderCard(key)
            return card
        }

        val dialog = PageShell()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(10), dp(16), dp(8))
        }
        var onCloseSave: () -> Unit = {}
        root.addView(helpHeader("本地记忆") { onCloseSave(); dialog.dismiss(); reopenDrawer() })

        val subText = "请通过语音或输入与我互动，我会自动记住你。"
        val subtitle = TextView(this).apply {
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10.5f
            setLineSpacing(dp(2).toFloat(), 1.2f)
            setPadding(0, dp(4), 0, 0)
        }
        root.addView(subtitle)
        var typed = 0
        val typer = object : Runnable {
            override fun run() {
                typed = (typed + 1).coerceAtMost(subText.length)
                subtitle.text = subText.substring(0, typed)
                if (typed < subText.length) subtitle.postDelayed(this, 32)
            }
        }

        val progressRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, dp(8), 0, 0)
        }
        progressRow.addView(TextView(this).apply {
            text = "完整度"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.status_cyan))
            textSize = 9.5f
            letterSpacing = 0.06f
        })
        val track = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundDrawable(GradientDrawable().apply {
                cornerRadius = dp(2).toFloat()
                setColor(Color.parseColor("#1A7FA8C6"))
            })
        }
        barFill.setBackgroundDrawable(
            GradientDrawable(
                GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.parseColor("#7FA8C6"), Color.parseColor("#77E3C4"))
            ).apply { cornerRadius = dp(2).toFloat() }
        )
        track.addView(barFill, LinearLayout.LayoutParams(0, -1, 1f))
        track.addView(barSpace, LinearLayout.LayoutParams(0, -1, 0.02f))
        progressRow.addView(track, LinearLayout.LayoutParams(0, dp(4), 1f).apply {
            leftMargin = dp(9)
            rightMargin = dp(9)
        })
        barCount.setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ice))
        barCount.textSize = 9.5f
        barCount.setTypeface(Typeface.DEFAULT_BOLD)
        progressRow.addView(barCount)
        root.addView(progressRow)

        val grid = GridLayout(this).apply {
            columnCount = 2
            alignmentMode = GridLayout.ALIGN_BOUNDS
        }
        fun addCell(v: View, row: Int, col: Int) {
            grid.addView(v, GridLayout.LayoutParams(
                GridLayout.spec(row, 1f),
                GridLayout.spec(col, 1f)
            ).apply {
                width = 0
                height = ViewGroup.LayoutParams.WRAP_CONTENT
                setMargins(dp(3), dp(3), dp(3), dp(3))
            })
        }
        keys.forEachIndexed { index, key ->
            addCell(makeCard(key, titles[index], icons[index], false), index / 2, index % 2)
        }
        root.addView(grid, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        root.addView(
            makeCard("note", "备注", R.drawable.ic_tool_chat, true),
            LinearLayout.LayoutParams(-1, -2).apply {
                leftMargin = dp(4)
                rightMargin = dp(4)
                topMargin = dp(2)
            }
        )

        root.addView(TextView(this).apply {
            text = "长期记忆 ${store.allFacts().size} 条 · 由对话自动补充，点卡片可改"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 9f
            alpha = 0.55f
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(0, dp(9), 0, dp(1))
        }, LinearLayout.LayoutParams(-1, -2))

        root.addView(TextView(this).apply {
            text = "清空对话记忆"
            textSize = 10.5f
            gravity = Gravity.CENTER
            setTextColor(0xFFE8798A.toInt())
            setPadding(dp(12), dp(7), dp(12), dp(7))
            isClickable = true
            setOnClickListener {
                confirmDanger(
                    "清空对话记忆",
                    "清空后希儿将忘记最近的对话上下文，但不会清除本地记忆与设置。",
                    "清空记忆"
                ) {
                    memory.clear()
                    SeeleToast.makeText(this@MainActivity, "对话记忆已清空", Toast.LENGTH_SHORT).show()
                }
            }
        }, LinearLayout.LayoutParams(-2, -2).apply {
            gravity = Gravity.CENTER_HORIZONTAL
            topMargin = dp(6)
        })

        onCloseSave = {
            if (dirty) SeeleToast.makeText(this, "本地记忆已更新", Toast.LENGTH_SHORT).show()
        }

        dialog.setContentView(GlowScrollView(this).apply {
            addView(root, ViewGroup.LayoutParams(-1, -2))
        })
        dialog.setOnShowListener {
            val dm = resources.displayMetrics
            val w = minOf(dp(640), (dm.widthPixels * 0.88f).toInt())
            dialog.setLayout(w, (dm.heightPixels * 0.88f).toInt())
        }
        dialog.setOnDismissListener { subtitle.removeCallbacks(typer) }
        dialog.show()
        subtitle.postDelayed(typer, 160)
        refreshProgress()

        subtitle.postDelayed(typer, 160)
        refreshProgress()

        keys.forEach { key ->
            val now = read(key)
            val before = seenPrefs.getString("seen_$key", "") ?: ""
            if (before.isNotBlank() && before != now && now.isNotBlank()) {
                backs[key]?.let { bg ->
                    ObjectAnimator.ofFloat(bg, "flash", 0f, 1f, 0f).apply {
                        duration = 1100
                        startDelay = 240
                        start()
                    }
                }
            }
            seenPrefs.edit().putString("seen_$key", now).apply()
        }
    }

    private fun showWeatherDialog() {
        val dialog = PageShell()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(this@MainActivity)
            setPadding(dp(18), dp(12), dp(18), dp(14))
        }

        // 返回键：胶囊底 + 细描边，避免箭头孤零零
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val back = TextView(this).apply {
            setCompoundDrawablesWithIntrinsicBounds(R.drawable.ic_back, 0, 0, 0)
            compoundDrawables.forEach { it?.setTint(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF16202C.toInt()) }
            gravity = Gravity.CENTER
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(16).toFloat()
                setColor(0x33A9C3E6)
                setStroke(dp(1), 0x66A9C3E6.toInt())
            }
            isClickable = true
            setOnClickListener { dialog.dismiss(); reopenDrawer() }
        }
        header.addView(back, LinearLayout.LayoutParams(dp(32), dp(32)))
        header.addView(TextView(this).apply {
            text = "天气"; textSize = 18f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setTextColor(Theme.ink)
            setPadding(dp(10), 0, 0, 0)
        })
        root.addView(header)

        val subtitle = TextView(this).apply {
            text = "播报天气并生成出门提示"
            textSize = 9.5f
            setTextColor(Theme.muted)
            setPadding(dp(2), dp(4), 0, dp(8))
        }
        root.addView(subtitle)
        val nowLine = TextView(this).apply {
            text = runCatching { WeatherRefresh.statusLine(this@MainActivity) }.getOrDefault("")
            textSize = 10.5f
            setTextColor(Theme.ink)
            setPadding(dp(2), 0, 0, dp(8))
        }
        root.addView(nowLine)
        runCatching {
            WeatherRefresh.refreshNow(this@MainActivity) {
                runOnUiThread { nowLine.text = WeatherRefresh.statusLine(this@MainActivity) }
            }
        }


        // 输入框 + 内嵌定位靶心
        val inputWrap = FrameLayout(this)
        val cityInput = EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(prefs.weatherCity)
            setSingleLine()
            hint = "输入城市名"
            textSize = 13f
            setTextColor(Theme.ink)
            setHintTextColor(Theme.muted)
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.inputBg)
                setStroke(dp(1), Theme.inputStroke)
            }
            setPadding(dp(12), 0, dp(44), 0)
            imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setSelection(text.length)
        }
        inputWrap.addView(cityInput, FrameLayout.LayoutParams(-1, dp(46)))

        val locate = ImageView(this).apply {
            setImageResource(R.drawable.ic_locate)
            scaleType = ImageView.ScaleType.CENTER_INSIDE
            setPadding(dp(6), dp(6), dp(6), dp(6))
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(15).toFloat()
                setColor(0x1A7FD8F0)
            }
            colorFilter = android.graphics.PorterDuffColorFilter(Theme.accent, android.graphics.PorterDuff.Mode.SRC_IN)
            isClickable = true
            contentDescription = "定位"
        }
        val lpIcon = FrameLayout.LayoutParams(dp(30), dp(30)).apply {
            gravity = Gravity.END or Gravity.CENTER_VERTICAL
            marginEnd = dp(8)
        }
        inputWrap.addView(locate, lpIcon)
        root.addView(inputWrap, LinearLayout.LayoutParams(-1, dp(46)))

        // 可选坐标：填了就按经纬度取天气，和 PC（MSN 天气）同点。
        val coordInput = EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            setText(prefs.weatherCoords)
            setSingleLine()
            hint = "可选：纬度,经度（与 PC 天气同点）"
            textSize = 11.5f
            setTextColor(Theme.ink)
            setHintTextColor(Theme.muted)
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.inputBg)
                setStroke(dp(1), Theme.inputStroke)
            }
            setPadding(dp(12), 0, dp(12), 0)
            imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
        }
        root.addView(coordInput, LinearLayout.LayoutParams(-1, dp(42)).apply { topMargin = dp(8) })

        val query = TextView(this).apply {
            text = "查询天气"
            gravity = Gravity.CENTER
            textSize = 12.5f
            setTextColor(Theme.solidInk)
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.accent)
            }
            isClickable = true
        }
        root.addView(query, LinearLayout.LayoutParams(-1, dp(42)).apply { topMargin = dp(12) })

        dialog.setContentView(root)

        val handler = android.os.Handler(android.os.Looper.getMainLooper())
        var locating = false
        fun fail(msg: String) {
            locating = false
            locate.colorFilter = android.graphics.PorterDuffColorFilter(0xFFE8798A.toInt(), android.graphics.PorterDuff.Mode.SRC_IN)
            SeeleToast.makeText(this@MainActivity, msg, Toast.LENGTH_SHORT).show()
        }
        fun applyCity(city: String) {
            locating = false
            cityInput.setText(city)
            cityInput.setSelection(cityInput.text.length)
            subtitle.text = "已定位至" + city + "，确认或修改后查询。"
            subtitle.setTextColor(0xFFB9C7E0.toInt())
            locate.colorFilter = android.graphics.PorterDuffColorFilter(Theme.accent, android.graphics.PorterDuff.Mode.SRC_IN)
            speak("已为您锁定当前坐标。")
        }
        fun locateNow() {
            if (locating) return
            val fine = ContextCompat.checkSelfPermission(this@MainActivity, android.Manifest.permission.ACCESS_FINE_LOCATION)
            val coarse = ContextCompat.checkSelfPermission(this@MainActivity, android.Manifest.permission.ACCESS_COARSE_LOCATION)
            if (fine != PackageManager.PERMISSION_GRANTED && coarse != PackageManager.PERMISSION_GRANTED) {
                weatherLocateAfterGrant = { locateNow() }
                requestPermissions(
                    arrayOf(android.Manifest.permission.ACCESS_FINE_LOCATION, android.Manifest.permission.ACCESS_COARSE_LOCATION),
                    WEATHER_LOC_RC
                )
                return
            }
            val lm = getSystemService(Context.LOCATION_SERVICE) as LocationManager
            val provider = when {
                lm.isProviderEnabled(LocationManager.NETWORK_PROVIDER) -> LocationManager.NETWORK_PROVIDER
                lm.isProviderEnabled(LocationManager.GPS_PROVIDER) -> LocationManager.GPS_PROVIDER
                else -> null
            }
            if (provider == null) {
                fail("定位未开启，请手动输入")
                return
            }
            locating = true
            val last = runCatching { lm.getLastKnownLocation(provider) }.getOrNull()
            fun finish(loc: Location) {
                scope.launch {
                    val city = Weather.reverseCity(this@MainActivity, loc.latitude, loc.longitude)
                    withContext(kotlinx.coroutines.Dispatchers.Main) {
                        if (city.isNullOrBlank()) fail("定位成功但解析城市失败，请手动输入")
                        else applyCity(city)
                    }
                }
            }
            if (last != null && System.currentTimeMillis() - last.time < 10 * 60_000L) {
                finish(last)
                return
            }
            var done = false
            val timeout = Runnable {
                if (!done) { done = true; fail("信号被干扰，请手动输入") }
            }
            handler.postDelayed(timeout, 3000L)
            val listener = object : LocationListener {
                override fun onLocationChanged(l: Location) {
                    if (done) return
                    done = true
                    handler.removeCallbacks(timeout)
                    runCatching { lm.removeUpdates(this) }
                    finish(l)
                }
                override fun onStatusChanged(provider: String?, status: Int, extras: android.os.Bundle?) {}
                override fun onProviderEnabled(provider: String) {}
                override fun onProviderDisabled(provider: String) {}
            }
            val ok = runCatching {
                lm.requestLocationUpdates(provider, 0L, 0f, listener, android.os.Looper.getMainLooper())
            }.isSuccess
            if (!ok && !done) {
                done = true
                handler.removeCallbacks(timeout)
                fail("无法定位，请手动输入")
            }
        }

        locate.setOnClickListener { locateNow() }
        query.setOnClickListener {
            val city = cityInput.text.toString().trim()
            if (city.isBlank()) {
                SeeleToast.makeText(this@MainActivity, "请先填写城市", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            prefs.weatherCity = city
            prefs.weatherCoords = coordInput.text.toString().trim()
            dialog.dismiss()
            fetchWeatherAndSpeak(city)
        }

        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
            dialog.window?.setDimAmount(0.6f)
            dialog.window?.setLayout(dp(440), ViewGroup.LayoutParams.WRAP_CONTENT)
            // 打开时静默定位（仅已授权时，不弹框）
            if (ContextCompat.checkSelfPermission(this, android.Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
                ContextCompat.checkSelfPermission(this, android.Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED
            ) {
                locateNow()
            }
        }
        dialog.setOnDismissListener { handler.removeCallbacksAndMessages(null) }
        dialog.show()
        fitTheme(dialog.window)
    }

    private fun fetchWeatherAndSpeak(city: String) {
        scope.launch {
            val result = Weather.fetch(city)
            val text = result.fold(
                onSuccess = { report ->
                    prefs.weatherCity = city.trim().ifBlank { prefs.weatherCity }
                    WeatherRefresh.refreshNow(this@MainActivity) {
                        runOnUiThread {
                            // HUD 只留「天气 + 温度」：地点已在天气弹窗里，长串会把 HUD 推到角色身上。
        val hudWxRaw = prefs.weatherSummary.ifBlank { prefs.weatherCity }
        val hudWx = hudWxRaw.removePrefix(prefs.weatherCity).trim().ifBlank { hudWxRaw }
        binding.tvWeatherStatus?.text = hudWx
                        }
                    }
                    Weather.speech(report)
                },
                onFailure = { "请求失败" }
            )
            binding.tvDialog.text = text
            binding.tvDialog.visibility = View.VISIBLE
            setMood("SPEAK")
            // 天气结果只显示文字
        }
    }

    private fun showReminderList() {
        val dlg = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(20), dp(12), dp(20), dp(14))
        root.addView(helpHeader("提醒") { dlg.dismiss(); reopenDrawer() })
        val items = ReminderCenter.list(this)
        root.addView(TextView(this).apply {
            text = "待提醒 " + items.size + " 条"
            setTextColor(if (Theme.dark) 0xFF8FA3BF.toInt() else 0xFF52627A.toInt())
            textSize = 10.5f
            setPadding(0, dp(8), 0, dp(6))
        })
        if (items.isEmpty()) {
            root.addView(TextView(this).apply {
                text = "还没有待提醒。"
                setTextColor(if (Theme.dark) 0xFFF3F7FF.toInt() else 0xFF16202C.toInt())
                textSize = 12f
                setPadding(0, dp(12), 0, dp(14))
            })
        } else {
            val list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            items.forEach { item ->
                val row = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = Gravity.CENTER_VERTICAL
                    background = GradientDrawable().apply {
                        cornerRadius = dp(10).toFloat()
                        if (Theme.dark) {
                            setColor(0xFF121C2E.toInt()); setStroke(dp(1), 0xFF22304A.toInt())
                        } else {
                            setColor(0xFFFFFFFF.toInt()); setStroke(dp(1), 0xFFB7C7D6.toInt())
                        }
                    }
                    setPadding(dp(12), dp(8), dp(10), dp(8))
                }
                row.addView(TextView(this).apply {
                    text = ReminderCenter.format(item.at) + "  " + item.text
                    setTextColor(if (Theme.dark) 0xFFF3F7FF.toInt() else 0xFF16202C.toInt())
                    textSize = 11.5f
                }, LinearLayout.LayoutParams(0, -2, 1f))
                row.addView(TextView(this).apply {
                    text = "完成"
                    setTextColor(if (Theme.dark) 0xFF9FD8F5.toInt() else 0xFF2C7A96.toInt())
                    textSize = 10.5f
                    isClickable = true
                    setPadding(dp(8), dp(4), dp(8), dp(4))
                    setOnClickListener {
                        ReminderCenter.remove(this@MainActivity, item.id)
                        dlg.dismiss(); updateStatus(); showReminderList()
                    }
                }, LinearLayout.LayoutParams(dp(52), -2).apply { marginEnd = dp(4) })
                row.addView(TextView(this).apply {
                    text = "删除"
                    setTextColor(ContextCompat.getColor(this@MainActivity, R.color.rose))
                    textSize = 10.5f
                    isClickable = true
                    setPadding(dp(8), dp(4), dp(8), dp(4))
                    setOnClickListener {
                        ReminderCenter.remove(this@MainActivity, item.id)
                        dlg.dismiss(); updateStatus(); showReminderList()
                    }
                }, LinearLayout.LayoutParams(dp(52), -2))
                list.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8) })
            }
            root.addView(list)
        }
        val add = Button(this)
        add.text = "新建提醒"
        add.textSize = 13f
        add.setTextColor(if (Theme.dark) ContextCompat.getColor(this, R.color.gold) else Theme.solidInk)
        if (Theme.dark) add.setBackgroundResource(themedBg(R.drawable.bg_button))
        else add.background = GradientDrawable().apply {
            cornerRadius = dp(12).toFloat(); setColor(Theme.accent); setStroke(dp(1), Theme.accent)
        }
        add.setOnClickListener { dlg.dismiss(); showReminderDialog() }
        root.addView(add, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(12) })
        dlg.setContentView(root)
        dlg.setOnShowListener { dlg.setLayout(dp(480), 0) }
        dlg.show()
    }

    private fun showReminderDialog() {
        val dialog = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(20), dp(12), dp(20), dp(14))
        root.addView(helpHeader("提醒") { dialog.dismiss(); reopenDrawer() })
        root.addView(TextView(this).apply {
            text = "多少分钟后"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10.5f
            setPadding(0, dp(8), 0, 0)
        })
        val minuteInput = EditText(this)
        minuteInput.inputType = InputType.TYPE_CLASS_NUMBER
        minuteInput.setText("10")
        minuteInput.setTextColor(ContextCompat.getColor(this, R.color.ink))
        minuteInput.setHintTextColor(ContextCompat.getColor(this, R.color.muted))
        minuteInput.setBackgroundResource(themedBg(R.drawable.bg_row))
        minuteInput.setPadding(dp(10), dp(4), dp(10), dp(4))
        minuteInput.setSelection(minuteInput.text.length)
        root.addView(minuteInput, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(4) })
        root.addView(TextView(this).apply {
            text = "提醒内容"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10.5f
            setPadding(0, dp(10), 0, 0)
        })
        val textInput = EditText(this)
        textInput.hint = "提醒内容"
        textInput.setTextColor(ContextCompat.getColor(this, R.color.ink))
        textInput.setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
        textInput.setBackgroundResource(themedBg(R.drawable.bg_row))
        textInput.setPadding(dp(10), dp(4), dp(10), dp(4))
        root.addView(textInput, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(4) })
        val create = Button(this)
        create.text = "创建提醒"
        create.setTextColor(if (Theme.dark) ContextCompat.getColor(this, R.color.gold) else Theme.solidInk)
        if (Theme.dark) create.setBackgroundResource(themedBg(R.drawable.bg_button))
        else create.background = GradientDrawable().apply {
            cornerRadius = dp(12).toFloat()
            setColor(Theme.accent); setStroke(dp(1), Theme.accent)
        }
        create.textSize = 13f
        root.addView(create, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(12) })
        dialog.setContentView(root)
        create.setOnClickListener {
            val minutes = minuteInput.text.toString().toIntOrNull()?.coerceIn(1, 24 * 60) ?: 10
            val what = textInput.text.toString().trim().ifBlank { "提醒" }
            val at = System.currentTimeMillis() + minutes * 60_000L
            ReminderCenter.add(this, at, what)
            val reply = "好，已记下。"
            binding.tvDialog.text = reply
            binding.tvDialog.visibility = View.VISIBLE
            setMood("SPEAK")
            // 提醒确认只显示文字
            dialog.dismiss()
        }
        dialog.setOnShowListener {
            // 与工具箱/本地记忆等二级页统一：overlay 铺满，底板由 PageShell 补。
            dialog.setLayout(dp(460), 0)
        }
        dialog.show()
    }

    private fun eventAnnouncement(event: SeeleEvent): String {
        val s = "${event.event} ${event.message}".lowercase()
        return when {
            event.event.startsWith("device.") -> event.message
            event.event == "reminder" -> event.message
            (s.contains("米游社") || s.contains("mihoyo")) &&
                (s.contains("失效") || s.contains("登录")) ->
                "通行证掉线了，去设置里重新扫一次吧。"
            (s.contains("树脂") || s.contains("resin")) &&
                (s.contains("满") || s.contains("160") || s.contains("溢出")) ->
                "体力溢出来啦，快去清一下吧。"
            s.contains("委托") && (s.contains("完成") || s.contains("done")) ->
                "委托清完啦，辛苦你了。"
            s.contains("派遣") || s.contains("expedition") ->
                "派遣回来了，记得重新派一趟。"
            event.priority == "high" ->
                "这里出了点问题，先停一下好吗？"
            s.contains("reward") || s.contains("end") ->
                "完成了，辛苦了。"
            else ->
                lineFor("有新的动静。", "有新的动静呢～")
        }
    }

    // ---------------- 通知动作（悬浮窗 / 震动 / 蓝光 / 冒汗） ----------------

    private var flashView: View? = null
    private val notifyHandler = android.os.Handler(android.os.Looper.getMainLooper())

    private var overlayLayer: android.widget.FrameLayout? = null

    private fun overlayHost(): android.widget.FrameLayout? {
        overlayLayer?.let { return it }
        // 回退方案挂 decorView 而不是 binding.root，避免被后加的探出面板盖住。
        val root = (window?.decorView as? android.view.ViewGroup) ?: (binding.root as android.view.ViewGroup)
        val layer = android.widget.FrameLayout(this).apply {
            isClickable = false
            isFocusable = false
            clipChildren = false
            layoutParams = android.widget.FrameLayout.LayoutParams(-1, -1)
        }
        root.addView(layer)
        overlayLayer = layer
        return layer
    }

    private fun flashBlue() {
        val root = overlayHost() ?: return
        flashView?.let { runCatching { root.removeView(it) } }
        val v = View(this).apply { setBackgroundColor(0x5533A8FF) }
        root.addView(v, android.widget.FrameLayout.LayoutParams(-1, -1))
        flashView = v
        v.animate().alpha(0f).setDuration(620).withEndAction {
            runCatching { root.removeView(v) }
            if (flashView === v) flashView = null
        }.start()
    }

    private fun vibrateShort(ms: Long) {
        runCatching {
            val vibrator = getSystemService(Context.VIBRATOR_SERVICE) as android.os.Vibrator
            if (android.os.Build.VERSION.SDK_INT >= 26) {
                vibrator.vibrate(
                    android.os.VibrationEffect.createOneShot(ms, android.os.VibrationEffect.DEFAULT_AMPLITUDE)
                )
            } else {
                @Suppress("DEPRECATION")
                vibrator.vibrate(ms)
            }
        }
    }

    private fun showSweat() {
        val root = overlayHost() ?: return
        val tv = TextView(this).apply {
            text = "💦"
            textSize = 30f
        }
        val lp = android.widget.FrameLayout.LayoutParams(-2, -2).apply {
            gravity = android.view.Gravity.TOP or android.view.Gravity.END
            topMargin = dp(108)
            marginEnd = dp(96)
        }
        root.addView(tv, lp)
        tv.alpha = 0f
        tv.translationY = -dp(8).toFloat()
        tv.animate().alpha(1f).translationY(0f).setDuration(160).start()
        notifyHandler.postDelayed({
            tv.animate().alpha(0f).translationY(-dp(6).toFloat()).setDuration(260).withEndAction {
                runCatching { root.removeView(tv) }
            }.start()
        }, 1800L)
    }

    private fun lightOnly(text: String) {
        val now = System.currentTimeMillis()
        if (now - qingDengAt < 300) return
        qingDengAt = now
        if (uiState == "STANDBY") {
            transient(text.replaceFirst("事件：", ""), 3000L)
            setMood("WAVE")
            scheduleStandby(3500L)
        }
    }

    /** 屏幕底部的瞬时提示胶囊：几秒后自动淡出，不再常驻左上角。 */
    private var transientView: TextView? = null

    private fun transient(text: String, ms: Long = 2600L) {
        val root = (binding.root as? ViewGroup) ?: return
        transientView?.let { old -> root.removeView(old) }
        val tv = TextView(this).apply {
            this.text = text
            textSize = 11.5f
            setTextColor(Theme.ink)
            setPadding(dp(14), dp(8), dp(14), dp(8))
            maxLines = 2
            gravity = Gravity.CENTER
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(12).toFloat()
                setColor(Theme.cardBg)
                setStroke(dp(2), Theme.accent or 0xCC000000.toInt())
            }
            alpha = 0f
        }
        val lp = FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.WRAP_CONTENT,
            FrameLayout.LayoutParams.WRAP_CONTENT
        ).apply {
            gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
            bottomMargin = dp(26)
            marginStart = dp(24)
            marginEnd = dp(24)
        }
        root.addView(tv, lp)
        transientView = tv
        tv.animate().alpha(1f).setDuration(160).start()
        uiHandler.postDelayed({
            if (transientView === tv) {
                tv.animate().alpha(0f).setDuration(240).withEndAction {
                    runCatching { root.removeView(tv) }
                    if (transientView === tv) transientView = null
                }.start()
            }
        }, ms)
    }

    private fun enqueueAnnounce(text: String) {
        if (announceQueue.size >= 5) return
        if (announceQueue.contains(text)) return
        announceQueue.addLast(text)
    }
    private var lastDeepNight = 0L

    private val deepNightSeele = listOf(
        "……还没睡吗？我陪着你。",
        "夜这么深了，别熬太久，我会担心。",
        "把手机放下吧，闭上眼睛，我在这里。",
        "今天辛苦了……晚安，做个好梦。",
        "如果睡不着，就听我说一会儿话。",
        "凌晨的风很凉，记得盖好被子。"
    )

    private val deepNightElysia = listOf(
        "还没睡吗？那就再陪我一会儿。",
        "深夜的爱莉希雅，只属于你哦♪",
        "别熬夜啦，不然明天会没精神的♪",
        "晚安……愿你梦里有花海♪",
        "睡不着的话，数一数星星吧♪",
        "凌晨了，把烦恼都交给夜色吧♪"
    )

    private fun deepNightLines(): List<String> =
        if (SpineSkins.currentCharacter(prefs) == "elysia") deepNightElysia else deepNightSeele

    private fun affectionLevel(): Int {
        val sp = getSharedPreferences("toolbox", MODE_PRIVATE)
        val a = sp.getInt("affection_" + SpineSkins.currentCharacter(prefs), 0)
        return (a / 10).coerceAtMost(9)
    }

    private fun maybeDeepNightSay() {
        if (!prefs.nightVoice || prefs.dnd || VoiceCenter.dnd) return
        val hour = java.util.Calendar.getInstance().get(java.util.Calendar.HOUR_OF_DAY)
        if (hour >= 6 && hour < 23) return
        val now = System.currentTimeMillis()
        if (now - lastDeepNight < 40L * 60 * 1000) return
        val lv = affectionLevel()
        if (lv <= 0) return
        val lines = deepNightLines()
        val unlocked = lines.take(lv.coerceAtMost(lines.size))
        if (unlocked.isEmpty()) return
        val line = unlocked.random()
        lastDeepNight = now
        android.util.Log.i("seele-diag", "deepnight lv=" + lv + " say=" + line.take(12))
        runOnUiThread { setMood("deepnight") }
        speak(line)
    }

    private fun speak(text: String) {
        if (prefs.dnd || VoiceCenter.dnd) { lightOnly(text); return }
        if (recording || uiState == "LISTENING" || VoiceCenter.theaterActive) {
            enqueueAnnounce(text)
            lightOnly(text)
            return
        }
        val seq = ++speechSeq
        WakeBus.muted = false
        WakeBus.bargeIn = true
        WakeBus.speakStartAt = System.currentTimeMillis()
        WakeBus.quiet = true
        val character = voicePackCharacter()
        runOnUiThread {
            binding.tvMode?.text = "${assistantName()}说话中…"
            setSpeakingOnly(true)
        }

        val played = StandbyVoiceBank.playText(
            this,
            character,
            text,
            onMood = { mood -> runOnUiThread { setMood(mood) } },
            onDone = { runOnUiThread { finishSpeech(seq) } }
        )
        if (played) return

        // 只用角色语音包，不再回退系统 TTS：缺录音就只显示文字并留诊断日志。
        DiagLog.log("voice", "pack missing char=$character text=${text.take(30)}")
        finishSpeech(seq)
    }

    private val proactiveHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val proactiveRunnable = Runnable { maybeProactive() }
    private var proactiveArmed = false
    private var lastProactiveLine: String? = null

    private fun armProactive() {
        proactiveHandler.removeCallbacks(proactiveRunnable)
        if (!prefs.proactiveCompanion) return
        proactiveHandler.postDelayed(proactiveRunnable, ((5 + (0..2).random()) * 60 * 1000L))
        proactiveArmed = true
    }

    private fun maybeProactive() {
        if (!prefs.proactiveCompanion) return
        if (kioskOn || prefs.dnd || VoiceCenter.dnd || prefs.petMode || recording ||
            uiState != "STANDBY" || !::spine.isInitialized
        ) {
            proactiveHandler.postDelayed(proactiveRunnable, (3 * 60 * 1000L))
            return
        }
        val lines = when (voicePackCharacter()) {
            "elysia" -> listOf("想和你多说说话。", "今天也陪我一会儿吧，好不好？", "我在听，慢慢说就好。", "刚才安静的时候，我在想你会不会来。")
            else -> listOf("我在。", "要不要歇一会儿？", "安静一会儿，也很好。", "刚才没出声，是在忙吗？")
        }
        val pool = lines.filter { it != lastProactiveLine }.ifEmpty { lines }
        val line = pool.random()
        lastProactiveLine = line
        setMood("HAPPY")
        speak(line)
        proactiveHandler.postDelayed(proactiveRunnable, ((14 + (0..12).random()) * 60 * 1000L))
    }

    private fun finishSpeech(seq: Int) {
        if (seq != speechSeq) return
        setSpeakingOnly(false)
        if (currentMood == "SPEAK") setMood("IDLE")
        if (uiState == "STANDBY") binding.tvMode?.text = "轻触唤醒"
        WakeBus.muted = false
        WakeBus.bargeIn = false
        WakeBus.quiet = false
        restartWakeIfNeeded()
        if (uiState == "LISTENING" && listenAfterSpeech) {
            listenAfterSpeech = false
            binding.tvMode?.text = ""
            if (conversationActive) {
                uiHandler.postDelayed({
                    if (!isFinishing && !isDestroyed && conversationActive &&
                        uiState == "LISTENING" && !recording
                    ) {
                        startListening()
                    }
                }, 260L)
            } else {
                startListening()
            }
        } else if (uiState == "LISTENING") {
            scheduleStandby(3500L)
        }
    }

    private fun prepareConversationReply() {
        if (!conversationActive) {
            listenAfterSpeech = false
            return
        }
        conversationTurns++
        Log.d("SeeleAgest", "conversation reply turns=$conversationTurns")
        if (conversationTurns >= MAX_CONVERSATION_TURNS) {
            conversationActive = false
            listenAfterSpeech = false
            binding.tvMode?.text = "对话结束 · 需要再叫我"
        } else {
            listenAfterSpeech = true
        }
    }

    /**
     * 问答只显示文字：不调用 TTS，但连续对话仍要自动续听。
     */
    private fun continueConversationAfterText() {
        if (conversationActive && listenAfterSpeech) {
            listenAfterSpeech = false
            binding.tvMode?.text = ""
            uiHandler.postDelayed({
                if (!isFinishing && !isDestroyed && conversationActive &&
                    uiState == "LISTENING" && !recording
                ) {
                    startListening()
                }
            }, 260L)
        } else if (uiState == "LISTENING") {
            scheduleStandby(3500L)
        }
    }

    private fun handleEmptyConversationTurn() {
        conversationEmptyTurns++
        Log.d("SeeleAgest", "conversation empty=$conversationEmptyTurns")
        listenAfterSpeech = false
        if (conversationEmptyTurns >= 2) {
            conversationActive = false
            transient("没有听到声音，已结束。", 2400L)
            binding.tvMode?.text = "对话结束 · 需要再叫我"
            scheduleStandby(1200L)
        } else {
            binding.tvMode?.text = "没听到声音 · 再听一次"
            uiHandler.postDelayed({
                if (!isFinishing && !isDestroyed && conversationActive &&
                    uiState == "LISTENING" && !recording
                ) {
                    startListening()
                }
            }, 500L)
        }
    }

    private fun isConversationExit(text: String): Boolean {
        val t = text.trim().trimEnd('。', '！', '!', '？', '?')
        if (t.length > 10) return false
        return listOf("结束", "再见", "拜拜", "不用了", "没事了", "先这样", "退出")
            .any { t == it || t.endsWith(it) }
    }

    private fun maybeRequestBatteryOptimization() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        val pm = getSystemService(PowerManager::class.java) ?: return
        if (pm.isIgnoringBatteryOptimizations(packageName)) return
        if (prefs.batteryOptAsked) return
        prefs.batteryOptAsked = true
        val dialog = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(20), dp(12), dp(20), dp(14))
        root.addView(helpHeader("让希儿一直在线") { dialog.dismiss(); reopenDrawer() })
        root.addView(
            helpBody(
                "电脑关机或手机待机时，华为可能冻结后台。允许忽略电池优化后，" +
                    "24 小时守护和自动重连会更稳。"
            ),
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) }
        )
        val allow = Button(this)
        allow.text = "去允许忽略电池优化"
        allow.setTextColor(ContextCompat.getColor(this, R.color.gold))
        allow.setBackgroundResource(themedBg(R.drawable.bg_button))
        allow.textSize = 13f
        root.addView(allow, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(12) })
        dialog.setContentView(root)
        allow.setOnClickListener {
            dialog.dismiss()
            runCatching {
                startActivity(
                    Intent(
                        Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,
                        Uri.parse("package:$packageName")
                    )
                )
            }
        }
        dialog.setOnShowListener {
            // 与工具箱/本地记忆等二级页统一：透明窗口 + 同一块全息毛玻璃底板。
            dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
            dialog.window?.setDimAmount(0.5f)
            dialog.window?.setLayout(dp(480), ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
        fitTheme(dialog.window)
    }

    fun openConnectionSettings() {
        showSettings()
    }

    /** 逐级尝试华为电池入口；不可达时回退「应用信息」页。 */
    private fun openBatteryOptimization(): Boolean {
        val targets = listOf(
            android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                android.net.Uri.parse("package:$packageName")),
            android.content.Intent().setComponent(
                android.content.ComponentName("com.huawei.systemmanager", "com.huawei.systemmanager.power.ui.DetailOfSoftConsumptionActivity")
            ).putExtra("package", packageName),
            android.content.Intent("huawei.intent.action.POWER_MANAGER").setPackage("com.huawei.systemmanager"),
            android.content.Intent(android.provider.Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,
                android.net.Uri.parse("package:$packageName"))
        )
        for (i in targets) {
            if (runCatching { startActivity(i) }.isSuccess) return true
        }
        return false
    }

    /** 部分 ROM（EMUI）只更新 AppOps 或只更新 canDrawOverlays，二者取或避免误报。 */
    private fun overlayGranted(): Boolean {
        val canDraw = android.provider.Settings.canDrawOverlays(this)
        val am = getSystemService(Context.APP_OPS_SERVICE) as android.app.AppOpsManager
        val mode = if (android.os.Build.VERSION.SDK_INT >= 29) {
            am.unsafeCheckOpNoThrow("android:system_alert_window", android.os.Process.myUid(), packageName)
        } else {
            am.checkOpNoThrow("android:system_alert_window", android.os.Process.myUid(), packageName)
        }
        val appOpOk = mode == android.app.AppOpsManager.MODE_ALLOWED
        return canDraw || appOpOk
    }


    /**
     * 二级页统一壳：模拟旧 seeleDialog() 的最小用法（setContentView/show/dismiss/setLayout），
     * 内部改成 Activity 内 overlay，避免 Dialog 窗口在横屏挖孔列留黑边。
     */
    private inner class PageShell {
        private var content: View? = null
        private var onShow: (() -> Unit)? = null
        private var onDismiss: (() -> Unit)? = null
        private var widthPx = 0
        private var heightPx = 0
        private var overlay: ToolboxUi.PageOverlay? = null

        /** 旧代码里的 window?.xxx 一律空转；真正尺寸由 setLayout 记录。 */
        val window: android.view.Window? get() = null
        val isShowing: Boolean get() = overlay?.isShowing == true

        fun setContentView(v: View) { content = v }
        fun setOnShowListener(l: () -> Unit) { onShow = l }
        fun setOnDismissListener(l: () -> Unit) { onDismiss = l }
        fun setLayout(w: Int, h: Int) { widthPx = w; heightPx = h }

        fun show() {
            val root = content ?: return
            // 旧 Dialog 依赖窗口底色；改 overlay 后必须自己给面板加毛玻璃底。
            if (root.background == null) root.background = HoloMemoryPanelDrawable(this@MainActivity)
            onShow?.invoke()
            val dm = resources.displayMetrics
            val w = widthPx.takeIf { it > 0 } ?: (dm.widthPixels * 0.86f).toInt()
            val wantH = heightPx.takeIf { it > 0 }
            val o = ToolboxUi.PageOverlay(this@MainActivity, root)
            o.onLayout = {
                root.measure(
                    View.MeasureSpec.makeMeasureSpec(w, View.MeasureSpec.EXACTLY),
                    View.MeasureSpec.makeMeasureSpec((dm.heightPixels * 0.92f).toInt(), View.MeasureSpec.AT_MOST)
                )
                val ph = wantH ?: minOf(root.measuredHeight, (dm.heightPixels * 0.92f).toInt())
                o.setPanelSize(w, ph, Gravity.CENTER)
            }
            o.setOnDismissListener { overlay = null; onDismiss?.invoke() }
            o.show()
            overlay = o
        }

        fun dismiss() { overlay?.dismiss(); overlay = null }
    }


    /** 统一对话框窗口：show() 前就把窗口底板设透明，避免首帧用主题深色底导致「打开瞬间闪黑边」。 */
    /** 横屏 IME 的“全屏提取输入”会按挖孔安全区留一条空白，这里统一关掉该模式。 */
    fun disableImeExtract(root: View) {
        when (root) {
            is android.widget.EditText ->
                root.imeOptions = root.imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI
            is ViewGroup -> for (i in 0 until root.childCount) disableImeExtract(root.getChildAt(i))
        }
    }
    private fun seeleDialog(): Dialog = Dialog(this).apply {
        window?.setBackgroundDrawableResource(android.R.color.transparent)
    }

    private fun fitTheme(win: android.view.Window?) {
        win ?: return
        if (win !== window) {
            win.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
            win.decorView.post { disableImeExtract(win.decorView) }
            win.decorView.setPadding(0, 0, 0, 0)
            // 2 = SHORT_EDGES：Nova 3e 横屏挖孔在左侧，用 1(NEVER) 会让对话框整窗右移，边缘露出黑条。
            runCatching { win.attributes.layoutInDisplayCutoutMode = android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES }
            runCatching {
                win.addFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN)
                win.decorView.systemUiVisibility = (
                    android.view.View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
                    android.view.View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
                    android.view.View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
                    android.view.View.SYSTEM_UI_FLAG_FULLSCREEN or
                    android.view.View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
                    android.view.View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                    )
            }
        }
        fitTheme(win.decorView)
    }

    private fun fitTheme(root: android.view.View?) {
        if (Theme.dark || root == null) return
        fun walk(v: android.view.View?) {
            v ?: return
            if (v is TextView) {
                when (v.currentTextColor) {
                    0xFFF3F7FF.toInt(), 0xFFFFFFFF.toInt(), 0xFFE6F7FF.toInt() -> v.setTextColor(Theme.ink)
                    0xFF8FA3BF.toInt(), 0xFF8795B0.toInt(), 0xFF5B6B82.toInt() -> v.setTextColor(Theme.muted)
                    0xFFCBD6E5.toInt() -> v.setTextColor(Theme.body)
                    0xFF7FD8F0.toInt(), 0xFFA9C3E6.toInt(), 0xFF9CCBFF.toInt(), 0xFF8FD0E8.toInt() -> v.setTextColor(Theme.accent)
                }
            } else if (v is ImageView) {
                if (v.drawable !is android.graphics.drawable.BitmapDrawable) {
                    v.colorFilter = android.graphics.PorterDuffColorFilter(Theme.ink, android.graphics.PorterDuff.Mode.SRC_IN)
                }
            }
            if (v is ViewGroup) for (i in 0 until v.childCount) walk(v.getChildAt(i))
        }
        walk(root)
    }

    private fun themedBg(id: Int): Int = if (Theme.dark) id else when (id) {
        R.drawable.bg_button -> R.drawable.bg_button_light
        R.drawable.bg_row -> R.drawable.bg_row_light
        R.drawable.bg_dialog -> R.drawable.bg_dialog_light
        else -> id
    }

    private fun fillSsidInto(edit: EditText) {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(
                arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
                1004
            )
            SeeleToast.makeText(this, "请先授权定位权限", Toast.LENGTH_SHORT).show()
            return
        }
        val ssid = WifiInfo.currentSsid(this)
        if (ssid == null) {
            SeeleToast.makeText(this, "读取不到 SSID：请开启定位并允许权限", Toast.LENGTH_SHORT).show()
        } else {
            edit.setText(ssid)
            SeeleToast.makeText(this, "已填入当前 Wi-Fi", Toast.LENGTH_SHORT).show()
        }
    }

    private fun showSettings() {
        if (settingsOverlay != null) return
        menuOverlay?.let { (binding.root as ViewGroup).removeView(it) }
        menuOverlay = null
        val density = resources.displayMetrics.density
        val screenW = resources.displayMetrics.widthPixels
        val screenH = resources.displayMetrics.heightPixels
        fun dp(v: Int) = (v * density).toInt()

        val overlay = FrameLayout(this).apply {
            isClickable = true
            setOnClickListener { dismissSettings() }
        }
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(this@MainActivity)
            setPadding(dp(18), dp(14), dp(18), dp(12))
            isClickable = true
        }

        fun inputBg(): android.graphics.drawable.Drawable {
            val normal = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(8).toFloat(); setColor(Theme.inputBg); setStroke(dp(1), Theme.inputStroke)
            }
            val focused = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(8).toFloat(); setColor(Theme.inputBg); setStroke(dp(1), Theme.accent)
            }
            return android.graphics.drawable.StateListDrawable().apply {
                addState(intArrayOf(android.R.attr.state_focused), focused)
                addState(intArrayOf(), normal)
            }
        }
        fun solidBg(): android.graphics.drawable.Drawable = android.graphics.drawable.GradientDrawable().apply {
            cornerRadius = dp(10).toFloat(); setColor(Theme.accent)
        }
        fun ghostBg(): android.graphics.drawable.Drawable = android.graphics.drawable.GradientDrawable().apply {
            cornerRadius = dp(10).toFloat(); setColor(if (Theme.dark) 0xFF121C2B.toInt() else 0xFFF2F6FB.toInt()); setStroke(dp(1), if (Theme.dark) 0xFF5A7FD8F0.toInt() else 0xFF2C7A96.toInt())
        }
        fun dangerBg(): android.graphics.drawable.Drawable = android.graphics.drawable.GradientDrawable().apply {
            cornerRadius = dp(10).toFloat(); setColor(if (Theme.dark) 0xFF1A0E12.toInt() else 0xFFFFF1F3.toInt()); setStroke(dp(1), if (Theme.dark) 0xFFB34D5A.toInt() else 0xFFD0566A.toInt())
        }
        var markDirty: (() -> Unit)? = null
        fun input(hintV: String, value: String): EditText = EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            this.hint = hintV
            setText(value)
            textSize = 12f
            setTextColor(Theme.ink)
            setHintTextColor(Theme.muted)
            background = inputBg()
            setPadding(dp(10), dp(8), dp(10), dp(8))
            setSingleLine(true)
            addTextChangedListener(object : android.text.TextWatcher {
                override fun beforeTextChanged(c: CharSequence?, a: Int, b: Int, d: Int) {}
                override fun onTextChanged(c: CharSequence?, a: Int, b: Int, d: Int) { markDirty?.invoke() }
                override fun afterTextChanged(e: android.text.Editable?) {}
            })
        }
        fun action(textV: String, solid: Boolean, onClick: () -> Unit): TextView = TextView(this).apply {
            this.text = textV
            textSize = 11.5f
            gravity = Gravity.CENTER
            setTextColor(if (solid) Theme.solidInk else Theme.accentSoft)
            background = if (solid) solidBg() else ghostBg()
            isClickable = true
            setOnClickListener { onClick() }
            setPadding(dp(12), dp(8), dp(12), dp(8))
        }
        fun twoCol(items: List<View>): LinearLayout {
            val g = LinearLayout(this)
            g.orientation = LinearLayout.VERTICAL
            var row: LinearLayout? = null
            items.forEachIndexed { i, view ->
                if (i % 2 == 0) {
                    row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
                    // 行与行之间留缝，否则上下的圆角描边会贴在一起、看起来像重影。
                    val rowLp = LinearLayout.LayoutParams(-1, -2)
                    if (i > 0) rowLp.topMargin = dp(6)
                    g.addView(row, rowLp)
                }
                val lp = LinearLayout.LayoutParams(0, -2, 1f)
                if (i % 2 == 1) lp.marginStart = dp(6)
                view.layoutParams = lp
                row!!.addView(view)
            }
            return g
        }
        fun actionDanger(textV: String, onClick: () -> Unit): TextView = TextView(this).apply {
            this.text = textV
            textSize = 11.5f
            gravity = Gravity.CENTER
            setTextColor(0xFFE8798A.toInt())
            background = dangerBg()
            isClickable = true
            setOnClickListener { onClick() }
            setPadding(dp(12), dp(8), dp(12), dp(8))
        }
        fun section(titleV: String): TextView = TextView(this).apply {
            this.text = titleV
            textSize = 10f
            setTextColor(Theme.accent)
            setPadding(dp(2), dp(2), 0, dp(2))
        }
        fun rowBlock(label: String, value: String): LinearLayout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(TextView(this@MainActivity).apply {
                text = label; textSize = 9f; setTextColor(Theme.muted)
            })
            addView(TextView(this@MainActivity).apply {
                text = value.ifBlank { "—" }; textSize = 13f; setTextColor(Theme.ink)
            })
            setPadding(dp(2), dp(0), dp(2), dp(0))
        }

        val refreshHolder = arrayOfNulls<() -> Unit>(1)
        val edits = HashMap<String, EditText>()
        var dirtyReady = false
        val mihoyoUid = rowBlock("米游社 UID", prefs.mihoyoUid)
        val mihoyoServer = rowBlock("区服", prefs.mihoyoServer)

        fun accountPage(): View {
            val v = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            v.addView(TextView(this).apply {
                text = "扫码一次即可绑定；UID 与区服为只读展示。"; textSize = 9.5f; setTextColor(Theme.muted)
                setPadding(0, dp(2), 0, dp(8))
            })
            val blocks = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            fun accountCard(labelV: String, valueV: String, highlight: Boolean, emptyHint: String): LinearLayout =
                LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    gravity = Gravity.CENTER_VERTICAL
                    background = android.graphics.drawable.GradientDrawable().apply {
                        cornerRadius = dp(12).toFloat(); setColor(Theme.cardBg); setStroke(dp(1), Theme.cardStroke)
                    }
                    setPadding(dp(14), dp(10), dp(14), dp(10))
                    addView(TextView(this@MainActivity).apply {
                        text = labelV; textSize = 8.5f; setTextColor(Theme.muted); includeFontPadding = false
                    })
                    val blank = valueV.isBlank() || valueV == "—"
                    addView(TextView(this@MainActivity).apply {
                        text = if (blank) emptyHint else valueV
                        textSize = if (blank) 11f else 15f
                        setTextColor(if (blank) Theme.muted else if (highlight) Theme.accent else Theme.ink)
                        setTypeface(typeface, android.graphics.Typeface.BOLD)
                        includeFontPadding = false
                        setPadding(0, dp(4), 0, 0)
                    })
                }
            blocks.addView(accountCard("米游社 UID", prefs.mihoyoUid, false, "待获取"), LinearLayout.LayoutParams(0, dp(76), 1f).apply { marginEnd = dp(8) })
            blocks.addView(accountCard("区服", prefs.mihoyoServer, true, "等待扫码"), LinearLayout.LayoutParams(0, dp(76), 1f))
            v.addView(blocks, LinearLayout.LayoutParams(-1, -2))
            v.addView(TextView(this).apply {
            text = "Cookie 由 PC 中枢扫码保存与获取，手机只读展示 UID / 区服。"
            textSize = 10f
            setTextColor(Theme.muted)
            setPadding(dp(2), dp(10), dp(2), dp(2))
        }, LinearLayout.LayoutParams(-1, -2))
            return v
        }

        fun aiPage(): View {
            val v = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            v.addView(section("DeepSeek API Key"))
            val key = input("留空保持不变", if (prefs.deepseekKey.isBlank()) "" else "••••••••").apply {
                setText(""); edits["key"] = this
            }
            v.addView(key, LinearLayout.LayoutParams(-1, dp(46)).apply { topMargin = dp(4) })
            val test = action("测试连通性", true) {
                val k = if (key.text.toString().isNotBlank()) key.text.toString() else prefs.deepseekKey
                if (k.isBlank()) {
                    SeeleToast.makeText(this@MainActivity, "先填写 API Key", Toast.LENGTH_SHORT).show()
                    return@action
                }
                Thread {
                    val ok = runCatching {
                        val c = java.net.URL("https://api.deepseek.com/v1/models").openConnection() as java.net.HttpURLConnection
                        c.connectTimeout = 6000; c.readTimeout = 6000
                        c.setRequestProperty("Authorization", "Bearer $k")
                        val code = c.responseCode
                        c.disconnect()
                        code in 200..299
                    }.getOrDefault(false)
                    runOnUiThread {
                        SeeleToast.makeText(
                            this@MainActivity,
                            if (ok) "连接成功" else "连接失败，请检查 Key 或网络",
                            Toast.LENGTH_SHORT
                        ).show()
                    }
                }.start()
            }
            v.addView(test, LinearLayout.LayoutParams(-2, -2).apply { topMargin = dp(18) })
            return v
        }

        fun netPage(): View {
            val v = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            v.addView(section("中枢连接"))
            v.addView(TextView(this@MainActivity).apply {
                text = "中枢优先（WebSocket 直连，UDP 自动发现）"
                textSize = 11f
                setTextColor(Theme.ink)
                includeFontPadding = false
                setPadding(dp(2), dp(4), dp(2), dp(4))
            }, LinearLayout.LayoutParams(-1, -2))
            val hubInfo = TextView(this@MainActivity).apply {
                textSize = 9.5f
                setTextColor(Theme.muted)
                includeFontPadding = false
                text = hubStatusText()
            }
            v.addView(hubInfo, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(2) })
            v.addView(TextView(this@MainActivity).apply {
                text = "本机版本 " + AppInfo.versionName + " (" + AppInfo.versionCode + ")"
                textSize = 9.5f
                setTextColor(Theme.muted)
                includeFontPadding = false
                setPadding(dp(2), dp(2), dp(2), dp(4))
            }, LinearLayout.LayoutParams(-1, -2))
            v.addView(input("中枢地址，如 192.168.1.10:49780（留空自动发现）", prefs.hubEndpoint).also { edits["hub"] = it },
                LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(3) })
            v.addView(input("中枢令牌（自动发现时自动填入）", prefs.hubToken).also { edits["hubToken"] = it },
                LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(3) })
            if (prefs.hubRecent.isBlank() && prefs.hubEndpoint.isNotBlank()) {
                rememberHub(HubRuntime.hubName.ifBlank { "当前中枢" }, prefs.hubEndpoint, prefs.hubToken)
            }
            val recents = recentHubs()
            if (recents.isNotEmpty()) {
                v.addView(section("最近中枢"), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
                recents.take(3).forEach { h ->
                    val row = LinearLayout(this@MainActivity).apply {
                        orientation = LinearLayout.HORIZONTAL
                        gravity = Gravity.CENTER_VERTICAL
                        setBackgroundColor(if (Theme.dark) 0x14FFFFFF else 0x0D000000)
                        setPadding(dp(8), dp(4), dp(6), dp(4))
                    }
                    val name = TextView(this@MainActivity).apply {
                        text = h.first + " · " + h.second
                        textSize = 10.5f
                        setTextColor(if (prefs.hubEndpoint == h.second) Theme.accent else Theme.ink)
                        isClickable = true
                        setOnClickListener {
                            prefs.hubEndpoint = h.second
                            prefs.hubToken = h.third
                            edits["hub"]?.setText(h.second)
                            edits["hubToken"]?.setText(h.third)
                            restartAssistant()
                            hubInfo.text = hubStatusText()
                            SeeleToast.makeText(this@MainActivity, "已切换到 " + h.first, Toast.LENGTH_SHORT).show()
                        }
                    }
                    val rename = TextView(this@MainActivity).apply {
                        text = "改名"
                        textSize = 10f
                        setTextColor(Theme.accentSoft)
                        setPadding(dp(10), dp(4), dp(6), dp(4))
                        isClickable = true
                        setOnClickListener { renameHub(h.second) }
                    }
                    row.addView(name, LinearLayout.LayoutParams(0, -2, 1f))
                    row.addView(rename)
                    v.addView(row, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(3) })
                }
            }
            val netActs = listOf(
                action("扫二维码配对", true) { startQrPairing() },
                action("连接诊断", false) {
                    dismissSettings()
                    uiHandler.postDelayed({ showHubDiagnostics() }, 180L)
                },
                action("重新发现中枢", false) {
                    prefs.hubEndpoint = ""
                    HubRuntime.forceRediscover = true
                    restartAssistant()
                    SeeleToast.makeText(this@MainActivity, "已清空旧地址，开始重新发现", Toast.LENGTH_SHORT).show()
                }
            )
            v.addView(twoCol(netActs), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
            val find = action("监听广播，自动查找中枢", false) {
                hubInfo.text = "正在监听中枢广播…"
                Thread {
                    val found = kotlinx.coroutines.runBlocking { HubDiscovery.discover() }
                    runOnUiThread {
                        if (found != null) {
                            prefs.hubEndpoint = "${found.host}:${found.port}"
                            prefs.hubToken = found.token
                            rememberHub("自主发现", prefs.hubEndpoint, found.token)
                            edits["hub"]?.setText("${found.host}:${found.port}")
                            edits["hubToken"]?.setText(found.token)
                            hubInfo.text = hubStatusText()
                            restartAssistant()
                            updateStatus()
                            SeeleToast.makeText(
                                this@MainActivity,
                                "已找到中枢 ${found.host}:${found.port}",
                                Toast.LENGTH_SHORT
                            ).show()
                        } else {
                            hubInfo.text = hubStatusText()
                            SeeleToast.makeText(
                                this@MainActivity,
                                "没收到中枢广播：确认电脑端米游姬中枢已启动，手机与电脑在同一 Wi-Fi",
                                Toast.LENGTH_LONG
                            ).show()
                        }
                    }
                }.start()
            }
            v.addView(find, LinearLayout.LayoutParams(-1, dp(36)).apply { topMargin = dp(8) })
            v.addView(View(this).apply { setBackgroundColor(0x1FA9C3E6) }, LinearLayout.LayoutParams(-1, dp(1)).apply { topMargin = dp(6); bottomMargin = dp(4) })
            v.addView(section("Wi-Fi"))
            val ssidRow = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            val etSsid = input("家里 Wi-Fi SSID（选填，用于自动回连）", prefs.homeSsid)
            edits["ssid"] = etSsid
            ssidRow.addView(etSsid, LinearLayout.LayoutParams(0, dp(40), 1f))
            val fillSsid = action("查找填入", false) { fillSsidInto(etSsid) }
            ssidRow.addView(fillSsid, LinearLayout.LayoutParams(dp(96), dp(40)).apply { marginStart = dp(8) })
            v.addView(ssidRow, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(6) })
            return v
        }

        fun talkPage(): View {
            val v = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            v.addView(section("对话"))
            fun toggleRow(titleV: String, checked: Boolean, onChange: (Boolean) -> Unit): LinearLayout =
                LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = Gravity.CENTER_VERTICAL
                    setPadding(dp(2), dp(6), dp(2), dp(6))
                    addView(TextView(this@MainActivity).apply {
                        text = titleV; textSize = 11f; setTextColor(Theme.ink)
                        gravity = Gravity.CENTER_VERTICAL
                        includeFontPadding = false
                    }, LinearLayout.LayoutParams(0, dp(24), 1f))
                    val sw = PillSwitch(this@MainActivity, checked) { on ->
                        onChange(on)
                        markDirty?.invoke()
                    }
                    addView(sw)
                }
            v.addView(toggleRow("连续对话", prefs.continuousMode) { prefs.continuousMode = it })
            v.addView(toggleRow("本地语音", prefs.localTts) { prefs.localTts = it })
        v.addView(toggleRow("事件语音播报", prefs.eventVoice) { prefs.eventVoice = it })

        v.addView(toggleRow("待机动作", prefs.standbyActions) { prefs.standbyActions = it })
        v.addView(toggleRow("待机语音", prefs.standbyVoice) { prefs.standbyVoice = it })
        v.addView(toggleRow("深夜分级语音", prefs.nightVoice) { prefs.nightVoice = it })
        val talkActs = listOf(
            action("静音时段 " + prefs.quietStart + "–" + prefs.quietEnd, false) { showQuietDialog() },
            action("导出记忆与设置", false) { exportNow() },
            action("导入记忆与设置", false) { pickImport() }
        )
        v.addView(twoCol(talkActs), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
            v.addView(toggleRow("主动陪伴", prefs.proactiveCompanion) { prefs.proactiveCompanion = it; armProactive() })
        v.addView(android.widget.TextView(this).apply {
            text = "终端 ID · " + (android.provider.Settings.Secure.getString(
                contentResolver, android.provider.Settings.Secure.ANDROID_ID) ?: "?")
            setTextColor(0xFF8CA6BB.toInt())
            textSize = 9.5f
            setPadding(0, (4 * resources.displayMetrics.density).toInt(),
                0, (8 * resources.displayMetrics.density).toInt())
        })
            v.addView(section("WebDAV 同步"))
            val urlEt = input("https://dav.example.com/seele", prefs.webdavUrl)
            val userEt = input("账号", prefs.webdavUser)
            val passEt = input("密码（用于 AES-GCM 加密）", prefs.webdavPass)
            v.addView(urlEt, LinearLayout.LayoutParams(-1, -2))
            v.addView(userEt, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
            v.addView(passEt, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
            val syncInfo = TextView(this).apply {
                textSize = 10f
                setTextColor(Theme.muted)
                setPadding(0, dp(8), 0, 0)
                text = "上次同步：" + if (prefs.lastSyncAt > 0) java.text.SimpleDateFormat("MM-dd HH:mm", java.util.Locale.CHINA).format(java.util.Date(prefs.lastSyncAt)) else "未同步"
            }
            v.addView(syncInfo, LinearLayout.LayoutParams(-1, -2))
            v.addView(action("立即同步到 WebDAV", true) {
                prefs.webdavUrl = urlEt.text.toString()
                prefs.webdavUser = userEt.text.toString()
                prefs.webdavPass = passEt.text.toString()
                syncInfo.text = "正在同步…"
                syncWebdav { ok, msg ->
                    syncInfo.text = if (ok) msg else msg
                    SeeleToast.makeText(this, msg, android.widget.Toast.LENGTH_SHORT).show()
                }
            }, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(8) })
            return v
        }

        fun guardPage(): View {
            val v = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            v.addView(section("后台保活"))
            v.addView(helpMuted("EMUI 会清理后台。以下三项建议全部打开，否则锁屏/语音会掉线。"), LinearLayout.LayoutParams(-1, -2))
            v.addView(action("电池优化：应用耗电详情", false) {
                if (openBatteryOptimization()) {
                    SeeleToast.makeText(this@MainActivity, "请点页面底部「耗电详情」→ 应用启动管理 → 手动管理 → 三项全开", Toast.LENGTH_LONG).show()
                }
            }, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(8) })
            v.addView(action("应用启动管理", false) {
                val cn = android.content.ComponentName("com.huawei.systemmanager", "com.huawei.systemmanager.startupmgr.ui.StartupNormalAppListActivity")
                val i = android.content.Intent().setComponent(cn)
                runCatching { startActivity(i) }.onFailure {
                    runCatching { startActivity(android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + packageName))) }
                    SeeleToast.makeText(this@MainActivity, "在「应用启动管理」里关自动管理", Toast.LENGTH_LONG).show()
                }
            }, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) })
            v.addView(action("应用权限", false) {
                runCatching { startActivity(android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + packageName))) }
            }, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) })

            v.addView(section("功能权限"))
            fun permLine(label: String, granted: Boolean) {
                v.addView(LinearLayout(this@MainActivity).apply {
                    orientation = LinearLayout.HORIZONTAL
                    setPadding(dp(2), dp(5), dp(2), dp(5))
                    addView(TextView(this@MainActivity).apply {
                        text = label; textSize = 10.5f; setTextColor(Theme.body)
                    }, LinearLayout.LayoutParams(0, -2, 1f))
                    addView(TextView(this@MainActivity).apply {
                        text = if (granted) "已允许" else "未允许"
                        textSize = 10.5f
                        setTextColor(if (granted) Theme.accent else Theme.warn)
                    })
                })
            }
            fun hasPerm(p: String) = checkSelfPermission(p) == android.content.pm.PackageManager.PERMISSION_GRANTED
            val bpm = getSystemService(android.content.Context.POWER_SERVICE) as android.os.PowerManager
            val nfm = getSystemService(android.content.Context.NOTIFICATION_SERVICE) as android.app.NotificationManager
            permLine("麦克风", hasPerm(android.Manifest.permission.RECORD_AUDIO))
            permLine("位置（天气）", hasPerm(android.Manifest.permission.ACCESS_FINE_LOCATION))
            permLine("通知", nfm.areNotificationsEnabled())
            permLine("忽略电池优化", bpm.isIgnoringBatteryOptimizations(packageName))
            permLine(
                "精确闹钟（提醒）",
                android.os.Build.VERSION.SDK_INT < 31 || android.app.AlarmManager::class.java.let {
                    if (android.os.Build.VERSION.SDK_INT >= 31)
                        (getSystemService(android.content.Context.ALARM_SERVICE) as android.app.AlarmManager).canScheduleExactAlarms()
                    else true
                }
            )

            v.addView(action("刷新权限状态", false) { refreshHolder[0]?.invoke() },
                LinearLayout.LayoutParams(-1, dp(38)).apply { topMargin = dp(6) })
            v.addView(section("快捷入口"))
            v.addView(action("通知与渠道设置", false) {
                runCatching { startActivity(android.content.Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, packageName)) }
                    .onFailure { runCatching { startActivity(android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + packageName))) } }
            }, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) })
            v.addView(action("精确闹钟设置", false) {
                runCatching {
                    if (android.os.Build.VERSION.SDK_INT >= 31)
                        startActivity(android.content.Intent(android.provider.Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, android.net.Uri.parse("package:" + packageName)))
                }
            }, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) })
            v.addView(action("重启前台服务", false) {
                runCatching { startForegroundService(android.content.Intent(this@MainActivity, AssistantService::class.java)) }
                runCatching { startService(android.content.Intent(this@MainActivity, WakeWordService::class.java)) }
                SeeleToast.makeText(this@MainActivity, "已请求重启前台服务", Toast.LENGTH_SHORT).show()
            }, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) })
            v.addView(TextView(this@MainActivity).apply {
                text = "本应用保持普通应用身份，只申请系统允许的常规权限，不做设备管理员或锁定。"
                textSize = 9.5f
                setTextColor(Theme.muted)
                setLineSpacing(dp(2).toFloat(), 1.4f)
                setPadding(dp(2), dp(10), dp(2), dp(4))
            }, LinearLayout.LayoutParams(-1, -2))
            return v
        }

        val pages = listOf<Pair<String, () -> View>>(
            "账号绑定" to ::accountPage,
            "AI 引擎" to ::aiPage,
            "中枢与网络" to ::netPage,
            "对话与系统" to ::talkPage,
            "权限与保活" to ::guardPage
        )

        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val back = TextView(this).apply {
            setCompoundDrawablesWithIntrinsicBounds(R.drawable.ic_back, 0, 0, 0)
            compoundDrawables.forEach { it?.setTint(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF16202C.toInt()) }
            gravity = Gravity.CENTER
            setOnClickListener { dismissSettings(); reopenDrawer() }
        }
        header.addView(back, LinearLayout.LayoutParams(dp(28), dp(32)))
        header.addView(TextView(this).apply {
            text = "设置"; textSize = 18f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setTextColor(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF16202C.toInt()); setPadding(dp(6), 0, 0, 0)
        }, LinearLayout.LayoutParams(0, -2, 1f))
        val saveBtn = action("保存", true) { applySettings(edits) }
        fun saveDim() {
            saveBtn.background = ghostBg()
            saveBtn.setTextColor(Theme.muted)
        }
        fun saveBright() {
            saveBtn.background = solidBg()
            saveBtn.setTextColor(Theme.solidInk)
        }
        saveDim()
        saveBtn.setOnClickListener {
            applySettings(edits)
            saveDim()
        }
        markDirty = { if (dirtyReady) saveBright() }
        saveBtn.includeFontPadding = false
        saveBtn.gravity = Gravity.CENTER
        saveBtn.setPadding(dp(6), 0, dp(6), 0)
        val seg = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(9).toFloat()
                setColor(0x22000000)
                setStroke(dp(1), Theme.inputStroke)
            }
            // 内外两层圆角框要留出呼吸位，否则选中块的描边会和外框贴成一条双线。
            setPadding(dp(3), dp(3), dp(3), dp(3))
        }
        fun segItem(label: String, on: Boolean): TextView = TextView(this).apply {
            text = label
            textSize = 9f
            gravity = Gravity.CENTER
            includeFontPadding = false
            setTextColor(if (on) Theme.solidInk else Theme.ink)
            background = if (on) android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(6).toFloat()
                setColor(Theme.accent)
            } else null
        }
        val segDark = segItem("深色", Theme.dark)
        val segLight = segItem("浅色", !Theme.dark)
        segDark.setOnClickListener {
            if (!Theme.dark) {
                Theme.dark = true
                prefs.uiDark = true
                dismissSettings()
                showSettings()
            }
        }
        segLight.setOnClickListener {
            if (Theme.dark) {
                Theme.dark = false
                prefs.uiDark = false
                dismissSettings()
                showSettings()
            }
        }
        seg.addView(segDark, LinearLayout.LayoutParams(dp(44), dp(24)))
        seg.addView(segLight, LinearLayout.LayoutParams(dp(44), dp(24)))
        header.addView(LinearLayout(this).apply { layoutParams = LinearLayout.LayoutParams(0, 1, 1f) })
        header.addView(seg, LinearLayout.LayoutParams(dp(96), dp(30)).apply { marginEnd = dp(10) })
        header.addView(saveBtn, LinearLayout.LayoutParams(dp(64), dp(32)))
        root.addView(header)

        val body = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val nav = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, 0, dp(10), 0) }
        val content = FrameLayout(this).apply { setPadding(dp(12), dp(10), 0, 0) }
        val navViews = ArrayList<LinearLayout>()
        val navBars = ArrayList<View>()
        var currentIndex = 0
        fun select(index: Int) {
            currentIndex = index
            dirtyReady = false
            content.removeAllViews()
            val pageView = pages[index].second()
            val sv = android.widget.ScrollView(this@MainActivity).apply {
                isVerticalScrollBarEnabled = false
                isFillViewport = true
            }
            sv.addView(pageView)
            content.addView(sv)
            dirtyReady = true
            saveDim()
            navViews.forEachIndexed { i, row ->
                row.background = if (i == index) android.graphics.drawable.GradientDrawable().apply {
                    cornerRadius = dp(9).toFloat(); setColor(Theme.navSel)
                } else null
                (row.getChildAt(1) as? TextView)?.setTextColor(if (i == index) Theme.ink else Theme.muted)
                navBars[i].visibility = if (i == index) View.VISIBLE else View.INVISIBLE
            }
        }
        refreshHolder[0] = { select(currentIndex) }
        settingsRefresh = { refreshHolder[0]?.invoke() }
        pages.forEachIndexed { i, p ->
            val bar = View(this).apply {
                background = android.graphics.drawable.GradientDrawable().apply { setColor(Theme.accent) }
                visibility = View.INVISIBLE
            }
            val label = TextView(this).apply {
                text = p.first
                textSize = 11.5f
                gravity = Gravity.CENTER
                includeFontPadding = false
                setPadding(0, 0, 0, 0)
            }
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                isClickable = true
                setOnClickListener { select(i) }
                addView(bar, LinearLayout.LayoutParams(dp(3), -1))
                addView(label, LinearLayout.LayoutParams(-1, -1))
            }
            navBars += bar
            navViews += row
            nav.addView(row, LinearLayout.LayoutParams(-1, dp(40)).apply { bottomMargin = dp(6) })
        }
        body.addView(nav, LinearLayout.LayoutParams(0, -1, 0.30f))
        body.addView(View(this).apply {
            background = android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0x00000000, Theme.divider.toInt(), 0x00000000))
        }, LinearLayout.LayoutParams(dp(2), -1).apply { topMargin = dp(6); bottomMargin = dp(6) })
        body.addView(content, LinearLayout.LayoutParams(0, -1, 0.70f))
        root.addView(body, LinearLayout.LayoutParams(-1, 0, 1f))

        // 保持原样式：86% 居中卡片（用户 2026-12-11 明确要求不改布局）。
        val panelW = (screenW * 0.86f).toInt()
        val panelH = (screenH * 0.86f).toInt()
        overlay.addView(root, FrameLayout.LayoutParams(panelW, panelH, Gravity.CENTER))
        overlay.layoutParams = FrameLayout.LayoutParams(-1, -1)
        binding.tvStatus.visibility = View.GONE
        binding.tvBase.visibility = View.GONE
        (binding.root as ViewGroup).addView(overlay, ViewGroup.LayoutParams(-1, -1))
        settingsOverlay = overlay
        select(0)
        dirtyReady = true
    }

    private fun dismissSettings() {
        settingsRefresh = null
        settingsOverlay?.let { v ->
            (v.parent as? ViewGroup)?.removeView(v)
        }
        settingsOverlay = null
        binding.tvStatus.visibility = View.VISIBLE
        binding.tvBase.visibility = View.VISIBLE
        resetRootGeometry()
    }

    private fun applySettings(edits: HashMap<String, EditText>) {
        prefs.homeSsid = edits["ssid"]?.text?.toString().orEmpty()
        val newKey = edits["key"]?.text?.toString().orEmpty()
        if (newKey.isNotBlank()) prefs.deepseekKey = newKey
        val hubRaw = edits["hub"]?.text?.toString()?.trim().orEmpty()
        if (hubRaw.isNotBlank()) prefs.hubEndpoint = hubRaw
        val hubTok = edits["hubToken"]?.text?.toString()?.trim().orEmpty()
        if (hubTok.isNotBlank()) prefs.hubToken = hubTok
        if (hubRaw.isNotBlank()) rememberHub(HubRuntime.hubName, hubRaw, prefs.hubToken)
        voice.shutdown(); initVoice()
        agent.shutdown(); initAgent()
        EventRepository.clear()
        restartAssistant()
        updateStatus()
        SeeleToast.makeText(this, "设置已保存", Toast.LENGTH_SHORT).show()
    }

    private fun cleanDoc(raw: String): String {
        val out = ArrayList<String>()
        var inCode = false
        for (line in raw.lines()) {
            val l = line.trimEnd()
            if (l.trimStart().startsWith("```")) {
                inCode = !inCode
                continue
            }
            if (inCode) {
                if (l.isNotBlank()) out.add(l.trim())
                continue
            }
            if (l.matches(Regex("^\\s*\\|?\\s*:?-{3,}.*$"))) continue
            if (l.startsWith("|") && l.endsWith("|")) {
                val cells = l.trim('|').split('|').map { it.trim() }.filter { it.isNotEmpty() }
                if (cells.isNotEmpty()) out.add(cells.joinToString(" | "))
                continue
            }
            var s = l.replace(Regex("^#{1,6}\\s*"), "")
            s = s.replace(Regex("^\\s*[-*+]\\s+"), "· ")
            s = s.replace("**", "").replace("`", "")
            s = s.replace("–", "").replace("—", "")
            s = s.trim()
            if (s.isNotEmpty()) out.add(s)
        }
        return out.joinToString("\n")
    }

    private fun showDoc(title: String, asset: String) {
        val raw = runCatching {
            assets.open("docs/$asset").bufferedReader().use { it.readText() }
        }.getOrElse { "读取失败" }
        val dialog = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(22), dp(14), dp(22), dp(16))
        val header = navHeader(title) { dialog.dismiss(); reopenDrawer() }
        // 标题栏盖在滚动内容之上：方块底色 + elevation（否则上滚时正文会糊到标题上）。
        header.background = GradientDrawable().apply {
            cornerRadius = dp(12).toFloat()
            setColor(withAlpha(Theme.cardBg, 0.98f))
        }
        header.elevation = dp(6).toFloat()
        header.setPadding(dp(2), dp(4), dp(2), dp(10))
        root.addView(header)

        val scroll = GlowScrollView(this)
        scroll.glowEnabled = false
        scroll.isVerticalScrollBarEnabled = false
        scroll.overScrollMode = View.OVER_SCROLL_NEVER
        val content = LinearLayout(this)
        content.orientation = LinearLayout.VERTICAL
        content.setPadding(dp(2), dp(14), dp(2), dp(34))
        if (asset == "CHANGELOG.md") buildChangelogView(content, raw)
        else content.addView(docBody(cleanDoc(raw)), LinearLayout.LayoutParams(-1, -2))
        scroll.addView(content, FrameLayout.LayoutParams(-1, -2))

        // 滚动内容必须在视口内裁切，否则滑到顶部会盖住标题栏。
        scroll.clipChildren = true
        scroll.clipToPadding = true
        val frame = FrameLayout(this)
        frame.clipChildren = true
        frame.addView(scroll, FrameLayout.LayoutParams(-1, -1))
        frame.addView(fadeMask(), FrameLayout.LayoutParams(-1, dp(54), Gravity.BOTTOM))
        root.addView(frame, LinearLayout.LayoutParams(-1, 0, 1f))

        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawable(HoloMemoryPanelDrawable(this))
            dialog.window?.setDimAmount(0.78f)
            val dm = resources.displayMetrics
            dialog.window?.setLayout(
                minOf(dp(780), (dm.widthPixels * 0.86f).toInt()),
                minOf(dp(720), (dm.heightPixels * 0.90f).toInt())
            )
        }
        dialog.show()
        fitTheme(dialog.window)
    }

    private fun fadeMask(): View = View(this).apply {
        isClickable = false
        isFocusable = false
        background = GradientDrawable(
            GradientDrawable.Orientation.TOP_BOTTOM,
            intArrayOf(Color.TRANSPARENT, Theme.fade)
        )
    }

    private fun docBody(text: String): TextView = TextView(this).apply {
        this.text = if (text.length < 9000) highlightDocText(text) else text
        setTextColor(Theme.body)
        textSize = 12.5f
        setLineSpacing(0f, 1.65f)
        setPadding(0, dp(2), dp(2), dp(2))
    }

    private fun buildChangelogView(col: LinearLayout, raw: String) {
        val sections = ArrayList<Pair<String, String>>()
        var cur: String? = null
        val buf = StringBuilder()
        for (line in raw.lines()) {
            if (line.startsWith("## ")) {
                if (cur != null) sections.add(cur!! to buf.toString().trim())
                cur = line.removePrefix("## ").trim()
                buf.setLength(0)
            } else if (cur != null) {
                buf.append(line).append('\n')
            }
        }
        if (cur != null) sections.add(cur!! to buf.toString().trim())
        if (sections.isEmpty()) {
            col.addView(docBody(cleanDoc(raw)))
            return
        }

        col.addView(buildUpdateHero(), LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(12) })

        sections.take(6).forEachIndexed { index, (t, body) ->
            col.addView(
                updateVersionCard(t, body, highlight = index == 0),
                LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(12) }
            )
        }
        if (sections.size > 6) {
            val rest = sections.drop(6)
                .joinToString("\n\n") { (t, b) -> t + "\n" + cleanDoc(b) }
            col.addView(
                helpAccordion("更早的更新（${sections.size - 6} 个版本）", rest, "🕘"),
                LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(2) }
            )
        }
        col.addView(TextView(this).apply {
            text = "仅展示最近 6 个版本，更早记录已折叠。"
            textSize = 10f
            setTextColor(Color.parseColor("#7F8EA6"))
            setPadding(dp(4), dp(12), 0, 0)
        })
    }

    private var updateStateView: TextView? = null

    /** 更新页顶部：应用图标 + 当前版本 + 检查/下载按钮。 */
    private fun buildUpdateHero(): LinearLayout {
        val card = helpCard {
            val row = LinearLayout(this@MainActivity)
            row.orientation = LinearLayout.HORIZONTAL
            row.gravity = Gravity.CENTER_VERTICAL
            val icon = ImageView(this@MainActivity)
            icon.setImageResource(R.mipmap.ic_launcher)
            row.addView(icon, LinearLayout.LayoutParams(dp(46), dp(46)).apply { marginEnd = dp(12) })

            val titles = LinearLayout(this@MainActivity)
            titles.orientation = LinearLayout.VERTICAL
            titles.addView(TextView(this@MainActivity).apply {
                text = "米游姬 · 本地终端"
                textSize = 14.5f
                setTypeface(Typeface.DEFAULT_BOLD)
                setTextColor(Theme.ink)
            })
            titles.addView(TextView(this@MainActivity).apply {
                text = "当前版本 ${AppInfo.versionName} (${AppInfo.versionCode})"
                textSize = 11f
                setTextColor(Theme.muted)
                setPadding(0, dp(3), 0, 0)
            })
            row.addView(titles, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))

            val tag = TextView(this@MainActivity).apply {
                text = "已安装"
                textSize = 10f
                gravity = Gravity.CENTER
                setTextColor(Theme.accent)
                setPadding(dp(9), dp(3), dp(9), dp(3))
                background = GradientDrawable().apply {
                    cornerRadius = dp(9).toFloat()
                    setColor(withAlpha(Theme.accent, 0.16f))
                    setStroke(dp(1), withAlpha(Theme.accent, 0.5f))
                }
            }
            row.addView(tag)
            addView(row)

            val actions = LinearLayout(this@MainActivity)
            actions.orientation = LinearLayout.HORIZONTAL
            actions.setPadding(0, dp(12), 0, 0)
            actions.addView(updateAction("检查更新", filled = true) { runUpdateCheck() },
                LinearLayout.LayoutParams(0, dp(40), 1f).apply { marginEnd = dp(8) })
            actions.addView(updateAction("下载最新版", filled = false) {
                UpdateGuard.openDownloads(this@MainActivity)
            }, LinearLayout.LayoutParams(0, dp(40), 1f))
            addView(actions)

            val state = TextView(this@MainActivity).apply {
                visibility = View.GONE
                textSize = 11f
                setTextColor(Theme.muted)
                setPadding(0, dp(9), 0, 0)
            }
            updateStateView = state
            addView(state)
        }
        return card
    }

    /** 页内检查更新：只更新状态条，不弹系统框（强制更新仍由 UpdateGuard 弹）。 */
    private fun runUpdateCheck() {
        val state = updateStateView ?: return
        state.visibility = View.VISIBLE
        state.setTextColor(Theme.muted)
        state.text = "正在检查更新…"
        UpdateGuard.checkNow(this) { r ->
            runOnUiThread {
                if (isFinishing) return@runOnUiThread
                val st = updateStateView ?: return@runOnUiThread
                st.visibility = View.VISIBLE
                val src = if (r.fromHub) "（来自中枢）" else ""
                when (r.kind) {
                    UpdateGuard.Kind.UP_TO_DATE -> {
                        st.setTextColor(Theme.good)
                        st.text = "已是最新版本 · ${r.current}$src"
                    }
                    UpdateGuard.Kind.OPTIONAL -> {
                        st.setTextColor(Theme.accent)
                        st.text = "发现新版本 ${r.latest}（当前 ${r.current}），可点「下载最新版」$src"
                    }
                    UpdateGuard.Kind.FORCED -> {
                        st.setTextColor(Theme.warn)
                        st.text = "当前版本过低（最低 ${r.min}），请先升级$src"
                    }
                    UpdateGuard.Kind.OFFLINE -> {
                        st.setTextColor(Theme.muted)
                        st.text = "检查失败：网络不可用或无法访问 GitHub"
                    }
                }
            }
        }
    }

    private fun updateAction(text: String, filled: Boolean, onClick: () -> Unit): TextView =
        TextView(this).apply {
            this.text = text
            gravity = Gravity.CENTER
            textSize = 12.5f
            isClickable = true
            isFocusable = true
            if (filled) {
                setTextColor(Color.parseColor("#1A0F14"))
                background = GradientDrawable().apply {
                    cornerRadius = dp(12).toFloat()
                    setColor(Theme.accent)
                }
            } else {
                setTextColor(Theme.accent)
                background = GradientDrawable().apply {
                    cornerRadius = dp(12).toFloat()
                    setColor(withAlpha(Theme.accent, 0.10f))
                    setStroke(dp(1), withAlpha(Theme.accent, 0.55f))
                }
            }
            setOnClickListener { onClick() }
        }

    /** 单条版本卡：左侧竖条 + 版本徽标 + 副标题 + 逐条要点。 */
    private fun updateVersionCard(title: String, body: String, highlight: Boolean): LinearLayout {
        val card = helpCard {
            val accent = if (highlight) Theme.accent else Color.parseColor("#5E7A98")

            val head = LinearLayout(this@MainActivity)
            head.orientation = LinearLayout.HORIZONTAL
            head.gravity = Gravity.CENTER_VERTICAL

            val badge = TextView(this@MainActivity).apply {
                val m = Regex("^(UI\\s*[0-9.]+)\\s*[（(]?(.*?)[）)]?$").find(title)
                text = m?.groupValues?.getOrNull(1) ?: title.take(12)
                textSize = 11.5f
                setTypeface(Typeface.DEFAULT_BOLD)
                setTextColor(accent)
                setPadding(dp(8), dp(3), dp(8), dp(3))
                background = GradientDrawable().apply {
                    cornerRadius = dp(8).toFloat()
                    setColor(withAlpha(accent, 0.16f))
                }
            }
            head.addView(badge)

            val sub = Regex("^(UI\\s*[0-9.]+)\\s*[（(]?(.*?)[）)]?$").find(title)?.groupValues?.getOrNull(2).orEmpty()
            if (sub.isNotBlank()) {
                head.addView(TextView(this@MainActivity).apply {
                    text = sub
                    textSize = 11.5f
                    setTextColor(Theme.muted)
                    setPadding(dp(8), 0, 0, 0)
                }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
            } else {
                head.addView(android.view.View(this@MainActivity), LinearLayout.LayoutParams(0, 1, 1f))
            }

            if (highlight) {
                head.addView(TextView(this@MainActivity).apply {
                    text = "最新"
                    textSize = 10f
                    setTextColor(Theme.accent)
                    setPadding(dp(8), dp(2), dp(8), dp(2))
                    background = GradientDrawable().apply {
                        cornerRadius = dp(8).toFloat()
                        setStroke(dp(1), withAlpha(Theme.accent, 0.55f))
                    }
                })
            }
            addView(head)

            body.lines().map { it.trim() }.filter { it.isNotEmpty() }.forEachIndexed { i, line ->
                val text = line.removePrefix("- ").trim()
                if (text.isEmpty()) return@forEachIndexed
                val row = LinearLayout(this@MainActivity)
                row.orientation = LinearLayout.HORIZONTAL
                row.setPadding(0, if (i == 0) dp(9) else dp(6), 0, 0)
                val dot = TextView(this@MainActivity).apply {
                    this.text = "•"
                    textSize = 12f
                    setTextColor(withAlpha(accent, 0.9f))
                    setPadding(0, 0, dp(7), 0)
                }
                row.addView(dot)
                row.addView(TextView(this@MainActivity).apply {
                    this.text = text
                    textSize = 12.5f
                    setTextColor(Theme.body)
                    setLineSpacing(dp(2).toFloat(), 1.35f)
                }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
                addView(row)
            }
        }
        if (highlight) {
            card.background = GradientDrawable().apply {
                cornerRadius = dp(14).toFloat()
                setColor(Theme.cardBg)
                setStroke(dp(1), withAlpha(Theme.accent, 0.55f))
            }
        }
        return card
    }

    private fun withAlpha(color: Int, alpha: Float): Int {
        val a = (Color.alpha(color) * alpha).toInt().coerceIn(0, 255)
        return Color.argb(a, Color.red(color), Color.green(color), Color.blue(color))
    }

    // ---------------- 使用说明（Tabs + 折叠 + 键值表） ----------------

    private fun showAbout() {
        if (isFinishing || isDestroyed) return
        val dialog = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(22), dp(14), dp(22), dp(16))
        val header = navHeader("关于") { dialog.dismiss(); reopenDrawer() }
        root.addView(header)
        fun body(t: String, size: Float, color: Int, weight: Boolean = false): TextView {
            val tv = TextView(this)
            tv.text = t
            tv.setTextColor(color)
            tv.textSize = size
            if (weight) tv.setTypeface(Typeface.DEFAULT_BOLD)
            tv.setLineSpacing(dp(3).toFloat(), 1.15f)
            tv.setPadding(0, dp(10), 0, 0)
            return tv
        }
        root.addView(body("希儿", 22f, Theme.ink, true))
        root.addView(body("米游姬 · 本地终端", 12f, Theme.muted))
        root.addView(body("非官方个人项目 · 仅本机使用", 12f, Theme.muted))
        root.addView(body("“能提供建议，但不代打”", 12f, Theme.muted))
        root.addView(body("${AppInfo.shortVersion} (${AppInfo.versionCode})", 11f, Theme.muted))
                val scroll = GlowScrollView(this)
        scroll.addView(root)

        val panel = LinearLayout(this)
        panel.orientation = LinearLayout.VERTICAL
        panel.background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(Theme.holoFill[0], Theme.holoFill[1])).apply {
            cornerRadius = dp(18).toFloat()
            setStroke(dp(1), Theme.cardStroke)
        }
        panel.addView(scroll, LinearLayout.LayoutParams(-1, -2))
        dialog.setContentView(panel)
        dialog.setOnShowListener {
            dialog.setLayout((resources.displayMetrics.widthPixels * 0.82f).toInt(), 0)
        }
        dialog.show()
    }

    private fun showHelp() { showHelpTabs() }

    private fun showHelpTabs() {
        if (isFinishing || isDestroyed) return
        val dialog = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(22), dp(14), dp(22), dp(8))
        root.addView(navHeader("使用说明") { dialog.dismiss(); reopenDrawer() })
        val tabs = LinearLayout(this)
        tabs.orientation = LinearLayout.HORIZONTAL
        tabs.setPadding(0, dp(12), 0, dp(4))
        val scroll = GlowScrollView(this)
        scroll.isFillViewport = true
        scroll.glowEnabled = false
        scroll.isVerticalScrollBarEnabled = false
        scroll.overScrollMode = View.OVER_SCROLL_NEVER
        val content = LinearLayout(this)
        content.orientation = LinearLayout.VERTICAL
        content.setPadding(dp(2), dp(12), dp(2), dp(16))
        scroll.addView(content, FrameLayout.LayoutParams(-1, -2))
        val names = listOf("连接", "指令", "排错", "安全")
        val holders = ArrayList<Pair<TextView, View>>()
        fun renderTabs(selected: Int) {
            holders.forEachIndexed { i, h ->
                val on = i == selected
                h.first.setTextColor(if (on) Theme.solidInk else Theme.ink)
                h.first.setTypeface(Typeface.DEFAULT, if (on) Typeface.BOLD else Typeface.NORMAL)
                h.first.background = GradientDrawable().apply {
                    cornerRadius = dp(10).toFloat()
                    setColor(if (on) Theme.accent else Theme.soft)
                }
                h.second.visibility = if (on) View.VISIBLE else View.GONE
            }
        }
        names.forEachIndexed { i, name ->
            val tv = TextView(this)
            tv.text = name
            tv.textSize = 12.5f
            tv.gravity = Gravity.CENTER
            tv.setPadding(dp(10), dp(9), dp(10), dp(9))
            tv.isClickable = true
            tv.setOnClickListener { renderTabs(i) }
            tabs.addView(tv, LinearLayout.LayoutParams(0, -2, 1f).apply { marginEnd = dp(6) })
            val page = when (i) {
                0 -> buildHelpConnect()
                1 -> buildHelpCommands()
                2 -> buildHelpTroubleshoot()
                else -> buildHelpSafety()
            }
            page.visibility = if (i == 0) View.VISIBLE else View.GONE
            content.addView(page, LinearLayout.LayoutParams(-1, -2))
            holders.add(tv to page)
        }
        root.addView(tabs)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val panel = LinearLayout(this)
        panel.orientation = LinearLayout.VERTICAL
        panel.background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(Theme.holoFill[0], Theme.holoFill[1])).apply {
            cornerRadius = dp(18).toFloat()
            setStroke(dp(1), Theme.cardStroke)
        }
        panel.setPadding(dp(18), dp(14), dp(18), dp(8))
        val panelH = (resources.displayMetrics.heightPixels * 0.80f).toInt()
        panel.addView(root, LinearLayout.LayoutParams(-1, panelH))
        val layer = LinearLayout(this)
        layer.orientation = LinearLayout.VERTICAL
        layer.gravity = Gravity.CENTER
        layer.setPadding(dp(14), dp(14), dp(14), dp(14))
        dialog.setContentView(panel)
        dialog.setOnShowListener {
            dialog.setLayout((resources.displayMetrics.widthPixels * 0.86f).toInt(), 0)
        }
        dialog.show()
        renderTabs(0)
    }

    private fun buildHelpConnect(): LinearLayout {
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        col.addView(helpBody("手机不直接读游戏内存，而是在同一 Wi-Fi 下通过局域网中枢（WebSocket）同步事件、提醒和语音。中枢由电脑端「米游姬中枢」负责：收 BetterGI 回调、维持连接、转发消息。\n\n记忆与设置：设置 → 对话与系统 → 导出 / 导入 JSON；恢复出厂后首次启动会自动提示恢复。"), LinearLayout.LayoutParams(-1, -2))

        col.addView(helpSection("端口与用途"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            kvTable(
                kvRow("中枢 Webhook", "8088", "BetterGI 事件入口（电脑本机）"),
                kvRow("中枢 WebSocket", "动态", "手机与中枢的实时通道"),
                kvRow("中枢发现", "18000/UDP", "手机自动发现中枢"),
                kvRow("语音合成", "9880", "希儿的 TTS 台词与播报"),
                kvRow("语音识别", "9881", "把说的话转成文字")
            ),
            LinearLayout.LayoutParams(-1, -2)
        )

        col.addView(helpSection("电脑端启动"), LinearLayout.LayoutParams(-1, -2))
        col.addView(helpCode("python seele-agest\\pc-hub\\main.py"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            helpMuted("在电脑终端执行，窗口可最小化到托盘常驻；中枢在线时手机断线会自动重连。"),
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) }
        )

        col.addView(helpSection("手机连接 3 步"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            helpCard {
                addView(
                    helpBody(
                        "1  点左上角菜单 →「中枢连接」\n" +
                            "2  「监听广播，自动查找中枢」（手机与电脑同一 Wi-Fi）\n" +
                            "3  状态变「中枢 · 已连接」即可"
                    )
                )
            },
            LinearLayout.LayoutParams(-1, -2)
        )
        col.addView(
            helpMuted("提示：自动查找失败时，检查 Windows 防火墙是否放行 UDP 18000 与中枢 WebSocket 端口。"),
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) }
        )
        return col
    }

    private fun buildHelpCommands(): LinearLayout {
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        col.addView(helpBody("说「希儿」唤醒后，可以直接说指令；希儿播报时再说一句会打断。"), LinearLayout.LayoutParams(-1, -2))

        col.addView(helpSection("常用语音指令"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            kvTable(
                kvRow("希儿", "唤醒", "进入聆听"),
                kvRow("听我说", "录音", "再说一次结束"),
                kvRow("专注模式", "25 分钟", "说「退出专注」结束"),
                kvRow("场景 工作", "切换", "日常 / 工作 / 游戏 / 睡眠"),
                kvRow("天气 上海", "查询", "支持县级市"),
                kvRow("提醒我 …", "记录", "如「提醒我 10 分钟后 倒水」")
            ),
            LinearLayout.LayoutParams(-1, -2)
        )

        col.addView(helpSection("菜单入口"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            helpCard {
                addView(
                    helpBody(
                        "工具箱 · 专注、备忘、天气等本地小工具\n" +
                            "场景 · 调整亮度与提示，不操作游戏\n" +
                            "本地记忆 · 保存一句长期设定\n" +
                            "皮肤 · 切换角色立绘\n" +
                            "清空记忆 · 删除最近对话上下文"
                    )
                )
            },
            LinearLayout.LayoutParams(-1, -2)
        )

        col.addView(helpSection("待机与唤醒"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            helpBody("静置一段时间自动待机：屏幕变暗、角色进入待机动作。轻触屏幕或说「希儿」唤醒。"),
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(2) }
        )
        return col
    }

    private fun buildHelpTroubleshoot(): LinearLayout {
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        col.addView(helpBody("点开对应问题查看排查步骤；多数问题与网络或权限有关。"), LinearLayout.LayoutParams(-1, -2))
        val items = listOf(
            "中枢未连接" to "确认电脑与手机在同一 Wi-Fi；电脑端「米游姬中枢」在运行；点「监听广播，自动查找中枢」；仍不行时检查防火墙放行 UDP 18000 与 WebSocket 端口。",
            "听不清 / 没反应" to "确认已授予麦克风权限；说话离手机 30cm 内；Vosk 中文模型文件完整；点「听我说」后再说话。",
            "没有声音" to "确认媒体音量 ≥50%；TTS 端口 9880 在线；切到前台再试；必要时重启 App 重新初始化语音。",
            "唤醒「希儿」无反应" to "菜单中唤醒需为「开」；唤醒词清晰连续；Vosk 模型加载需 1-2 秒；锁屏状态下不可用。",
            "米游社刷新失败" to "只读接口需登录 Cookie：在设置里扫码或验证；UID 与服务区要匹配；刷新有 5 分钟 / 6 小时频率限制。",
            "界面黑屏 / 角色不动" to "角色 Spine 资源需完整；首次启动等待 2-3 秒；仍黑屏则重启 App，或重装完整包。"
        )
        val icons = mapOf(
            "中枢未连接" to "🔌",
            "听不清 / 没反应" to "🎤",
            "没有声音" to "🔇",
            "唤醒「希儿」无反应" to "🗣",
            "米游社刷新失败" to "❌",
            "界面黑屏 / 角色不动" to "🖥"
        )
        items.forEach { (question, answer) ->
            col.addView(
                helpAccordion(question, answer, icons[question] ?: "▸"),
                LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) }
            )
        }
        return col
    }

    private fun buildHelpSafety(): LinearLayout {
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        col.addView(
            helpCard(warn = true) {
                addView(helpBody("本应用只做本地通知同步、日程提醒与语音陪伴，不提供、也不用于任何外挂功能。"))
            },
            LinearLayout.LayoutParams(-1, -2)
        )
        col.addView(helpSection("🛡️ 安全边界"), LinearLayout.LayoutParams(-1, -2))
        col.addView(
            helpCard {
                addView(
                    helpBody(
                        "· 不读写游戏内存，不修改游戏数据\n" +
                            "· 不主动外发安装包、模型、参考语音、中枢令牌与 API 密钥\n" +
                            "· 对话记忆只保存在本机；清空记忆会删除最近对话上下文\n" +
                            "· 锁定终端后：长按屏幕 2 秒 或 连点 5 次 唤出密码（默认 2468，可在 设置 → 权限与保活 修改）\n" +
                            "· 电脑端可向中枢发送 unlock_phone，或 adb 覆盖安装解锁\n" +
                            "· 导出 / 导入记忆与设置：设置 → 对话与系统（JSON，含中枢地址/记忆/提醒/好感度）"
                    )
                )
            },
            LinearLayout.LayoutParams(-1, -2)
        )
        col.addView(helpSection("紧急解锁"),
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4) })
        col.addView(
            helpCode("adb shell dpm remove-active-admin\ncom.seele.agest/.SeeleDeviceAdminReceiver"),
            LinearLayout.LayoutParams(-1, -2)
        )
        return col
    }

    /** 去掉帮助页里的 emoji 图标，只保留文字。 */
    private fun noEmoji(s: String): String {
        val b = StringBuilder()
        var i = 0
        while (i < s.length) {
            val cp = s.codePointAt(i)
            val skip = cp in 0x1F000..0x1FAFF || cp in 0x2600..0x27BF ||
                cp in 0x2B00..0x2BFF || cp in 0x25B8..0x25BE || cp == 0xFE0F || cp == 0x200D
            if (!skip) b.appendCodePoint(cp)
            i += Character.charCount(cp)
        }
        return b.toString().trim()
    }

    private fun helpSection(text: String): TextView = TextView(this).apply {
        this.text = noEmoji(text)
        setTextColor(Theme.muted)
        textSize = 10f
        letterSpacing = 0.2f
        setTypeface(Typeface.DEFAULT_BOLD)
        setPadding(dp(2), dp(14), 0, dp(8))
    }

    private fun helpBody(text: String): TextView = TextView(this).apply {
        this.text = highlightDocText(text)
        setTextColor(Theme.body)
        textSize = 12.5f
        setLineSpacing(0f, 1.7f)
    }

    private fun helpMuted(text: String): TextView = TextView(this).apply {
        this.text = highlightDocText(text)
        setTextColor(Theme.muted)
        textSize = 11f
        setLineSpacing(0f, 1.6f)
        setPadding(0, dp(4), 0, 0)
    }

    private fun helpCode(text: String): LinearLayout = helpCard {
        addView(TextView(this@MainActivity).apply {
            this.text = text
            setTypeface(Typeface.MONOSPACE)
            setTextColor(Theme.accent)
            textSize = 11.5f
            setLineSpacing(0f, 1.5f)
            setPadding(dp(14), dp(12), dp(14), dp(12))
            background = GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.inputBg)
                setStroke(dp(1), Theme.inputStroke)
            }
        })
    }

    private fun helpCard(warn: Boolean = false, block: LinearLayout.() -> Unit): LinearLayout {
        val card = LinearLayout(this)
        card.orientation = LinearLayout.VERTICAL
        card.setPadding(dp(16), dp(14), dp(16), dp(14))
        if (warn) {
            card.background = GradientDrawable().apply {
                cornerRadius = dp(14).toFloat()
                setColor(Color.parseColor("#1AD64A67"))
                setStroke(dp(1), Color.parseColor("#66D64A67"))
            }
        } else {
            card.background = HoloMemoryPanelDrawable(this)
        }
        card.block()
        return card
    }

    private fun kvRow(label: String, value: String, desc: String): LinearLayout {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.setPadding(0, dp(9), 0, dp(9))
        val labelView = TextView(this)
        labelView.text = label
        labelView.setTextColor(Theme.muted)
        labelView.textSize = 10.5f
        row.addView(labelView, LinearLayout.LayoutParams(dp(86), -2))
        val valueView = TextView(this)
        valueView.text = value
        valueView.setTextColor(Theme.accent)
        valueView.textSize = 12.5f
        valueView.setTypeface(Typeface.DEFAULT_BOLD)
        row.addView(valueView, LinearLayout.LayoutParams(dp(64), -2))
        val descView = TextView(this)
        descView.text = desc
        descView.setTextColor(Theme.muted)
        descView.textSize = 10.5f
        descView.setLineSpacing(0f, 1.4f)
        row.addView(descView, LinearLayout.LayoutParams(0, -2, 1f))
        return row
    }

    private fun kvTable(vararg rows: LinearLayout): LinearLayout {
        return helpCard {
            rows.forEachIndexed { index, row ->
                if (index > 0) {
                    addView(
                        View(this@MainActivity).apply { setBackgroundColor(Theme.divider) },
                        LinearLayout.LayoutParams(-1, dp(1))
                    )
                }
                addView(row)
            }
        }
    }

    private fun helpAccordion(question: String, answer: String, icon: String = "▸"): LinearLayout {
        val box = LinearLayout(this)
        box.orientation = LinearLayout.HORIZONTAL
        box.background = null
        box.setPadding(dp(10), 0, dp(12), 0)

        val accent = View(this)
        accent.setBackgroundColor(Theme.accent)
        accent.visibility = View.INVISIBLE
        box.addView(accent, LinearLayout.LayoutParams(dp(2), -1).apply {
            topMargin = dp(12); bottomMargin = dp(12)
        })

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL

        val head = LinearLayout(this)
        head.orientation = LinearLayout.HORIZONTAL
        head.gravity = Gravity.CENTER_VERTICAL
        head.setPadding(dp(10), dp(13), dp(2), dp(13))
        head.background = HoloMemoryPanelDrawable(this)
        val iconView = TextView(this).apply {
            text = ""
            visibility = View.GONE
        }
        val title = TextView(this).apply {
            text = noEmoji(question)
            setTextColor(Theme.ink)
            textSize = 13f
            setTypeface(Typeface.DEFAULT_BOLD)
        }
        title.layoutParams = LinearLayout.LayoutParams(0, -2, 1f)
        val arrow = TextView(this).apply {
            text = "▾"
            textSize = 12f
            setTextColor(Color.parseColor("#7F8EA6"))
        }
        head.addView(iconView)
        head.addView(title)
        head.addView(arrow)

        val bodyCol = LinearLayout(this)
        bodyCol.orientation = LinearLayout.VERTICAL
        bodyCol.setPadding(dp(30), 0, dp(4), dp(14))
        val bodyView = TextView(this).apply {
            text = highlightDocText(answer)
            setTextColor(Color.parseColor("#B9C6D8"))
            textSize = 12f
            setLineSpacing(0f, 1.6f)
        }
        bodyCol.addView(bodyView)
        bodyCol.visibility = View.GONE

        col.addView(head, LinearLayout.LayoutParams(-1, -2))
        col.addView(bodyCol, LinearLayout.LayoutParams(-1, -2))
        box.addView(col, LinearLayout.LayoutParams(0, -2, 1f))

        var expanded = false
        val duration = 200L
        bodyCol.alpha = 0f
        head.setOnClickListener {
            expanded = !expanded
            accent.visibility = if (expanded) View.VISIBLE else View.INVISIBLE
            arrow.text = if (expanded) "\u25b4" else "\u25be"
            val lp = bodyCol.layoutParams as? LinearLayout.LayoutParams
            if (expanded) {
                val sceneRoot = (box.parent as? ViewGroup) ?: box
                bodyCol.visibility = View.VISIBLE
                android.transition.TransitionManager.beginDelayedTransition(
                    sceneRoot,
                    android.transition.ChangeBounds().apply { this.duration = duration }
                )
                if (lp != null) {
                    lp.height = ViewGroup.LayoutParams.WRAP_CONTENT
                    bodyCol.layoutParams = lp
                }
                bodyCol.animate().alpha(1f).setDuration(150).start()
            } else {
                bodyCol.animate().alpha(0f).setDuration(110).withEndAction {
                    bodyCol.visibility = View.GONE
                    if (lp != null) {
                        lp.height = 0
                        bodyCol.layoutParams = lp
                    }
                    (box.parent as? View)?.requestLayout()
                    box.post {
                        box.background?.setBounds(0, 0, box.width, box.height)
                        box.background?.invalidateSelf()
                        box.invalidate()
                        (box.parent as? View)?.invalidate()
                    }
                }
            }
        }
        return box
    }

    private fun highlightDocText(raw: String): CharSequence {
        val sp = SpannableString(raw)
        val cyan = ContextCompat.getColor(this, R.color.ice)
        val pink = ContextCompat.getColor(this, R.color.rose)
        Regex("(8088|9880|9881)").findAll(raw).forEach { m ->
            sp.setSpan(
                ForegroundColorSpan(cyan), m.range.first, m.range.last + 1,
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
            )
            sp.setSpan(
                android.text.style.StyleSpan(Typeface.BOLD), m.range.first, m.range.last + 1,
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
            )
        }
        Regex("(Vosk|DeepSeek|seele-p0-9x7k2m)").findAll(raw).forEach { m ->
            sp.setSpan(
                ForegroundColorSpan(pink), m.range.first, m.range.last + 1,
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
            )
        }
        Regex("http://\\S+").findAll(raw).forEach { m ->
            sp.setSpan(
                ForegroundColorSpan(cyan), m.range.first, m.range.last + 1,
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
            )
        }
        return sp
    }

    private fun navHeader(title: String, onBack: () -> Unit): LinearLayout {
        val header = LinearLayout(this)
        header.orientation = LinearLayout.HORIZONTAL
        header.gravity = Gravity.CENTER_VERTICAL
        val back = ImageView(this)
        back.setImageResource(R.drawable.ic_back)
        back.setColorFilter(Theme.ink)
        back.contentDescription = "返回"
        back.background = android.graphics.drawable.GradientDrawable().apply {
            shape = android.graphics.drawable.GradientDrawable.OVAL
            setColor(Theme.soft)
        }
        back.setPadding(dp(7), dp(7), dp(7), dp(7))
        back.isClickable = true
        back.isFocusable = true
        back.setOnClickListener { onBack() }
        header.addView(back, LinearLayout.LayoutParams(dp(36), dp(36)).apply { marginEnd = dp(10) })
        val tv = TextView(this)
        tv.text = title
        tv.setTextColor(Theme.ink)
        tv.textSize = 19f
        tv.setTypeface(Typeface.DEFAULT_BOLD)
        header.addView(tv, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        return header
    }

    private fun helpHeader(title: String, onClose: () -> Unit): LinearLayout = navHeader(title, onClose)

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()

    private fun confirmLockTerminal() {
        confirmDanger(
            "锁定终端",
            "锁定后主页与菜单入口会被隐藏，内容固定在前台，需要设备管理员或 adb 才能解锁。",
            "锁定终端"
        ) { enterKiosk() }
    }

    private fun confirmDanger(
        title: String,
        message: String,
        actionLabel: String,
        onConfirm: () -> Unit
    ) {
        val dialog = PageShell()
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(dp(20), dp(12), dp(20), dp(16))

        val header = LinearLayout(this)
        header.orientation = LinearLayout.HORIZONTAL
        header.gravity = Gravity.CENTER_VERTICAL
        val icon = TextView(this)
        icon.text = "⚠"
        icon.setTextColor(ContextCompat.getColor(this, R.color.rose))
        icon.textSize = 16f
        icon.setPadding(0, 0, dp(8), 0)
        header.addView(icon)
        val titleView = TextView(this)
        titleView.text = title
        titleView.setTextColor(ContextCompat.getColor(this, R.color.ink))
        titleView.textSize = 18f
        titleView.setTypeface(Typeface.DEFAULT_BOLD)
        header.addView(titleView, LinearLayout.LayoutParams(0, -2, 1f))
        val close = TextView(this)
        close.text = ""
        close.setCompoundDrawablesWithIntrinsicBounds(R.drawable.ic_back, 0, 0, 0)
        close.setTextColor(ContextCompat.getColor(this, R.color.muted))
        close.textSize = 17f
        close.gravity = Gravity.CENTER
        close.setBackgroundResource(R.drawable.bg_nav_item)
        close.setOnClickListener { dialog.dismiss() }
        header.addView(close, LinearLayout.LayoutParams(dp(32), dp(32)))
        root.addView(header)

        val msg = TextView(this)
        msg.text = message
        msg.setTextColor(ContextCompat.getColor(this, R.color.ink))
        msg.textSize = 13f
        msg.setLineSpacing(0f, 1.5f)
        msg.setPadding(0, dp(12), 0, dp(4))
        root.addView(msg)

        val warn = TextView(this)
        warn.text = "此操作需要二次确认，确认后立即生效。"
        warn.setTextColor(ContextCompat.getColor(this, R.color.rose))
        warn.textSize = 11f
        root.addView(warn)

        val action = TextView(this)
        action.text = actionLabel
        action.gravity = Gravity.CENTER
        action.setTextColor(Theme.ink)
        action.textSize = 14f
        action.setTypeface(Typeface.DEFAULT_BOLD)
        action.setBackgroundResource(R.drawable.bg_danger_button)
        action.isClickable = true
        action.setOnClickListener {
            dialog.dismiss()
            onConfirm()
        }
        root.addView(
            action,
            LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(16) }
        )

        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawable(CyberPanelDrawable(this))
            dialog.window?.setDimAmount(0.8f)
            val dm = resources.displayMetrics
            dialog.window?.setLayout(
                minOf(dp(520), (dm.widthPixels * 0.7f).toInt()),
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        }
        dialog.show()
        fitTheme(dialog.window)
    }

    private fun kioskAdminComponent() =
        android.content.ComponentName(this, SeeleDeviceAdminReceiver::class.java)

    private fun isKioskAdmin(): Boolean = runCatching {
        val dpm = getSystemService(Context.DEVICE_POLICY_SERVICE) as DevicePolicyManager
        dpm.isAdminActive(kioskAdminComponent())
    }.getOrDefault(false)

    private fun requestKioskAdmin() {
        prefs.pendingKioskAdmin = true
        val i = Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN)
        i.putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, kioskAdminComponent())
        i.putExtra(DevicePolicyManager.EXTRA_ADD_EXPLANATION, "用于系统级锁定：锁定期间固定在前台，避免误退出。")
        runCatching { startActivity(i) }
        SeeleToast.makeText(this, "授权后会自动进入锁定", Toast.LENGTH_LONG).show()
    }

    private fun askKioskAdmin() {
        prefs.pendingKioskAdmin = false
        android.app.AlertDialog.Builder(this)
            .setTitle("系统级锁定")
            .setMessage("需要先授予「设备管理员」权限，锁定后状态栏与 Home 会被系统接管。\n未授权时只用应用内遮罩。")
            .setPositiveButton("去授权") { _, _ -> requestKioskAdmin() }
            .setNegativeButton("仅用遮罩") { _, _ ->
                prefs.kioskLocked = true
                restoreKioskOverlay()
                speak("系统锁定，晚安")
            }
            .show()
    }


    /** DeviceOwner 生效后：禁止新增用户/账号，避免别人把终端变成自己的多用户设备。 */
    private fun applyOwnerRestrictions() {
        val dpm = getSystemService(Context.DEVICE_POLICY_SERVICE) as DevicePolicyManager
        if (!dpm.isDeviceOwnerApp(packageName)) return
        val admin = android.content.ComponentName(this, SeeleDeviceAdminReceiver::class.java)
        val um = getSystemService(Context.USER_SERVICE) as android.os.UserManager
        listOf(
            android.os.UserManager.DISALLOW_ADD_USER,
            android.os.UserManager.DISALLOW_MODIFY_ACCOUNTS,
            "no_add_managed_profile",
            "no_add_clone_profile"
        ).forEach { r -> runCatching { dpm.addUserRestriction(admin, r) } }
        runCatching { um.setUserRestriction(android.os.UserManager.DISALLOW_ADD_USER, true) }
        runCatching { um.setUserRestriction(android.os.UserManager.DISALLOW_MODIFY_ACCOUNTS, true) }
        Log.d("seele-kiosk", "owner restrictions applied")
    }

    /** lockTest 只在首次启动消费一次；否则每次 onResume 都会重新锁屏，远端解锁失效。 */
    private fun consumeLockTest(): Boolean {
        val i = intent ?: return false
        if (!i.getBooleanExtra("lockTest", false)) return false
        i.removeExtra("lockTest")
        return true
    }

    private fun enterKiosk() {
        // 锁屏层改由独立全屏 Activity 承载：塞在 decorView 里会被 libGDX 的 SurfaceView 盖住。
        runCatching { if (menuOverlay != null) dismissMenu() }
        runCatching { dismissSettings() }
        runCatching { if (skinOverlay != null) dismissSkinPicker() }
        runCatching { ToolboxUi.closeAllOverlays() }
        prefs.kioskLocked = true
        kioskOn = false
        KioskActivity.suppressRelock = false
        applyImmersive()
        runCatching {
            val i = Intent(this, KioskActivity::class.java)
            i.addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP)
            startActivity(i)
        }
        speak("系统锁定，晚安")
    }

    private fun exitKiosk() {
        unlockKiosk("pin")
    }

    private var kioskOverlay: android.widget.FrameLayout? = null
    private var kioskWindow: android.view.WindowManager? = null
    private var kioskOn = false
    private var kioskTaps = 0
    private var kioskNoteView: android.widget.TextView? = null
    private var volUpHeld = false
    private var volDownHeld = false
    private var volUpAt = 0L
    private var volDownAt = 0L
    private val kioskUi = android.os.Handler(android.os.Looper.getMainLooper())
    private val kioskTapReset = Runnable { kioskTaps = 0 }
    private var volSample = -1
    private var volUpWatchAt = 0L
    private val volWatch = object : Runnable {
        override fun run() {
            if (!kioskOn) return
            val now = android.os.SystemClock.uptimeMillis()
            if (volUpHeld && volDownHeld) {
                val start = maxOf(volUpAt, volDownAt)
                if (start > 0L && now - start >= 3000L) {
                    unlockKiosk("volume")
                    return
                }
            } else if (volUpHeld && !volDownHeld && volUpAt > 0L && now - volUpAt >= 5000L) {
                unlockKiosk("volume")
                return
            }
            // 锁任务某些机型不把音量键送到 Activity：改为监听媒体音量“上升到最大并保持 5 秒”。
            runCatching {
                val am = getSystemService(android.media.AudioManager::class.java)
                val cur = am?.getStreamVolume(android.media.AudioManager.STREAM_MUSIC) ?: -1
                val max = am?.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC) ?: -1
                if (volSample >= 0 && cur > volSample) volUpWatchAt = now
                if (cur < volSample || cur < max) volUpWatchAt = 0L
                if (max > 0 && cur == max && volUpWatchAt > 0L && now - volUpWatchAt >= 5000L) {
                    DiagLog.log("kiosk", "volume max held 5s -> unlock")
                    unlockKiosk("volume")
                    return
                }
                volSample = cur
            }
            kioskUi.postDelayed(this, 250L)
        }
    }

    private fun restoreKioskOverlay() {
        if (!prefs.kioskLocked) return
        if (KioskActivity.suppressRelock) return
        if (KioskActivity.current != null) return
        runCatching { startActivity(Intent(this, KioskActivity::class.java)) }
    }

    private fun showKioskOverlayFloop(v: android.view.View) {
        if (!kioskOn) return
        v.animate().translationY(-dp(14).toFloat()).alpha(0.25f)
            .setDuration(1600).setInterpolator(android.view.animation.AccelerateDecelerateInterpolator())
            .withEndAction {
                v.translationY = 0f
                v.alpha = 1f
                showKioskOverlayFloop(v)
            }.start()
    }

    private fun kioskNote(text: String) {
        val n = kioskNoteView ?: return
        n.text = text
        n.animate().cancel()
        n.alpha = 1f
        n.animate().alpha(0f).setStartDelay(2600).setDuration(600).start()
    }

    private fun hideKioskOverlay() {
        val v = kioskOverlay ?: return
        runCatching { kioskWindow?.removeView(v) }
        runCatching { ((window?.decorView as? android.view.ViewGroup) ?: (binding.root as android.view.ViewGroup)).removeView(v) }
        kioskOverlay = null
        kioskNoteView = null
    }

    
    private fun unlockKiosk(by: String) {
        prefs.kioskLocked = false
        KioskActivity.suppressRelock = true
        runCatching { KioskActivity.current?.finish() }
        kioskOn = false
        kioskOverlay?.let {
            runCatching { ((window?.decorView as? android.view.ViewGroup) ?: (binding.root as android.view.ViewGroup)).removeView(it) }
            kioskWindow?.let { wm -> runCatching { wm.removeView(it) } }
        }
        kioskOverlay = null
        kioskWindow = null
        kioskNoteView = null
        runCatching { stopLockTask() }
        val dpm = getSystemService(Context.DEVICE_POLICY_SERVICE) as DevicePolicyManager
        if (dpm.isDeviceOwnerApp(packageName)) {
            runCatching {
                dpm.setStatusBarDisabled(
                    android.content.ComponentName(this, SeeleDeviceAdminReceiver::class.java), false
                )
            }
        }
        SeeleToast.makeText(this, "已通过" + when (by) {
            "volume" -> "音量键"
            "pc" -> "电脑端"
            else -> "密码"
        } + "解锁", Toast.LENGTH_SHORT).show()
        speak("已解锁，欢迎回来")
    }

    override fun onKeyDown(keyCode: Int, event: KeyEvent?): Boolean {
        if (kioskOn) {
            DiagLog.log("kiosk", "key down=$keyCode repeat=${event?.repeatCount}")
            val now = android.os.SystemClock.uptimeMillis()
            when (keyCode) {
                KeyEvent.KEYCODE_VOLUME_UP -> {
                    if (!volUpHeld) { volUpHeld = true; volUpAt = now }
                    kioskUi.removeCallbacks(volWatch); kioskUi.post(volWatch)
                    return true
                }
                KeyEvent.KEYCODE_VOLUME_DOWN -> {
                    if (!volDownHeld) { volDownHeld = true; volDownAt = now }
                    kioskUi.removeCallbacks(volWatch); kioskUi.post(volWatch)
                    return true
                }
            }
        }
        return super.onKeyDown(keyCode, event)
    }

    override fun onKeyUp(keyCode: Int, event: KeyEvent?): Boolean {
        if (kioskOn) {
            when (keyCode) {
                KeyEvent.KEYCODE_VOLUME_UP -> { volUpHeld = false; volUpAt = 0L; return true }
                KeyEvent.KEYCODE_VOLUME_DOWN -> { volDownHeld = false; volDownAt = 0L; return true }
            }
        }
        return super.onKeyUp(keyCode, event)
    }

    private fun kioskPin(): String = getSharedPreferences("seele_kiosk", MODE_PRIVATE)
        .getString("pin", "2468") ?: "2468"

    private fun saveKioskPin(pin: String) {
        getSharedPreferences("seele_kiosk", MODE_PRIVATE).edit().putString("pin", pin).apply()
    }

    private fun kioskDialogButton(label: String, onClick: () -> Unit): TextView =
        TextView(this).apply {
            text = label
            gravity = Gravity.CENTER
            textSize = 12f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setTextColor(Theme.solidInk)
            includeFontPadding = false
            isClickable = true
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(10).toFloat()
                setColor(Theme.accent)
            }
            setOnClickListener { onClick() }
        }
    private fun askKioskPin() {
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(18), dp(14), dp(18), dp(14)) }
        box.addView(TextView(this).apply {
            text = "退出终端锁定"
            textSize = 14f; setTypeface(typeface, android.graphics.Typeface.BOLD); setTextColor(0xFFFFFFFF.toInt())
        })
        val input = EditText(this).apply { imeOptions = imeOptions or android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI or android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN
            hint = "输入紧急解锁密码"
            setHintTextColor(0xFF6F7F96.toInt())
            setTextColor(0xFFFFFFFF.toInt()); textSize = 13f
            setSingleLine(true); inputType = android.text.InputType.TYPE_CLASS_NUMBER
            setBackgroundColor(0x1F0B1322); setPadding(dp(10), dp(8), dp(10), dp(8))
        }
        box.addView(input, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(10) })
        var dlg: PageShell? = null
        val ok = kioskDialogButton("确认解锁") {
            if (input.text.toString().trim() == kioskPin()) {
                exitKiosk(); dlg?.dismiss()
            } else {
                SeeleToast.makeText(this, "密码不对", Toast.LENGTH_SHORT).show()
            }
        }
        box.addView(ok, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(10) })
        dlg = PageShell().apply {
            setContentView(box); window?.setBackgroundDrawable(HoloMemoryPanelDrawable(this@MainActivity)); window?.setDimAmount(0.8f)
            setOnDismissListener { restoreKioskOverlay() }
        }
        hideKioskOverlay()
        dlg.show()
        fitTheme(dlg.window)
    }

}
private const val MAX_CONVERSATION_TURNS = 6
private const val VIEW_W = 600f
private const val VIEW_H = 820f

















