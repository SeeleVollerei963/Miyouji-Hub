package com.seele.agest

import android.Manifest
import android.app.AlertDialog
import android.app.Dialog
import android.app.admin.DevicePolicyManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.media.AudioManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.util.Log
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.view.inputmethod.EditorInfo
import com.google.zxing.BarcodeFormat
import com.google.zxing.qrcode.QRCodeWriter
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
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
import com.seele.agest.databinding.DialogSettingsBinding
import com.seele.agest.databinding.DialogSkinBinding
import com.seele.agest.databinding.PopupMenuBinding
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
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
    private lateinit var client: BridgeClient
    private var watch: WatchBleClient? = null
    private var watchState = "未连接"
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
    private val focusHandler = Handler(Looper.getMainLooper())
    private var menuOverlay: FrameLayout? = null
    private var skinOverlay: FrameLayout? = null
    private val uiHandler = Handler(Looper.getMainLooper())
    private var uiState = "STANDBY"
    private var firstEventScan = true
    private var listenAfterSpeech = false
    private val standbyAction = Runnable { enterStandby("timeout") }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        applyContentInsets()

        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowCompat.getInsetsController(window, window.decorView).apply {
            hide(WindowInsetsCompat.Type.systemBars())
            systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
        window.addFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        applyImmersive()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            window.attributes = window.attributes.apply {
                layoutInDisplayCutoutMode =
                    WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
        }

        prefs = Prefs(this)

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
                prefs.petMode -> petTap()
                uiState == "STANDBY" -> enterListening("touch")
            }
        }

        client = BridgeClient(prefs.baseUrl, prefs.token)
        initWatch()

        binding.recycler.layoutManager = LinearLayoutManager(this)
        binding.recycler.adapter = adapter

        binding.btnMenu.setOnClickListener { toggleTopMenu() }
        binding.root.setOnClickListener {
            when {
                prefs.petMode -> petTap()
                uiState == "STANDBY" -> enterListening("touch")
            }
        }
        binding.standbyTouchArea?.setOnClickListener {
            if (!prefs.petMode && uiState == "STANDBY") enterListening("touch")
        }

        if (prefs.wakeEnabled && !prefs.petMode) startWakeService()

        if (prefs.petMode != prefs.localTts) prefs.localTts = prefs.petMode
        initVoice()
        memory = ConversationMemory(this)
        initAgent()
        handleWakeIntent(intent)
        focusEndAt = prefs.focusEndAt
        if (focusEndAt > System.currentTimeMillis()) scheduleFocusFinish()
        binding.root.postDelayed({ showBriefingIfNeeded() }, 1500)

        scope.launch {
            EventRepository.events.collect { list ->
                if (prefs.petMode) {
                    adapter.submitList(emptyList())
                    binding.tvCount.text = ""
                    binding.tvEmpty.visibility = View.VISIBLE
                    return@collect
                }
                adapter.submitList(list)
                binding.tvEmpty.visibility = if (list.isEmpty()) View.VISIBLE else View.GONE
                binding.tvCount.text = ""

                val newest = list.firstOrNull()
                newest?.let { watch?.sendEvent("${it.event} ${it.message}") }
                if (firstEventScan) {
                    firstEventScan = false
                    lastAnimatedId = newest?.id ?: -1
                    return@collect
                }
                if (newest != null && newest.id != lastAnimatedId && uiState == "STANDBY" && !prefs.petMode) {
                    lastAnimatedId = newest.id
                    binding.tvDialog.text = "事件：${newest.message}"
                    binding.tvDialog.visibility = View.VISIBLE
                    when {
                        newest.event.startsWith("device.") || newest.event == "reminder" -> {
                            // ?????????鍒扮偣鎻愰啋????鎶ワ紝涓嶈嚜鍔ㄥ???
                            setMood("SPEAK")
                            speak(eventAnnouncement(newest))
                            scheduleStandby(4000L)
                        }
                        newest.event == "mihoyo.roster" -> {
                            setMood("HAPPY")
                            scheduleStandby(3000L)
                        }
                        else -> enterListening("event", eventAnnouncement(newest))
                    }
                    return@collect
                }
                if (newest != null && newest.id != lastAnimatedId && ::spine.isInitialized) {
                    lastAnimatedId = newest.id
                    when {
                        newest.priority == "high" -> {
                            setMood("ANNOYED")
                            speak(
                                listOf("我在这里。", "出错了，要看看吗？").random()
                            )
                        }
                        newest.event.contains("reward") || newest.event.contains("end") -> {
                            setMood("HAPPY")
                            speak(
                                listOf("完成了，辛苦了。", "辛苦了，真的很努力了。").random()
                            )
                        }
                        newest.event.contains("start") -> {
                            setMood("SPEAK")
                            speak("开始了，我陪你看。")
                        }
                        newest.event.contains("screenshot") || newest.event.contains("shot") -> {
                            setMood("THINK")
                            speak("看到了。")
                        }
                        else -> {
                            setMood("WAVE")
                            speak("有新的动静。")
                        }
                    }
                }
            }
        }

        startAssistant()
        updateStatus()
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
        uiBg = com.badlogic.gdx.graphics.Texture(Gdx.files.internal("ui_bg.jpg")).apply {
            setFilter(com.badlogic.gdx.graphics.Texture.TextureFilter.Linear, com.badlogic.gdx.graphics.Texture.TextureFilter.Linear)
        }
    }

    private fun buildSpine(index: Int): SpineBundle {
        val skin = SpineSkins.byIndex(index)
        val bundle = SpineBundle(
            Gdx.files.internal("spine/${skin.assetBase}.atlas"),
            Gdx.files.internal("spine/${skin.assetBase}.skel")
        )
        bundle.playIdle()
        bundle.advance(0f)
        val fitTop = VIEW_H * 0.965f
        val fitHeight = VIEW_H * 0.84f * skin.fitFactor
        bundle.fitTo(
            viewport.worldWidth * 0.84f,
            fitTop - fitHeight,
            fitHeight,
            viewport.worldWidth * 1.10f
        )
        return bundle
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
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val overlay = FrameLayout(this).apply {
            setBackgroundColor(0x66000000)
            isClickable = true
            setOnClickListener { dismissSkinPicker() }
        }
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundResource(R.drawable.bg_dialog)
            setPadding(dp(12), dp(10), dp(12), dp(10))
            isClickable = true
        }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        header.addView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(TextView(this@MainActivity).apply {
                text = "选择皮肤"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                textSize = 17f
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            addView(TextView(this@MainActivity).apply {
                text = "希儿 / 爱莉希雅 · 立即生效"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 9f
            })
        }, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setBackgroundResource(R.drawable.bg_nav_item)
            setPadding(dp(7), dp(4), dp(7), dp(4))
            setOnClickListener { dismissSkinPicker() }
        })
        root.addView(header)
        root.addView(View(this).apply {
            setBackgroundColor(ContextCompat.getColor(this@MainActivity, R.color.line))
        }, LinearLayout.LayoutParams(-1, dp(1)).apply {
            topMargin = dp(7)
            bottomMargin = dp(5)
        })
        val scroll = ScrollView(this).apply { isFillViewport = true }
        val grid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val accents = intArrayOf(R.color.green, R.color.gold, R.color.rose, R.color.ice)
        fun sectionHeader(text: String): TextView = TextView(this).apply {
            this.text = text
            textSize = 10f
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            setPadding(dp(4), dp(7), 0, dp(1))
        }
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
                    setPadding(dp(7), dp(6), dp(7), dp(5))
                    setBackgroundResource(
                        if (selected) R.drawable.bg_skin_card_selected else R.drawable.bg_skin_card
                    )
                    isClickable = true
                    isFocusable = true
                    setOnClickListener {
                        if (prefs.skinIndex != skin.index) {
                            prefs.skinIndex = skin.index
                            setSkin(skin.index)
                            Toast.makeText(this@MainActivity, "已切换皮肤", Toast.LENGTH_SHORT).show()
                        }
                        dismissSkinPicker()
                    }
                }
                val badgeRow = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = Gravity.CENTER_VERTICAL
                }
                badgeRow.addView(TextView(this).apply {
                    text = String.format(java.util.Locale.US, "%02d", skin.index + 1)
                    textSize = 7f
                    setTextColor(ContextCompat.getColor(this@MainActivity, accents[skin.index % accents.size]))
                    setBackgroundResource(R.drawable.bg_skin_meta)
                    setPadding(dp(4), dp(1), dp(4), dp(1))
                })
                badgeRow.addView(TextView(this).apply {
                    text = if (selected) "使用中" else ""
                    textSize = 7f
                    gravity = Gravity.END
                    setTextColor(ContextCompat.getColor(this@MainActivity, accents[skin.index % accents.size]))
                }, LinearLayout.LayoutParams(0, -2, 1f))
                card.addView(badgeRow)
                card.addView(TextView(this).apply {
                    text = skin.name
                    textSize = 10f
                    maxLines = 1
                    ellipsize = android.text.TextUtils.TruncateAt.END
                    setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                    setTypeface(typeface, android.graphics.Typeface.BOLD)
                    setPadding(0, dp(3), 0, 0)
                })
                card.addView(TextView(this).apply {
                    text = if (skin.index >= 4) "爱莉希雅" else "希儿"
                    textSize = 7f
                    setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                })
                row.addView(card, LinearLayout.LayoutParams(0, dp(66), 1f).apply {
                    marginStart = dp(3)
                    marginEnd = dp(3)
                    topMargin = dp(3)
                    bottomMargin = dp(3)
                })
            }
            if (pair.size == 1) {
                row.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
            }
            grid.addView(row)
        }
        scroll.addView(grid)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        overlay.addView(root, FrameLayout.LayoutParams(dp(340), dp(300), Gravity.CENTER))
        (binding.root as ViewGroup).addView(overlay, ViewGroup.LayoutParams(-1, -1))
        skinOverlay = overlay
    }

    private fun dismissSkinPicker() {
        skinOverlay?.let { (binding.root as ViewGroup).removeView(it) }
        skinOverlay = null
    }

    private fun setScreenBrightness(value: Float) {
        window.attributes = window.attributes.apply {
            screenBrightness = value.coerceIn(0.01f, 1f)
        }
    }

    @Suppress("UNUSED_PARAMETER")
    private fun enterStandby(_reason: String) {
        if (prefs.petMode) return
        uiHandler.removeCallbacks(standbyAction)
        uiState = "STANDBY"
        setScreenBrightness(0.18f)
        binding.tvMode?.text = "待机 · 轻触唤醒"
        binding.standbyTouchArea?.isClickable = true
        if (::spine.isInitialized && Gdx.app != null) {
            Gdx.app.postRunnable { spine.playIdle() }
        }
    }

    private fun enterListening(trigger: String, announce: String? = null) {
        if (prefs.petMode) {
            petTap()
            return
        }
        if (uiState == "LISTENING" && recording) return
        uiHandler.removeCallbacks(standbyAction)
        uiState = "LISTENING"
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
            binding.tvMode?.text = "PET · 轻触互动"
            Toast.makeText(this, "已进入离线桌宠", Toast.LENGTH_SHORT).show()
        } else {
            enterStandby("pet-off")
            Toast.makeText(this, "已回到在线模式", Toast.LENGTH_SHORT).show()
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
        "我在。今天想先做哪件事？" to "SPEAK",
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
        "昙花一现，死生有序。" to "THINK",
        "布洛妮娅姐姐……啊，没什么。" to "THINK",
        "再试一次吧，我等你。" to "SPEAK",
        "无论多远，我都会回来。" to "HAPPY",
        "开始了，我陪你看着。" to "SPEAK",
        "有新的动静。" to "WAVE",
        "看到了。" to "SPEAK",
        "别慌，我在。" to "SPEAK"
    )
    private var petIndex = 0

    private fun petTap() {
        if (!prefs.petMode) return
        val (line, mood) = petLines[petIndex % petLines.size]
        petIndex++
        binding.tvDialog.text = line
        binding.tvDialog.visibility = View.VISIBLE
        setMood(mood)
        speak(line)
        Log.d("SeeleAgest", "pet tap: $line")
    }


    private fun toggleWake() {
        if (prefs.petMode) {
            Toast.makeText(this, "PET 模式请先关闭离线桌宠", Toast.LENGTH_SHORT).show()
            return
        }
        val enable = !prefs.wakeEnabled
        prefs.wakeEnabled = enable
        prefs.wakeAutoDisabled = false
        if (enable) {
            startWakeService()
            Toast.makeText(this, "唤醒已开", Toast.LENGTH_SHORT).show()
        } else {
            stopWakeService()
            Toast.makeText(this, "唤醒已关", Toast.LENGTH_SHORT).show()
        }
    }

    @Suppress("DEPRECATION")
    private fun applyImmersive() {
        window.decorView.systemUiVisibility = (
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                or View.SYSTEM_UI_FLAG_FULLSCREEN
                or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            )
    }

    /** ????宸︿晶鍐??璁╁????樻捣锛岃????????????浠嶉摵婊℃暣灞???*/
    private fun applyContentInsets() {
        ViewCompat.setOnApplyWindowInsetsListener(binding.root) { _, insets ->
            val density = resources.displayMetrics.density
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
            )
            val left = bars.left + (6 * density).toInt()
            binding.contentPanel?.setPaddingRelative(
                left,
                (4 * density).toInt(),
                0,
                (14 * density).toInt()
            )
            insets
        }
        ViewCompat.requestApplyInsets(binding.root)
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) applyImmersive()
    }

    private fun toggleTopMenu() {
        if (menuOverlay != null) {
            dismissMenu()
        } else {
            showTopMenu()
        }
    }

    private fun initWatch() {
        watch = WatchBleClient(
            this,
            onState = { state -> watchState = state },
            onWake = { runOnUiThread { enterListening("audio") } }
        )
        if (Build.VERSION.SDK_INT >= 31 &&
            (ContextCompat.checkSelfPermission(this, Manifest.permission.BLUETOOTH_SCAN) != PackageManager.PERMISSION_GRANTED ||
                ContextCompat.checkSelfPermission(this, Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED)
        ) {
            requestPermissions(
                arrayOf(Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT),
                1003
            )
        } else {
            watch?.start()
        }
    }

    private fun showTopMenu() {
        if (isFinishing || isDestroyed) return
        val b = PopupMenuBinding.inflate(layoutInflater)
        val density = resources.displayMetrics.density
        val width = (200 * density).toInt()
        val height = minOf(
            (260 * density).toInt(),
            (resources.displayMetrics.heightPixels * 0.72f).toInt()
        )

        b.tvMenuName.text = prefs.displayName
        applyAvatar(b.ivMenuAvatar)
        b.tvMenuSubtitle.text = "希儿本地终端"
        b.rowSkin.text = "当前皮肤 · ${SpineSkins.byIndex(prefs.skinIndex).name}"
        b.rowScene.text = "场景 · ${SceneMode.byId(prefs.sceneMode).label}"
        b.rowScene.setOnClickListener {
            dismissMenuThen { showSceneDialog() }
        }
        b.rowFocus.text = focusLabel()
        b.rowFocus.setOnClickListener {
            dismissMenuThen { showFocusDialog() }
        }
        b.rowLocalMemory.text = if (LocalMemory.prompt(this).isBlank()) {
            "本地记忆 · 查看"
        } else {
            "本地记忆 · 已保存"
        }
        b.rowLocalMemory.setOnClickListener {
            dismissMenuThen { showLocalMemoryDialog() }
        }
        b.rowWake.text = "唤醒 · ${if (prefs.wakeEnabled) "开" else "关"}"
        b.rowWake.setTextColor(
            ContextCompat.getColor(this, if (prefs.wakeEnabled) R.color.green else R.color.muted)
        )
        b.rowPet.text = "离线桌宠 · ${if (prefs.petMode) "开" else "关"}"
        b.rowPet.setTextColor(
            ContextCompat.getColor(this, if (prefs.petMode) R.color.ice else R.color.muted)
        )
        b.rowWatch.text = "手表 · $watchState"
        b.rowWatch.setTextColor(
            ContextCompat.getColor(this, if (watchState == "已连接") R.color.green else R.color.muted)
        )
        b.rowWatch.setOnClickListener {
            dismissMenuThen {
                if (watch?.hasPermission() == false && Build.VERSION.SDK_INT >= 31) {
                    requestPermissions(
                        arrayOf(Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT),
                        1003
                    )
                } else if (watchState == "已连接") {
                    watch?.stop()
                } else {
                    watch?.start()
                }
            }
        }
        b.tvPopupVersion.text = "v${AppInfo.shortVersion} 查看更新"

        b.tvHomepage.setOnClickListener {
            dismissMenuThen { showProfile() }
        }
        b.rowListen.setOnClickListener {
            dismissMenuThen { enterListening("menu") }
        }
        b.rowTest.setOnClickListener {
            dismissMenuThen { sendTest() }
        }
        b.rowConnect.setOnClickListener {
            dismissMenuThen { showSettings() }
        }
        b.rowSkin.setOnClickListener {
            dismissMenuThen { showSkinPicker() }
        }
        b.rowWake.setOnClickListener {
            dismissMenuThen { toggleWake() }
        }
        b.rowPet.setOnClickListener {
            dismissMenuThen { togglePetMode() }
        }
        b.rowMemory.setOnClickListener {
            dismissMenuThen {
                memory.clear()
                binding.tvDialog.visibility = View.GONE
                Toast.makeText(this, "对话记忆已清空", Toast.LENGTH_SHORT).show()
            }
        }
        b.rowHelp.setOnClickListener {
            dismissMenuThen { showDoc("使用说明", "HELP.md") }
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
        b.rowLock.setOnClickListener {
            dismissMenuThen { enterKiosk() }
        }
        b.tvPopupVersion.setOnClickListener {
            dismissMenuThen { showDoc("更新日志", "CHANGELOG.md") }
        }

        // ??Activity 鍐呯??overlay锛屼笉鍐嶅紑 PopupWindow??
        // PopupWindow ????绔??獥鍙ｏ紝鎵撳紑鏃朵細璁╁崕涓虹殑 display cutout 閲嶆柊鍙?????
        val card = b.root
        card.isClickable = true
        card.elevation = 10f * density

        val overlay = FrameLayout(this).apply {
            isClickable = true
            setBackgroundColor(android.graphics.Color.TRANSPARENT)
            setOnClickListener { dismissMenu() }
        }

        val buttonLoc = IntArray(2)
        val rootLoc = IntArray(2)
        binding.btnMenu.getLocationOnScreen(buttonLoc)
        binding.root.getLocationOnScreen(rootLoc)
        val x = (buttonLoc[0] - rootLoc[0]).coerceAtLeast(0)
        val y = buttonLoc[1] - rootLoc[1] + binding.btnMenu.height + (4 * density).toInt()
        val maxX = (binding.root.width - width).coerceAtLeast(0)
        val maxY = (binding.root.height - height).coerceAtLeast(0)
        val params = FrameLayout.LayoutParams(width, height).apply {
            leftMargin = x.coerceAtMost(maxX)
            topMargin = y.coerceAtMost(maxY)
        }
        overlay.addView(card, params)
        (binding.root as ViewGroup).addView(
            overlay,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        menuOverlay = overlay
    }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        if (skinOverlay != null) {
            dismissSkinPicker()
        } else if (menuOverlay != null) {
            dismissMenu()
        } else {
            super.onBackPressed()
        }
    }

    private fun dismissMenu() {
        menuOverlay?.let { (binding.root as ViewGroup).removeView(it) }
        menuOverlay = null
    }

    private inline fun dismissMenuThen(action: () -> Unit) {
        dismissMenu()
        action()
    }

    private var profileAvatar: android.widget.ImageView? = null
    private var profileName: android.widget.TextView? = null
    private var profileSignature: android.widget.TextView? = null

    private fun showProfile() {
        val pad = (18 * resources.displayMetrics.density).toInt()
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.TOP
            setPadding(pad, (pad * 0.25f).toInt(), pad, pad)
        }
        val avatar = android.widget.ImageView(this).apply {
            setImageResource(R.drawable.avatar_profile)
            contentDescription = "头像"
            scaleType = android.widget.ImageView.ScaleType.CENTER_CROP
            setOnClickListener { showAvatarPicker() }
        }
        applyAvatar(avatar)
        profileAvatar = avatar
        box.addView(avatar, LinearLayout.LayoutParams((76 * resources.displayMetrics.density).toInt(), (76 * resources.displayMetrics.density).toInt()))

        val info = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding((14 * resources.displayMetrics.density).toInt(), 0, 0, 0)
        }
        val name = TextView(this).apply {
            text = prefs.displayName
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 20f
            setOnClickListener { editProfile() }
        }
        profileName = name
        info.addView(name)
        val signature = TextView(this).apply {
            text = "非官方个人项目，仅本机使用。能给建议，但不代打。"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 11f
            setPadding(0, (5 * resources.displayMetrics.density).toInt(), 0, 0)
            setOnClickListener { editProfile() }
        }
        profileSignature = signature
        info.addView(signature)
        info.addView(TextView(this).apply {
            text = AppInfo.versionLabel
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, (3 * resources.displayMetrics.density).toInt(), 0, 0)
        })
        box.addView(info)

        AlertDialog.Builder(this)
            .setTitle("主页")
            .setView(box)
            .setPositiveButton("知道了", null)
            .setNeutralButton("说明") { _, _ -> showDoc("使用说明", "HELP.md") }
            .create()
            .also { d ->
                d.setOnShowListener {
                    d.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
                    val w = (resources.displayMetrics.widthPixels * 0.75f).toInt()
                    d.window?.setLayout(w, android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                }
                d.show()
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
        if (bmp != null) view.setImageBitmap(bmp) else view.setImageResource(R.drawable.avatar_profile)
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
        val scroll = ScrollView(this).apply { addView(roots) }
        val dialog = AlertDialog.Builder(this)
            .setTitle("选择头像")
            .setView(scroll)
            .setNeutralButton("说明") { _, _ -> pickAvatar() }
            .setNegativeButton("取消", null)
            .create()
        dismissAvatarDialog = dialog
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            val w = (430 * resources.displayMetrics.density).toInt()
            dialog.window?.setLayout(w, android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
    }

    private var dismissAvatarDialog: AlertDialog? = null

    private fun pickAvatar() {
        val intent = Intent(Intent.ACTION_GET_CONTENT).apply {
            type = "image/*"
            addCategory(Intent.CATEGORY_OPENABLE)
        }
        startActivityForResult(Intent.createChooser(intent, "选择图片"), 2002)
    }

    private fun editProfile() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(14), dp(20), dp(14))
        }
        root.addView(TextView(this).apply {
            text = "编辑资料"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
            setPadding(0, 0, 0, dp(8))
        })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
        })
        val nameInput = EditText(this).apply {
            setText(prefs.displayName)
            setSingleLine()
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            hint = "请输入名字"
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(10), dp(4), dp(10), dp(4))
            setSelection(text.length)
        }
        root.addView(nameInput, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(4) })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(10), 0, 0)
        })
        val signatureInput = EditText(this).apply {
            setText(prefs.signature)
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            hint = "请输入签名"
            gravity = Gravity.TOP or Gravity.START
            minLines = 3
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(10), dp(6), dp(10), dp(6))
        }
        root.addView(signatureInput, LinearLayout.LayoutParams(-1, dp(92)).apply { topMargin = dp(4) })
        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.END
            setPadding(0, dp(12), 0, 0)
        }
        val cancel = Button(this).apply {
            text = "取消"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setBackgroundResource(R.drawable.bg_button)
        }
        val save = Button(this).apply {
            text = "保存"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            setBackgroundResource(R.drawable.bg_button)
        }
        actions.addView(cancel, LinearLayout.LayoutParams(dp(88), dp(40)).apply { marginEnd = dp(8) })
        actions.addView(save, LinearLayout.LayoutParams(dp(88), dp(40)))
        root.addView(actions)

        val dialog = Dialog(this)
        dialog.setContentView(root)
        cancel.setOnClickListener { dialog.dismiss() }
        save.setOnClickListener {
            prefs.displayName = nameInput.text.toString()
            prefs.signature = signatureInput.text.toString()
            profileName?.text = prefs.displayName
            profileSignature?.text = "非官方个人项目，仅本机使用。"
            dialog.dismiss()
        }
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(460), android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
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
        Gdx.gl.glClearColor(0.047f, 0.071f, 0.125f, 1f)
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT)
        val delta = Gdx.graphics.deltaTime.coerceAtMost(1f / 20f)
        spine.advance(delta)

        viewport.apply()
        val g = gradient ?: ShapeRenderer().also { gradient = it }
        val gc = gradientCamera ?: OrthographicCamera().also { gradientCamera = it }
        val surfaceW = Gdx.graphics.width.toFloat()
        val surfaceH = Gdx.graphics.height.toFloat()
        gc.setToOrtho(false, surfaceW, surfaceH)
        gc.update()
        // 瑕嗙洊鏁翠釜 GLSurfaceView锛屽???FitViewport 鐨勫???letterbox??
        // 杩欐牱瑙掕??鑳屾櫙鍜屽乏渚т簨浠跺????????涓嶄細鍑虹幇鑹插??鐣欑???
        Gdx.gl.glViewport(0, 0, Gdx.graphics.width, Gdx.graphics.height)
        val bg = uiBg
        if (bg != null) {
            batch.projectionMatrix = gc.combined
            batch.begin()
            batch.draw(bg, 0f, 0f, surfaceW, surfaceH)
            batch.end()
        }
        g.projectionMatrix = gc.combined
        Gdx.gl.glEnable(GL20.GL_BLEND)
        Gdx.gl.glBlendFunc(GL20.GL_SRC_ALPHA, GL20.GL_ONE_MINUS_SRC_ALPHA)
        g.begin(ShapeRenderer.ShapeType.Filled)
        if (bg != null) {
            g.setColor(0.018f, 0.028f, 0.055f, 0.46f)
            g.rect(0f, 0f, surfaceW, surfaceH)
        } else {
            g.rect(
                0f, 0f, surfaceW, surfaceH,
                gradientBottom, gradientBottom, gradientTop, gradientTop
            )
        }
        g.end()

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
            val skin = SpineSkins.byIndex(prefs.skinIndex)
            val fitTop = VIEW_H * 0.965f
            val fitHeight = VIEW_H * 0.84f * skin.fitFactor
            spine.fitTo(
                viewport.worldWidth * 0.84f,
                fitTop - fitHeight,
                fitHeight,
                viewport.worldWidth * 1.10f
            )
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
            val density = resources.displayMetrics.density
            if (ev.x < 80 * density && ev.y < 42 * density) {
                toggleTopMenu()
                return true
            }
        }
        return super.dispatchTouchEvent(ev)
    }

    override fun onResume() {
        super.onResume()
        AppState.foreground = true
        VolumeKeeper.enforce(this)
        if (!prefs.petMode) startAssistant()
        updateStatus()
        if (watchState == "已连接") watch?.start()
        statusHandler.removeCallbacks(statusTick)
        statusHandler.postDelayed(statusTick, 15_000L)
    }

    override fun onPause() {
        AppState.foreground = false
        statusHandler.removeCallbacks(statusTick)
        watch?.stop()
        super.onPause()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        handleWakeIntent(intent)
    }

    private fun handleWakeIntent(intent: Intent?) {
        if (intent == null) return
        if (intent.getBooleanExtra("listen", false)) {
            binding.root.postDelayed({
                enterListening("notification")
                Toast.makeText(this, "正在聆听…", Toast.LENGTH_SHORT).show()
            }, 400)
            return
        }
        if (intent.getBooleanExtra("status", false)) {
            binding.root.postDelayed({
                val text = DeviceStatus.speakable(this)
                binding.tvDialog.text = text
                binding.tvDialog.visibility = View.VISIBLE
                setMood("SPEAK")
                speak(text)
            }, 400)
            return
        }
        if (!intent.getBooleanExtra("wake", false)) return
        binding.root.postDelayed({
            enterListening("audio")
            Toast.makeText(this, "正在聆听…", Toast.LENGTH_SHORT).show()
        }, 400)
    }

    override fun onDestroy() {
        // ??鍑鸿矾??????浠?????澶勫紓甯搁兘涓嶅簲璁╂暣????????穿鎺???
        runCatching { scope.cancel() }
        runCatching { focusHandler.removeCallbacksAndMessages(null) }
        runCatching { client.close() }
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
    private val statusHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val statusTick = object : Runnable {
        override fun run() {
            if (!prefs.petMode) {
                updateStatus()
                val snap = DeviceStatus.snapshot(this@MainActivity)
                autoSceneTick()
                autoPowerTick(snap)
                // 闊抽噺鎭掑畾 50%锛氬墠鍙版瘡 15 绉掓牎??ｄ????
                VolumeKeeper.enforce(this@MainActivity)
                if (uiState == "STANDBY" && !recording) {
                    val alerts = DeviceStatus.check(this@MainActivity, prefs)
                    if (alerts.isNotEmpty()) DeviceStatus.publish(this@MainActivity, alerts)
                }
                runCatching { showBriefingIfNeeded() }
            }
            statusHandler.postDelayed(this, 15_000L)
        }
    }

    private fun updateStatus() {
        runCatching {
            val snap = DeviceStatus.snapshot(this)
            val speed = DeviceStatus.speed()
            binding.tvTempStatus?.text = if (snap.tempC > 0f) {
                String.format(java.util.Locale.US, "%.0f°C", snap.tempC)
            } else "--"
            binding.tvBatteryStatus?.text = if (snap.battery >= 0) "${snap.battery}%" else "--"
            binding.tvNetStatus?.text = "↓${speed.down}"
            binding.tvWeatherStatus?.text = prefs.weatherSummary.ifBlank { prefs.weatherCity }
            val next = ReminderCenter.next(this)
            binding.tvReminderStatus?.text = if (next != null) ReminderCenter.format(next.at) else ""
            binding.weatherCell?.setOnClickListener { showWeatherDialog() }
            binding.reminderCell?.setOnClickListener { showReminderDialog() }
        }
        if (prefs.petMode) {
            binding.tvStatus.text = "PET · 离线"
            binding.tvStatus.setTextColor(ContextCompat.getColor(this, R.color.ice))
            binding.tvBase.text = ""
            return
        }
        binding.tvStatus.text = ""
        binding.tvStatus.setTextColor(ContextCompat.getColor(this, R.color.muted))
        binding.tvBase.text = bridgeLabel()
        binding.tvStatus.setOnClickListener { showSettings() }
        binding.tvBase.setOnClickListener { showSettings() }
        scope.launch {
            val ok = runCatching { kotlinx.coroutines.withTimeoutOrNull(2500) { client.health() } ?: false }.getOrDefault(false)
            binding.tvStatus.text = if (ok) "桥 · 已连接" else "桥 · 未连接"
            binding.tvStatus.setTextColor(
                ContextCompat.getColor(this@MainActivity, if (ok) R.color.green else R.color.rose)
            )
            binding.tvBase.text = bridgeLabel()
            val snap = DeviceStatus.snapshot(this@MainActivity)
            val now = System.currentTimeMillis()
            val retryOnWifi = snap.online && snap.network == "Wi-Fi" &&
                WifiInfo.isHome(this@MainActivity, prefs) && now - lastBridgeTryAt > 60_000L
            if (!ok && (!discoveryTried || retryOnWifi)) {
                discoveryTried = true
                lastBridgeTryAt = now
                scope.launch {
                    val found = BridgeDiscovery.discover()
                    if (found != null && found != prefs.baseUrl) {
                        prefs.baseUrl = found
                        client.close()
                        client = BridgeClient(prefs.baseUrl, prefs.token)
                        restartAssistant()
                    }
                    updateStatus()
                }
            }
        }
    }

    private fun bridgeLabel(): String {
        val raw = prefs.baseUrl
        return runCatching {
            val u = android.net.Uri.parse(raw)
            val host = u.host ?: raw.removePrefix("http://").removePrefix("https://")
            val port = if (u.port > 0) ":" + u.port else ""
            "$host$port"
        }.getOrDefault(raw)
    }

    private fun sendTest() {
        if (prefs.petMode) {
            Toast.makeText(this, "PET 模式下不发送事件", Toast.LENGTH_SHORT).show()
            return
        }
        scope.launch {
            val ok = runCatching {
                client.mock("dragon.end", "一条龙完成")
            }.getOrDefault(false)
            Toast.makeText(
                this@MainActivity,
                if (ok) "已发送" else "发送失败",
                Toast.LENGTH_SHORT
            ).show()
        }
    }

    private fun initVoice() {
        val skin = SpineSkins.byIndex(prefs.skinIndex)
        val base = GptSoVitsEngine(
            this,
            prefs.baseUrl,
            prefs.token,
            SystemTtsEngine(this, skin.voicePitch, skin.voiceSpeed),
            offline = prefs.petMode,
            pitch = skin.voicePitch,
            speed = skin.voiceSpeed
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

    private fun setSpeakingOnly(on: Boolean) {
        if (::spine.isInitialized && Gdx.app != null) {
            Gdx.app.postRunnable { spine.setSpeaking(on) }
        }
    }

    private fun sayLine() {
        setMood("SPEAK")
        speak("我在这里。")
    }

    private fun startListening() {
        if (prefs.petMode) {
            Toast.makeText(this, "PET 模式请先关闭离线桌宠", Toast.LENGTH_SHORT).show()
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
        WakeBus.muted = true
        if (WakeWordService.isRunning) stopWakeService()
        WavRecorder.reset()
        binding.tvDialog.visibility = View.GONE
        Toast.makeText(this, "录音 5 秒，请说话", Toast.LENGTH_SHORT).show()
        audioExecutor.execute {
            val deadline = System.currentTimeMillis() + 1500
            while ((WakeWordService.isRunning || !WakeWordService.micReleased) && System.currentTimeMillis() < deadline) {
                Thread.sleep(20)
            }
            val wav = WavRecorder.record(5)
            runOnUiThread { handleWav(wav) }
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 1003) {
            if (grantResults.all { it == PackageManager.PERMISSION_GRANTED }) watch?.start()
            return
        }
        if (requestCode == 1001) {
            recording = false
            val ok = grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED
            Toast.makeText(
                this,
                if (ok) "已发送" else "发送失败",
                Toast.LENGTH_SHORT
            ).show()
        }
    }

    private fun handleWav(wav: ByteArray?) {
        if (wav == null) {
            recording = false
            WakeBus.muted = false
            Toast.makeText(this, "没有录到声音", Toast.LENGTH_SHORT).show()
            restartWakeIfNeeded()
            scheduleStandby(2000L)
            return
        }
        scope.launch {
            // 璇嗗???:asr ????杩涚▼鎵??锛沄osk 鍘熺敓宕╂簝????缁撴????ヨ繘绋??紝涓嶄細??鍑哄簲鐢???
            val text = AsrIpc.transcribe(this@MainActivity, wav)
            if (text == null) {
                binding.tvDialog.text = "没听清，再说一次？"
                binding.tvDialog.visibility = View.VISIBLE
                setMood("SPEAK")
                speak("我在这里。")
            } else {
                LocalMemory.capture(this@MainActivity, text)
                Toast.makeText(this@MainActivity, "已记住", Toast.LENGTH_SHORT).show()
                val local = runCatching { handleLocalIntent(text) }.getOrNull()
                if (local != null) {
                    binding.tvDialog.text = "你：$text\n$local"
                    binding.tvDialog.visibility = View.VISIBLE
                    setMood("SPEAK")
                    speak(local)
                } else {
                    val ctx = AgentContext(
                        recentEvents = EventRepository.events.value.take(5).map {
                            "${it.event}: ${it.message}"
                        } + listOfNotNull(
                            DeviceStatus.summary(this@MainActivity),
                            prefs.mihoyoRoster.ifBlank { null }
                        ),
                        history = memory.snapshot(),
                        memory = LocalMemory.prompt(this@MainActivity),
                        character = SpineSkins.currentCharacter(prefs)
                    )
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
                    memory.addUser(text)
                    memory.addAssistant(reply.text)
                    Log.d(
                        "SeeleAgest",
                        "agent source=${reply.source} history=${ctx.history.size} len=${reply.text.length}"
                    )
                    binding.tvDialog.text = "你：$text\n${reply.text}"
                    binding.tvDialog.visibility = View.VISIBLE
                    setMood(reply.mood)
                    speak(reply.text)
                }
            }
            recording = false
        }
    }

    /**
     * 寰呮??????鐨勬湰鍦版寚浠わ細澶╂皵銆佹彁閱??????娓╁??缃戠粶銆佹??????闊抽????
     * 鍛戒腑杩斿洖???鐨勫洖澶嶏紝??????????null 浜ょ??DeepSeek??
     */
    private suspend fun handleLocalIntent(text: String): String? {
        val t = text.trim()
        if (t.isBlank()) return null

        if (t.contains("天气")) {
            VolumeKeeper.enforce(this)
            return "完成"
        }
        if (t.contains("天气") || t.contains("天气") || t.contains("天气") ||
            t.contains("天气") || t.contains("天气")
        ) {
            return DeviceStatus.speakable(this)
        }
        if (t.contains("天气") || t.contains("天气") || t.contains("天气") ||
            t.contains("天气")
        ) {
            val city = extractCity(t)
            val result = Weather.fetch(city)
            return result.fold(
                onSuccess = {
                    prefs.weatherCity = city
                    prefs.weatherSummary = ""
                    Weather.speech(it)
                },
                onFailure = { "请求失败" }
            )
        }
        if (t.contains("天气") || t.contains("天气") || t.contains("天气")) {
            val parsed = parseReminder(t)
                ?: return "完成"
            ReminderCenter.add(this, parsed.first, parsed.second)
            return "完成"
        }
        if (t.contains("天气") || t.contains("天气") || t.contains("天气")) {
            return "完成" + java.text.SimpleDateFormat(
                "HH:mm",
                java.util.Locale.getDefault()
        ).format(java.util.Date()) + "。"
        }
        return null
    }

    private fun extractCity(text: String): String {
        val m = Regex("(.+)").find(text)
        val stop = setOf("今天", "明天", "现在", "这里", "外面", "查一下", "看看", "天气")
        val city = m?.groupValues?.get(1)?.trim().orEmpty()
        if (city.length in 2..4 && city !in stop) return city
        val m2 = Regex("(.+)").find(text)
        val city2 = m2?.groupValues?.get(1)?.trim().orEmpty()
        if (city2.length in 2..4 && city2 !in stop) return city2
        return prefs.weatherCity
    }

    private fun parseReminder(text: String): Pair<Long, String>? {
        val now = System.currentTimeMillis()
        Regex("(.+)").find(text)?.let { m ->
            val n = parseCnInt(m.groupValues[1]) ?: return@let
            val what = m.groupValues[2].trim().ifBlank { "提醒" }
            return (now + n * 60_000L) to what
        }
        Regex("(.+)").find(text)?.let { m ->
            val n = parseCnInt(m.groupValues[1]) ?: return@let
            val what = m.groupValues[2].trim().ifBlank { "提醒" }
            return (now + n * 60_000L) to what
        }
        Regex("(.+)").find(text)?.let { m ->
            val n = parseCnInt(m.groupValues[1]) ?: return@let
            val what = m.groupValues[2].trim().ifBlank { "提醒" }
            return (now + n * 3_600_000L) to what
        }
        Regex("(.+)").find(text)?.let { m ->
            val day = m.groupValues[1]
            val hour = m.groupValues[2].toIntOrNull() ?: return@let
            val minute = m.groupValues[3].toIntOrNull() ?: 0
            if (hour > 23 || minute > 59) return@let
            val cal = java.util.Calendar.getInstance()
            cal.set(java.util.Calendar.HOUR_OF_DAY, hour)
            cal.set(java.util.Calendar.MINUTE, minute)
            cal.set(java.util.Calendar.SECOND, 0)
            cal.set(java.util.Calendar.MILLISECOND, 0)
            if (day == "明天") cal.add(java.util.Calendar.DAY_OF_MONTH, 1)
            if (cal.timeInMillis <= now) cal.add(java.util.Calendar.DAY_OF_MONTH, 1)
            val what = m.groupValues[4].trim().ifBlank { "提醒" }
            return cal.timeInMillis to what
        }
        return null
    }

    private fun parseCnInt(raw: String): Int? {
        raw.toIntOrNull()?.let { return it }
        val map = mapOf('一' to 1, '二' to 2, '两' to 2, '三' to 3, '四' to 4, '五' to 5,
                        '六' to 6, '七' to 7, '八' to 8, '九' to 9)
        if (raw == "十") return 10
        if (raw.startsWith("十")) {
            val ones = raw.getOrNull(1)?.let { map[it] } ?: 0
            return 10 + ones
        }
        if (raw.endsWith("十")) return (map[raw.first()] ?: return null) * 10
        val idx = raw.indexOf('十')
        if (idx > 0) {
            val tens = map[raw[idx - 1]] ?: return null
            val ones = raw.getOrNull(idx + 1)?.let { map[it] } ?: 0
            return tens * 10 + ones
        }
        return map[raw.firstOrNull() ?: return null]
    }

    private fun assistantName(): String = SpineSkins.characterName(prefs)

    private fun showBriefingIfNeeded() {
        val period = Briefing.due(this) ?: return
        Briefing.mark(prefs, period)
        val text = Briefing.build(this, prefs, period)
        binding.tvDialog.text = text
        binding.tvDialog.visibility = View.VISIBLE
        setMood("SPEAK")
        speak(text)
    }

    private fun showSceneDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(14), dp(20), dp(14))
        }
        root.addView(TextView(this).apply {
            text = "选择场景"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
        })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(3), 0, dp(8))
        })
        val dialog = Dialog(this)
        for (mode in SceneMode.values()) {
            val b = Button(this).apply {
                text = mode.label
                isAllCaps = false
                textSize = 11f
                gravity = Gravity.START or Gravity.CENTER_VERTICAL
                setPadding(dp(12), 0, dp(12), 0)
                setTextColor(
                    ContextCompat.getColor(
                        this@MainActivity,
                        if (prefs.sceneMode == mode.id) R.color.gold else R.color.ink
                    )
                )
                setBackgroundResource(R.drawable.bg_button)
                setOnClickListener {
                    applyScene(mode)
                    dialog.dismiss()
                }
            }
            root.addView(b, LinearLayout.LayoutParams(-1, dp(40)).apply { topMargin = dp(6) })
        }
        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(460), ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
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
        Toast.makeText(this, "场景已切换", Toast.LENGTH_SHORT).show()
        if (uiState == "STANDBY") binding.tvMode?.text = "待机 · 轻触唤醒"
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
            Toast.makeText(this, "电量偏低，唤醒已关闭", Toast.LENGTH_SHORT).show()
        } else if (prefs.wakeAutoDisabled && (snap.charging || snap.battery >= 25)) {
            prefs.wakeAutoDisabled = false
            prefs.wakeEnabled = true
            startWakeService()
            Toast.makeText(this, "电量恢复，唤醒已重新开启", Toast.LENGTH_SHORT).show()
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
        if (left <= 0L) return "完成"
        val sec = left / 1000L
        return String.format(java.util.Locale.US, "%02d:%02d", sec / 60, sec % 60)
    }

    private fun showFocusDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(14), dp(20), dp(14))
        }
        root.addView(TextView(this).apply {
            text = "专注"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
        })
        root.addView(TextView(this).apply {
            text = if (focusEndAt > System.currentTimeMillis()) {
                "专注进行中"
            } else {
                "未开始"
            }
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(3), 0, dp(8))
        })
        val dialog = Dialog(this)
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        for (minutes in listOf(15, 25, 45, 60)) {
            val b = Button(this).apply {
                text = "${minutes} 分钟"
                isAllCaps = false
                textSize = 11f
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                setBackgroundResource(R.drawable.bg_button)
                setOnClickListener {
                    startFocus(minutes)
                    dialog.dismiss()
                }
            }
            row.addView(b, LinearLayout.LayoutParams(0, dp(38), 1f).apply {
                marginEnd = dp(5)
            })
        }
        root.addView(row)
        if (focusEndAt > System.currentTimeMillis()) {
            val stop = Button(this).apply {
                text = "停止专注"
                isAllCaps = false
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.rose))
                setBackgroundResource(R.drawable.bg_button)
                setOnClickListener {
                    stopFocus()
                    dialog.dismiss()
                }
            }
            root.addView(stop, LinearLayout.LayoutParams(-1, dp(38)).apply { topMargin = dp(8) })
        }
        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(460), ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
    }

    private fun startFocus(minutes: Int) {
        focusEndAt = System.currentTimeMillis() + minutes.coerceIn(1, 180) * 60_000L
        prefs.focusEndAt = focusEndAt
        scheduleFocusFinish()
        Toast.makeText(this, "专注已开始", Toast.LENGTH_SHORT).show()
        speak("我在这里。")
    }

    private fun stopFocus() {
        focusHandler.removeCallbacksAndMessages(null)
        focusEndAt = 0L
        prefs.focusEndAt = 0L
        Toast.makeText(this, "专注已停止", Toast.LENGTH_SHORT).show()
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
        speak(text)
    }

    private fun showLocalMemoryDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(12), dp(20), dp(12))
        }
        root.addView(TextView(this).apply {
            text = "本地记忆"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
        })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(2), 0, dp(6))
        })
        fun field(label: String, value: String): EditText {
            root.addView(TextView(this).apply {
                text = label
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 10f
                setPadding(0, dp(5), 0, 0)
            })
            val input = EditText(this).apply {
                setText(value)
                setSingleLine()
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                setBackgroundResource(R.drawable.bg_row)
                setPadding(dp(8), dp(2), dp(8), dp(2))
            }
            root.addView(input, LinearLayout.LayoutParams(-1, dp(36)).apply { topMargin = dp(2) })
            return input
        }
        val city = field("城市", prefs.memoryCity)
        val drink = field("饮品", prefs.memoryDrink)
        val sleep = field("睡眠", prefs.memorySleep)
        val focus = field("专注", prefs.memoryFocus)
        val note = field("备注", prefs.memoryNote)
        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.END
            setPadding(0, dp(8), 0, 0)
        }
        val clear = Button(this).apply {
            text = "清空"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.rose))
            setBackgroundResource(R.drawable.bg_button)
        }
        val save = Button(this).apply {
            text = "保存"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            setBackgroundResource(R.drawable.bg_button)
        }
        actions.addView(clear, LinearLayout.LayoutParams(dp(82), dp(36)).apply { marginEnd = dp(6) })
        actions.addView(save, LinearLayout.LayoutParams(dp(82), dp(36)))
        root.addView(actions)
        val dialog = Dialog(this)
        dialog.setContentView(root)
        clear.setOnClickListener {
            city.setText("")
            drink.setText("")
            sleep.setText("")
            focus.setText("")
            note.setText("")
        }
        save.setOnClickListener {
            prefs.memoryCity = city.text.toString()
            prefs.memoryDrink = drink.text.toString()
            prefs.memorySleep = sleep.text.toString()
            prefs.memoryFocus = focus.text.toString()
            prefs.memoryNote = note.text.toString()
            dialog.dismiss()
            Toast.makeText(this, "本地记忆已保存", Toast.LENGTH_SHORT).show()
        }
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(500), ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
    }

    private fun showWeatherDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(14), dp(20), dp(14))
        }
        root.addView(TextView(this).apply {
            text = "天气"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
        })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(3), 0, dp(8))
        })
        val cityInput = EditText(this).apply {
            setText(prefs.weatherCity)
            setSingleLine()
            hint = "输入城市名"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(10), dp(4), dp(10), dp(4))
            setSelection(text.length)
        }
        root.addView(cityInput, LinearLayout.LayoutParams(-1, dp(44)))
        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.END
            setPadding(0, dp(12), 0, 0)
        }
        val cancel = Button(this).apply {
            text = "取消"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setBackgroundResource(R.drawable.bg_button)
        }
        val query = Button(this).apply {
            text = "查询"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            setBackgroundResource(R.drawable.bg_button)
        }
        actions.addView(cancel, LinearLayout.LayoutParams(dp(88), dp(40)).apply { marginEnd = dp(8) })
        actions.addView(query, LinearLayout.LayoutParams(dp(88), dp(40)))
        root.addView(actions)

        val dialog = Dialog(this)
        dialog.setContentView(root)
        cancel.setOnClickListener { dialog.dismiss() }
        query.setOnClickListener {
            val city = cityInput.text.toString().trim()
            if (city.isBlank()) {
                Toast.makeText(this, "请先填写城市", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            prefs.weatherCity = city
            dialog.dismiss()
            fetchWeatherAndSpeak(city)
        }
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(460), ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
    }

    private fun fetchWeatherAndSpeak(city: String) {
        scope.launch {
            val result = Weather.fetch(city)
            val text = result.fold(
                onSuccess = { report ->
                    prefs.weatherCity = city.trim().ifBlank { prefs.weatherCity }
                    prefs.weatherSummary = ""
                    Weather.speech(report)
                },
                onFailure = { "请求失败" }
            )
            binding.tvDialog.text = text
            binding.tvDialog.visibility = View.VISIBLE
            setMood("SPEAK")
            speak(text)
        }
    }

    private fun showReminderDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(14), dp(20), dp(14))
        }
        root.addView(TextView(this).apply {
            text = "提醒"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
        })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(3), 0, dp(8))
        })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
        })
        val minuteInput = EditText(this).apply {
            inputType = InputType.TYPE_CLASS_NUMBER
            setText("10")
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(10), dp(4), dp(10), dp(4))
            setSelection(text.length)
        }
        root.addView(minuteInput, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(4) })
        root.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(10), 0, 0)
        })
        val textInput = EditText(this).apply {
            hint = "提醒内容"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(10), dp(4), dp(10), dp(4))
        }
        root.addView(textInput, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(4) })
        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.END
            setPadding(0, dp(12), 0, 0)
        }
        val cancel = Button(this).apply {
            text = "取消"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            setBackgroundResource(R.drawable.bg_button)
        }
        val create = Button(this).apply {
            text = "创建"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            setBackgroundResource(R.drawable.bg_button)
        }
        actions.addView(cancel, LinearLayout.LayoutParams(dp(88), dp(40)).apply { marginEnd = dp(8) })
        actions.addView(create, LinearLayout.LayoutParams(dp(88), dp(40)))
        root.addView(actions)

        val dialog = Dialog(this)
        dialog.setContentView(root)
        cancel.setOnClickListener { dialog.dismiss() }
        create.setOnClickListener {
            val minutes = minuteInput.text.toString().toIntOrNull()?.coerceIn(1, 24 * 60) ?: 10
            val what = textInput.text.toString().trim().ifBlank { "提醒" }
            val at = System.currentTimeMillis() + minutes * 60_000L
            ReminderCenter.add(this, at, what)
            val reply = "好，已记下。"
            binding.tvDialog.text = reply
            binding.tvDialog.visibility = View.VISIBLE
            setMood("SPEAK")
            speak(reply)
            dialog.dismiss()
        }
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(460), ViewGroup.LayoutParams.WRAP_CONTENT)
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
                "米游社登录失效了，需要重新扫码。"
            (s.contains("树脂") || s.contains("resin")) &&
                (s.contains("满") || s.contains("160") || s.contains("溢出")) ->
                "树脂满了，要现在去清吗？"
            s.contains("委托") && (s.contains("完成") || s.contains("done")) ->
                "委托完成了，记得去领奖励。"
            s.contains("派遣") || s.contains("expedition") ->
                "探索派遣完成了。"
            event.priority == "high" ->
                "出错了，要看看吗？"
            s.contains("reward") || s.contains("end") ->
                "完成了，辛苦了。"
            else ->
                "有新的动静。"
        }
    }

    private fun speak(text: String) {
        WakeBus.muted = true
        // 闊抽噺鎭掑畾 50%锛氶伩鍏嶅崕涓烘妸濯掍綋娴佽矾鐢卞埌 0 闊抽噺璁??锛屼篃涓嶅啀鎷?????
        VolumeKeeper.enforce(this)
        runCatching {
            val am = getSystemService(AUDIO_SERVICE) as AudioManager
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val request = android.media.AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT)
                    .setAudioAttributes(
                        android.media.AudioAttributes.Builder()
                            .setUsage(android.media.AudioAttributes.USAGE_ASSISTANT)
                            .setContentType(android.media.AudioAttributes.CONTENT_TYPE_SPEECH)
                            .build()
                    )
                    .build()
                am.requestAudioFocus(request)
            } else {
                @Suppress("DEPRECATION")
                am.requestAudioFocus(null, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT)
            }
        }
        voice.speak(
            text,
            onStart = {
                binding.tvMode?.text = "${assistantName()}说话中…"
                setSpeakingOnly(true)
            },
            onDone = {
                setSpeakingOnly(false)
                if (currentMood == "SPEAK") setMood("IDLE")
                WakeBus.muted = false
                restartWakeIfNeeded()
                if (uiState == "LISTENING" && listenAfterSpeech) {
                    listenAfterSpeech = false
                    binding.tvMode?.text = ""
                    startListening()
                } else if (uiState == "LISTENING") {
                    scheduleStandby(3500L)
                }
            }
        )
    }

    private fun showSettings() {
        val dialog = Dialog(this)
        val b = DialogSettingsBinding.inflate(layoutInflater)
        dialog.setContentView(b.root)

        b.tvSettingsVersion.text = AppInfo.shortVersion
        b.tvVersion.text = "v${AppInfo.shortVersion}"
        b.etBase.setText(prefs.baseUrl)
        b.etToken.setText(prefs.token)
        b.etHomeSsid.setText(prefs.homeSsid)
        b.btnUseCurrentSsid.setOnClickListener {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) !=
                PackageManager.PERMISSION_GRANTED
            ) {
                requestPermissions(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION), 1004)
                Toast.makeText(this, "请先授权定位权限", Toast.LENGTH_SHORT).show()
            } else {
                val ssid = WifiInfo.currentSsid(this)
                if (ssid == null) {
                    Toast.makeText(this, "读取不到当前 Wi-Fi", Toast.LENGTH_SHORT).show()
                } else {
                    b.etHomeSsid.setText(ssid)
                    Toast.makeText(this, "已填入当前 Wi-Fi", Toast.LENGTH_SHORT).show()
                }
            }
        }
        b.btnAutoBridge.setOnClickListener {
            b.btnAutoBridge.isEnabled = false
            b.btnAutoBridge.text = "搜索中…"
            scope.launch {
                val found = BridgeDiscovery.discover()
                b.btnAutoBridge.isEnabled = true
                b.btnAutoBridge.text = "自动发现"
                if (found != null) {
                    b.etBase.setText(found)
                    Toast.makeText(this@MainActivity, "已连接桥", Toast.LENGTH_SHORT).show()
                } else {
                    Toast.makeText(this@MainActivity, "已连接桥", Toast.LENGTH_SHORT).show()
                }
            }
        }
        b.tvMihoyoAccount.text = when {
            prefs.mihoyoCookie.isBlank() -> "账号：未登录"
            prefs.mihoyoCookieExpired -> "账号：登录已失效"
            else -> "账号：已登录"
        }
        b.etMihoyoUid.setText(prefs.mihoyoUid)
        b.etMihoyoServer.setText(MihoyoClient.normalizeServer(prefs.mihoyoServer, prefs.mihoyoUid))
        b.tvMihoyoStatus.text = buildString {
            append(prefs.mihoyoNote.ifBlank { "未绑定；官服 cn_gf01，B服 cn_qd01" })
            if (prefs.mihoyoRoster.isNotBlank()) {
                append("\n")
                append(prefs.mihoyoRoster)
            }
        }
        b.etKey.setText("")
        b.etKey.hint = if (prefs.deepseekKey.isNotBlank()) {
            "已保存；留空保持不变"
        } else {
            "sk-...（留空 = Mock 回复）"
        }

        b.btnCancelSettings.setOnClickListener { dialog.dismiss() }
        b.btnSaveSettings.setOnClickListener {
            saveSettings(b)
            dialog.dismiss()
        }
        b.btnClearMemory.setOnClickListener {
            memory.clear()
            binding.tvDialog.visibility = View.GONE
            Toast.makeText(this, "对话记忆已清空", Toast.LENGTH_SHORT).show()
        }
        b.btnLocalTts.visibility = View.GONE
        b.btnLocalTts.setOnClickListener {
            prefs.localTts = !prefs.localTts
            b.btnLocalTts.visibility = View.GONE
            if (::voice.isInitialized) {
                voice.shutdown()
                initVoice()
            }
            Toast.makeText(this, "语音模式已切换", Toast.LENGTH_SHORT).show()
        }
        b.btnMihoyoQr.setOnClickListener {
            showMihoyoQr(b)
        }
        b.btnMihoyoVerify.setOnClickListener {
            openMihoyoApp()
        }
        b.btnMihoyoFetch.setOnClickListener {
            val cookie = prefs.mihoyoCookie.trim()
            val uid = b.etMihoyoUid.text.toString().trim()
            val server = MihoyoClient.normalizeServer(
                b.etMihoyoServer.text.toString(),
                uid
            )
            b.etMihoyoServer.setText(server)
            prefs.mihoyoUid = uid
            prefs.mihoyoServer = server
            if (cookie.isBlank()) {
                b.tvMihoyoStatus.text = "请先填写 Cookie"
                return@setOnClickListener
            }
            b.tvMihoyoStatus.text = "读取中…"
            scope.launch {
                val result = mihoyo.fetchDailyNote(
                    cookie,
                    uid,
                    server,
                    prefs.mihoyoDeviceId
                )
                result.fold(
                    onSuccess = { note ->
                        prefs.mihoyoCookieExpired = false
                        val text = "树脂 ${note.resin}/160，" +
                                "委托 ${note.taskDone}/${note.taskTotal}，" +
                            "${note.expeditionDone}/${note.expeditionTotal}"
                        prefs.mihoyoNote = text
                        b.tvMihoyoStatus.text = text
                    },
                    onFailure = { e ->
                        if (e is MihoyoAuthExpired) {
                            prefs.mihoyoCookieExpired = true
                            b.tvMihoyoAccount.text = "账号：登录已失效，请重新扫码"
                            b.tvMihoyoStatus.text = "米游社登录已失效"
                            NotificationHelper.showMihoyoExpired(this@MainActivity)
                        } else if (e is MihoyoRiskControl) {
                            prefs.mihoyoRiskBlockedUntil =
                                System.currentTimeMillis() + 6 * 60 * 60 * 1000L
                            b.tvMihoyoStatus.text = e.message +
                                    "\n已暂停自动读取 6 小时，期间只允许手动刷新。"
                        } else {
                            b.tvMihoyoStatus.text = "读取失败：${e.message ?: "未知错误"}"
                        }
                    }
                )
            }
        }
        b.tvHelp.setOnClickListener { showDoc("使用说明", "HELP.md") }
        b.tvLegal.setOnClickListener { showDoc("法律与版权", "LEGAL.md") }
        b.tvPrivacy.setOnClickListener { showDoc("隐私说明", "PRIVACY.md") }
        b.tvChangelog.setOnClickListener { showDoc("更新日志", "CHANGELOG.md") }

        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            dialog.window?.setLayout(
                (resources.displayMetrics.widthPixels * 0.60f).toInt(),
                (resources.displayMetrics.heightPixels * 0.90f).toInt()
            )
        }
        dialog.show()
    }

    private fun openMihoyoApp() {
        val app = packageManager.getLaunchIntentForPackage("com.mihoyo.hyperion")
        if (app != null) {
            startActivity(app)
        } else {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.miyoushe.com/")))
        }
    }

    @Suppress("UNUSED_PARAMETER")
    private fun showMihoyoQr(_b: DialogSettingsBinding) {
        Toast.makeText(this, "请使用米游社 App 扫码登录", Toast.LENGTH_SHORT).show()
    }

    private fun qrBitmap(text: String, size: Int): Bitmap {
        val matrix = QRCodeWriter().encode(text, BarcodeFormat.QR_CODE, size, size)
        val bitmap = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        for (x in 0 until size) {
            for (y in 0 until size) {
                bitmap.setPixel(x, y, if (matrix[x, y]) Color.BLACK else Color.WHITE)
            }
        }
        return bitmap
    }

    private fun saveSettings(b: DialogSettingsBinding) {
        var base = b.etBase.text.toString().trim()
        if (base.isNotBlank() && !base.startsWith("http://") && !base.startsWith("https://")) {
            base = "http://$base"
        }
        prefs.baseUrl = base.ifBlank { Prefs.DEFAULT_BASE }
        prefs.token = b.etToken.text.toString().ifBlank { Prefs.DEFAULT_TOKEN }
        prefs.homeSsid = b.etHomeSsid.text.toString()
        val newKey = b.etKey.text.toString()
        if (newKey.isNotBlank()) prefs.deepseekKey = newKey
        prefs.mihoyoUid = b.etMihoyoUid.text.toString().trim()
        prefs.mihoyoServer = MihoyoClient.normalizeServer(
            b.etMihoyoServer.text.toString(),
            prefs.mihoyoUid
        )
        prefs.lastEventId = 0

        client.close()
        client = BridgeClient(prefs.baseUrl, prefs.token)
        voice.shutdown()
        initVoice()
        agent.shutdown()
        initAgent()
        EventRepository.clear()
        restartAssistant()
        updateStatus()
        Toast.makeText(this, "设置已保存", Toast.LENGTH_SHORT).show()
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
        val text = cleanDoc(raw)
        val pad = (18 * resources.displayMetrics.density).toInt()
        val tv = TextView(this).apply {
            this.text = text
            setTextSize(13f)
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setLineSpacing(4f, 1f)
            setPadding(pad, pad / 2, pad, pad / 2)
        }
        val scroll = ScrollView(this).apply { addView(tv) }
        val d = AlertDialog.Builder(this)
            .setTitle(title)
            .setView(scroll)
            .setPositiveButton("知道了", null)
            .create()
        d.setOnShowListener {
            d.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            d.window?.setLayout(
                (resources.displayMetrics.widthPixels * 0.72f).toInt(),
                (resources.displayMetrics.heightPixels * 0.84f).toInt()
            )
        }
        d.show()
    }

    private fun enterKiosk() {
        val dpm = getSystemService(Context.DEVICE_POLICY_SERVICE) as DevicePolicyManager
        if (dpm.isDeviceOwnerApp(packageName)) {
            startLockTask()
            Toast.makeText(this, "已进入终端锁定", Toast.LENGTH_SHORT).show()
        } else {
            Toast.makeText(
                this,
                "先执行：adb shell dpm set-device-owner com.seele.agest/.SeeleDeviceAdminReceiver",
                Toast.LENGTH_LONG
            ).show()
        }
    }

}
private const val VIEW_W = 600f
private const val VIEW_H = 820f














