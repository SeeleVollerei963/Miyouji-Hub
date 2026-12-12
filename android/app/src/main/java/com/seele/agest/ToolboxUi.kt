package com.seele.agest

import android.app.Activity
import android.app.AlertDialog
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import android.net.Uri
import android.provider.MediaStore
import androidx.core.content.FileProvider
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.core.content.ContextCompat
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.chinese.ChineseTextRecognizerOptions
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URI
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

/**
 * 手机端“工具箱”：驾驶舱、周报、语音剧场、中枢管家、语音待办。
 * 圣遗物截图评分/配装分享卡/截图问答在下一批接入 OCR 与分享。
 */
object ToolboxUi {
    private const val SP = "toolbox"
    private val stamp = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private val overlayStack = ArrayList<View>()
    private val overlays = HashMap<View, PageOverlay>()

    /** 返回键优先关闭最上层的二级页 overlay。 */
    fun closeTopOverlay(): Boolean {
        val container = overlayStack.lastOrNull() ?: return false
        val page = overlays[container] ?: return false
        if (page.onBackPressed?.invoke() == true) return true
        page.dismiss()
        return true
    }

    /** 锁定终端前把所有二级页 overlay 收掉，避免锁屏层被盖在下面。 */
    fun closeAllOverlays() {
        overlayStack.toList().forEach { c -> overlays[c]?.dismiss() }
        overlayStack.clear()
        overlays.clear()
    }

    private var toolboxDialog: PageOverlay? = null

    private fun dp(context: Context, value: Int): Int =
        (value * context.resources.displayMetrics.density).toInt()

    private fun ink(context: Context): Int = if (Theme.dark) 0xFFF3F7FF.toInt() else 0xFF16202C.toInt()

    private fun muted(context: Context): Int = if (Theme.dark) 0xFF8FA3BF.toInt() else 0xFF52627A.toInt()

    private fun accent(context: Context): Int = Theme.accent

    private fun cardBg(context: Context): android.graphics.drawable.Drawable {
        val holo = HoloMemoryPanelDrawable(context)
        if (Theme.dark) return holo
        val stroke = android.graphics.drawable.GradientDrawable().apply {
            setColor(0x00000000)
            cornerRadius = dp(context, 12).toFloat()
            setStroke(dp(context, 1), 0xFFB7C7D6.toInt())
        }
        return android.graphics.drawable.LayerDrawable(arrayOf(holo, stroke))
    }

    private fun label(context: Context, value: String, size: Float = 12f, color: Int = muted(context)): TextView =
        TextView(context).apply {
            text = value
            textSize = size
            setTextColor(color)
            setLineSpacing(0f, 1.12f)
        }

    private fun button(context: Context, value: String, onClick: () -> Unit): Button =
        Button(context).apply {
            text = value
            textSize = 11f
            setTextColor(accent(context))
            setBackgroundResource(R.drawable.bg_button)
            setPadding(dp(context, 10), 0, dp(context, 10), 0)
            setOnClickListener { onClick() }
        }

    private fun row(
        context: Context,
        title: String,
        subtitle: String,
        onClick: () -> Unit
    ): LinearLayout = LinearLayout(context).apply {
        orientation = LinearLayout.HORIZONTAL
        gravity = Gravity.CENTER_VERTICAL
        setPadding(dp(context, 12), dp(context, 10), dp(context, 12), dp(context, 10))
        setBackgroundResource(R.drawable.bg_card)
        isClickable = true
        isFocusable = true
        setOnClickListener { onClick() }

        addView(ImageView(context).apply {
            setImageResource(iconFor(title))
            setColorFilter(accent(context))
            setPadding(dp(context, 6), dp(context, 6), dp(context, 6), dp(context, 6))
            setBackgroundResource(R.drawable.bg_skin_meta)
        }, LinearLayout.LayoutParams(dp(context, 40), dp(context, 40)).apply {
            marginEnd = dp(context, 12)
        })

        val column = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            addView(label(context, title, 16f, Color.WHITE).apply {
                setTypeface(android.graphics.Typeface.DEFAULT_BOLD)
            })
            addView(label(context, subtitle, 10f, 0xB3C9D6E6.toInt()).apply {
                setPadding(0, dp(context, 3), 0, 0)
            })
        }
        addView(column, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))

        addView(TextView(context).apply {
            text = "›"
            textSize = 24f
            setTextColor(accent(context))
            setShadowLayer(6f, 0f, 0f, accent(context))
        })
    }

    private fun toolCard(context: Context, title: String, subtitle: String, onlineOnly: Boolean = false, onClick: () -> Unit): View {
        val blocked = onlineOnly && Offline.active
        val card = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            background = cardBg(context)
            if (blocked) alpha = 0.45f
            setPadding(dp(context, 12), dp(context, 8), dp(context, 10), dp(context, 8))
            isClickable = true
            isFocusable = true
            setOnClickListener {
                if (blocked) android.widget.Toast.makeText(context, "离线不可用，等电脑端恢复", android.widget.Toast.LENGTH_SHORT).show()
                else onClick()
            }
            stateListAnimator = android.animation.StateListAnimator()
        }
        val icon = ImageView(context).apply {
            setImageResource(iconFor(title))
            setColorFilter(if (Theme.dark) Color.parseColor("#9FD8F5") else 0xFF2C7A96.toInt())
            contentDescription = title
        }
        card.addView(icon, LinearLayout.LayoutParams(dp(context, 26), dp(context, 26)))
        card.addView(label(context, title, 13f, ink(context)).apply {
            setTypeface(Typeface.DEFAULT_BOLD)
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(context, 10) })
        card.addView(label(context, subtitle, 9f, if (Theme.dark) muted(context) else 0xFF3A475C.toInt()), LinearLayout.LayoutParams(-1, -2).apply {
            topMargin = dp(context, 4)
        })
        return card
    }

    private fun iconFor(title: String): Int = when {
        title.contains("驾驶舱") -> R.drawable.ic_tool_dashboard
        title.contains("养成") || title.contains("树脂") -> R.drawable.ic_tool_hourglass
        title.contains("圣遗物") || title.contains("评分") -> R.drawable.ic_tool_search
        title.contains("分享") -> R.drawable.ic_tool_card
        title.contains("周报") -> R.drawable.ic_tool_chart
        title.contains("剧场") || title.contains("语音") -> R.drawable.ic_tool_voice
        title.contains("桥") || title.contains("中枢") -> R.drawable.ic_tool_link
        title.contains("问答") -> R.drawable.ic_tool_chat
        else -> R.drawable.ic_tool_check
    }

    /**
     * 二级页容器：用 Activity 内 overlay 承载（和设置页/皮肤页同一套做法），
     * 不经过 Dialog 窗口，横屏挖孔列也能贴到物理边缘。对外接口尽量与原来的 AlertDialog 对齐。
     */
    class PageOverlay internal constructor(
        private val context: Context,
        val panel: View
    ) {
        private var host: FrameLayout? = null
        private var onShow: (() -> Unit)? = null
        private var onDismiss: (() -> Unit)? = null
        internal var onLayout: (() -> Unit)? = null
        /** 返回键优先走页面自己的回退逻辑（例如子页返回工具箱），返回 true 表示已处理。 */
        var onBackPressed: (() -> Boolean)? = null
        val isShowing: Boolean get() = host != null
        /** 横屏挖孔在左侧时，容器被反向平移的像素数；子内容据此补左边距。 */
        var cutoutInsetLeft: Int = 0
            private set

        fun setOnShowListener(l: () -> Unit) { onShow = l }
        fun setOnDismissListener(l: () -> Unit) { onDismiss = l }

        fun setPanelSize(w: Int, h: Int, gravity: Int) {
            val lp = panel.layoutParams as? FrameLayout.LayoutParams ?: return
            lp.width = w
            lp.height = h
            lp.gravity = gravity
            panel.layoutParams = lp
            // 容器整体左移了 cutoutInsetLeft，居中面板会偏半格，这里补回来。
            if ((gravity and Gravity.HORIZONTAL_GRAVITY_MASK) == Gravity.CENTER) {
                panel.translationX = cutoutInsetLeft / 2f
            }
        }

        fun show() {
            if (host != null) return
            val activity = context as? MainActivity ?: return
            // 挂到 decorView 上，才能盖住被 WindowInsets 内缩掉的那一条（横屏挖孔列）。
            val rootView = activity.window?.decorView as? ViewGroup ?: return
            val scrim = View(context).apply {
                setBackgroundColor(0x99000000.toInt())
                isClickable = true
                alpha = 0f
                setOnClickListener { dismiss() }
            }
            val container = FrameLayout(context).apply {
                isClickable = true
                addView(scrim, FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
                addView(panel, FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
                ).apply { gravity = Gravity.CENTER })
            }
            host = container
            container.contentDescription = "pageOverlay"
            overlayStack.add(container)
            overlays[container] = this
            rootView.addView(container, ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
            scrim.animate().alpha(1f).setDuration(160L).start()
            container.post {
                // 横屏时系统按「挖孔安全区」把内容起点推到 x=90，而 decorView.padding 是 0；
                // 用 displayCutout 的 safeInsetLeft 反向平移，让遮罩贴到物理边缘。
                val act = context as? MainActivity
                val cut = if (android.os.Build.VERSION.SDK_INT >= 28)
                    act?.window?.decorView?.rootWindowInsets?.displayCutout else null
                val insetLeft = cut?.safeInsetLeft ?: 0
                cutoutInsetLeft = insetLeft
                if (insetLeft > 0) {
                    container.translationX = -insetLeft.toFloat()
                    (container.layoutParams as? ViewGroup.LayoutParams)?.let {
                        it.width = rootView.width + insetLeft
                        container.layoutParams = it
                    }
                }
                onLayout?.invoke()
            }
            runCatching { activity.disableImeExtract(container) }
            onShow?.invoke()
        }

        fun dismiss() {
            val container = host ?: return
            host = null
            overlayStack.remove(container)
            overlays.remove(container)
            (container.parent as? ViewGroup)?.removeView(container)
            onDismiss?.invoke()
        }
    }

    private fun dialog(
        context: Context,
        title: String,
        content: View,
        widthFactor: Float = 0.78f,
        primary: Pair<String, () -> Unit>? = null,
        secondary: Pair<String, () -> Unit>? = null,
        onBack: ((PageOverlay) -> Unit)? = null,
        breadcrumb: String? = null
    ): PageOverlay {
        val root = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(context)
            setPadding(dp(context, 20), dp(context, 16), dp(context, 20), dp(context, 18))
        }
        val header = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        header.addView(ImageView(context).apply {
            setImageResource(iconFor(title))
            setColorFilter(accent(context))
            contentDescription = title
        }, LinearLayout.LayoutParams(dp(context, 26), dp(context, 26)).apply {
            marginEnd = dp(context, 10)
        })
        val showTitle = title.substringAfter("· ").trim().ifEmpty { title }
        val titleView = label(context, showTitle, 22f, ink(context)).apply {
            setTypeface(android.graphics.Typeface.DEFAULT_BOLD)
        }
        if (title == "今日陪伴") {
            titleView.setTextColor(if (Theme.dark) 0xFFFFFFFF.toInt() else 0xFF16202C.toInt())
            header.addView(View(context).apply {
                setBackgroundColor(0xFF7FD8F0.toInt())
            }, LinearLayout.LayoutParams(dp(context, 3), dp(context, 20)).apply {
                marginEnd = dp(context, 10)
            })
        }
        header.addView(titleView, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        val close = TextView(context).apply {
            text = if (onBack != null) "‹" else "✕"
            textSize = if (onBack != null) 24f else 20f
            gravity = Gravity.CENTER
            setTextColor(if (onBack != null) accent(context) else muted(context))
            isClickable = true
            isFocusable = true
        }
        val closeParams = LinearLayout.LayoutParams(dp(context, 40), dp(context, 40)).apply {
            marginEnd = dp(context, 10)
            topMargin = dp(context, 2)
        }
        if (onBack != null) header.addView(close, 0, closeParams) else header.addView(close, closeParams)
        val crumb = breadcrumb ?: if (directMode && onBack != null) {
            "工具箱 › ${groupsMeta()[activeGroup].first} › " + title.substringAfter("· ").trim()
        } else if (title.contains("·")) title.substringBefore("·").trim() + " ›" else null
        if (crumb != null) {
            root.addView(label(context, crumb, 9.5f, muted(context)))
        }
        root.addView(header, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ).apply { bottomMargin = dp(context, 8) })

        if (title == "今日陪伴") {
            root.addView(content, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
            ))
        } else {
            val scroll = ScrollView(context).apply {
                isFillViewport = true
                addView(content, ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            }
            root.addView(scroll, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
            ))
        }

        if (primary != null || secondary != null) {
            val actions = LinearLayout(context).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL or Gravity.START
                setPadding(0, 0, dp(context, 8), 0)
            }
            primary?.let { (text, action) ->
                actions.addView(actionButton(context, text, true, action),
                    LinearLayout.LayoutParams(0, dp(context, 48), 1f).apply {
                        marginEnd = dp(context, 10)
                    })
            }
            secondary?.let { (text, action) ->
                actions.addView(actionButton(context, text, false, action),
                    LinearLayout.LayoutParams(0, dp(context, 48), 1f))
            }
            root.addView(actions, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(context, 8) })
        }

        val d = PageOverlay(context, root)
        close.setOnClickListener {
            if (onBack != null) onBack(d) else d.dismiss()
        }
        d.onBackPressed = { if (onBack != null) { onBack(d); true } else false }
        d.onLayout = {
            val dm = context.resources.displayMetrics
            if (title == "今日陪伴") {
                // 贴左面板会被整体左移一个挖孔宽度，标题需要补回这段左边距。
                root.setPadding(dp(context, 20) + d.cutoutInsetLeft, dp(context, 16), dp(context, 20), dp(context, 18))
            }
            val ww = if (title == "今日陪伴") (dm.widthPixels * 0.5f).toInt()
            else minOf(dp(context, 720), (dm.widthPixels * 0.86f).toInt())
            val g = if (title == "今日陪伴") Gravity.START or Gravity.TOP else Gravity.CENTER
            val ws = View.MeasureSpec.makeMeasureSpec(ww, View.MeasureSpec.AT_MOST)
            val hs = View.MeasureSpec.makeMeasureSpec(dm.heightPixels, View.MeasureSpec.AT_MOST)
            root.measure(ws, hs)
            val h = if (title == "今日陪伴") (dm.heightPixels * 0.95f).toInt()
            else minOf(root.measuredHeight + dp(context, 48), (dm.heightPixels * 0.9f).toInt())
            d.setPanelSize(ww, h, g)
        }
        pendingSecondary?.let { (text, open) ->
            val more = label(context, "继续进入：$text ›", 11.5f, accent(context)).apply {
                gravity = Gravity.CENTER_VERTICAL
                setPadding(0, dp(context, 8), 0, dp(context, 6))
                isClickable = true
                setOnClickListener {
                    d.dismiss()
                    open()
                }
            }
            root.addView(more, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
            ))
            pendingSecondary = null
        }        d.show()
        return d
    }

    private fun actionButton(
        context: Context,
        value: String,
        primary: Boolean,
        onClick: () -> Unit
    ): Button = Button(context).apply {
        text = value
        setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 12f)
        isAllCaps = false
        gravity = Gravity.CENTER
        includeFontPadding = false
        minHeight = 0
        minimumHeight = 0
        minWidth = 0
        minimumWidth = 0
        setPadding(dp(context, 6), 0, dp(context, 6), 0)
        setTextColor(if (primary) Theme.solidInk else Theme.ink)
        if (Theme.dark) {
            setBackgroundResource(if (primary) R.drawable.bg_button_glow else R.drawable.bg_button_secondary)
        } else {
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(context, 12).toFloat()
                if (primary) {
                    setColor(Theme.accent); setStroke(dp(context, 1), Theme.accent)
                } else {
                    setColor(0xFFFFFFFF.toInt()); setStroke(dp(context, 1), 0xFFB7C7D6.toInt())
                }
            }
        }
        elevation = if (primary) dp(context, 4).toFloat() else 0f
        setOnClickListener { onClick() }
    }

    private var activeGroup = 0

    private data class ToolDef(
        val title: String,
        val subtitle: String,
        val open: (MainActivity) -> Unit
    )

    private fun groupsMeta(): List<Triple<String, String, Int>> = listOf(
        Triple("今日陪伴", "驾驶舱 · 树脂计时", 0),
        Triple("圣遗物与截图", "OCR 评分 · 截图问答", 1),
        Triple("语音陪伴", "语音剧场 · 语音待办", 2),
        Triple("系统与诊断", "终端周报", 3)
    )

    private fun groupTools(index: Int): List<ToolDef> = when (index) {
        0 -> listOf(
            ToolDef("今日原神驾驶舱", "树脂 / 委托 / 探索 / 中枢事件 / 下一条提醒") { showDashboard(it) },
            ToolDef("今日养成 · 树脂计时", "天赋材料轮换 + 树脂回满倒计时") { showGamePlan(it) }
        )
        1 -> listOf(
            ToolDef("圣遗物截图评分器", "OCR 识别主词条与副词条，给出 0–100 分") { showArtifact(it) },
            ToolDef("截图问答", "截图后提取文字，再交给希儿回答") { showScreenshotQa(it) }
        )
        2 -> listOf(
            ToolDef("语音剧场 · 好感度", "播放角色语音包，记录好感度与最近台词") { showTheater(it) },
            ToolDef("语音待办", "说“10 分钟后提醒我喝水”，写入系统提醒") { showVoiceTodo(it) }
        )
        else -> listOf(
            ToolDef("每周终端周报", "近 7 天启动、中枢、语音、提醒统计") { showWeekly(it) }
        )
    }

    private fun showGroup(activity: MainActivity, index: Int) {
        activeGroup = index
        val meta = groupsMeta()[index]
        val context = activity
        val root = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(context, 14), dp(context, 4), dp(context, 14), dp(context, 8))
        }
        groupTools(index).forEach { def ->
            root.addView(row(context, def.title, def.subtitle, {
                (context as? android.app.Activity)?.let { }
                groupDialog?.dismiss()
                def.open(activity)
            }).apply {
                (layoutParams as? LinearLayout.LayoutParams)?.topMargin = dp(context, 6)
            })
        }
        val gd = dialog(context, "工具箱 · ${meta.first}", root, 0.52f, onBack = { d ->
            d.dismiss()
            show(activity)
        })
        groupDialog = gd
        gd.setOnDismissListener { if (groupDialog === gd) groupDialog = null }
    }

    private var directMode = false
    private var pendingSecondary: Pair<String, () -> Unit>? = null

    private fun openDirect(activity: MainActivity, index: Int) {
        directMode = true
        activeGroup = index
        val tools = groupTools(index)
        pendingSecondary = tools.getOrNull(1)?.let { t -> t.title to { t.open?.invoke(activity) } }
        tools.firstOrNull()?.open?.invoke(activity)
    }

    private fun backToGroup(activity: MainActivity, d: PageOverlay) {
        d.dismiss()
        if (directMode) {
            directMode = false
            show(activity)
        } else {
            showGroup(activity, activeGroup)
        }
    }

    private var groupDialog: PageOverlay? = null

    fun show(activity: MainActivity) {
        directMode = false
        val context = activity
        val root = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(context, 14), dp(context, 4), dp(context, 14), dp(context, 10))
        }

        val grid = LinearLayout(context).apply { orientation = LinearLayout.HORIZONTAL }
        val leftCol = LinearLayout(context).apply { orientation = LinearLayout.VERTICAL }
        val rightCol = LinearLayout(context).apply { orientation = LinearLayout.VERTICAL }
        val metas = groupsMeta()
        fun addCard(col: LinearLayout, index: Int) {
            col.addView(
                toolCard(context, metas[index].first, metas[index].second, onlineOnly = index == 3) {
                    toolboxDialog?.dismiss()
                    if (index == 0) showDashboard(activity) else openDirect(activity, index)
                },
                LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
                    .apply { topMargin = dp(context, 12) }
            )
        }
        addCard(leftCol, 0)
        addCard(leftCol, 2)
        addCard(rightCol, 1)
        addCard(rightCol, 3)
        grid.addView(leftCol, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        grid.addView(rightCol, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply {
            marginStart = dp(context, 12)
        })
        root.addView(grid)
        val d = dialog(context, "工具箱", root, 0.52f)
        toolboxDialog = d
        d.setOnDismissListener {
            if (toolboxDialog === d) toolboxDialog = null
            // 退出二级页后复位主界面几何，避免整屏向右下偏移。
            runCatching { activity.resetRootGeometry() }
        }
    }

    private var imageCallback: ((Uri) -> Unit)? = null
    private var cameraUri: Uri? = null

    fun onImagePicked(uri: Uri) {
        val cb = imageCallback
        imageCallback = null
        cb?.invoke(uri)
    }

    fun onCameraResult(resultCode: Int) {
        val cb = imageCallback
        val uri = cameraUri
        imageCallback = null
        cameraUri = null
        if (resultCode == Activity.RESULT_OK && uri != null) cb?.invoke(uri)
    }

    private fun pickImage(activity: MainActivity, onPicked: (Uri) -> Unit) {
        imageCallback = onPicked
        val intent = Intent(Intent.ACTION_GET_CONTENT).apply {
            type = "image/*"
            addCategory(Intent.CATEGORY_OPENABLE)
        }
        activity.startActivityForResult(Intent.createChooser(intent, "选择截图"), 2010)
    }

    private fun takePhoto(activity: MainActivity, onPicked: (Uri) -> Unit) {
        val dir = File(activity.cacheDir, "share").apply { mkdirs() }
        val file = File(dir, "camera-${System.currentTimeMillis()}.jpg")
        val uri = FileProvider.getUriForFile(activity, "${activity.packageName}.fileprovider", file)
        imageCallback = onPicked
        cameraUri = uri
        val intent = Intent(MediaStore.ACTION_IMAGE_CAPTURE).apply {
            putExtra(MediaStore.EXTRA_OUTPUT, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION)
        }
        val resolved = intent.resolveActivity(activity.packageManager)
        if (resolved == null) {
            imageCallback = null
            cameraUri = null
            SeeleToast.makeText(activity, "没有找到相机应用", Toast.LENGTH_SHORT).show()
            return
        }
        activity.grantUriPermission(resolved.packageName, uri,
            Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION)
        activity.startActivityForResult(intent, 2011)
    }

    private suspend fun ocr(context: Context, uri: Uri): String =
        suspendCancellableCoroutine { cont ->
            runCatching {
                val image = InputImage.fromFilePath(context, uri)
                val recognizer = TextRecognition.getClient(ChineseTextRecognizerOptions.Builder().build())
                recognizer.process(image)
                    .addOnSuccessListener { cont.resume(it.text) }
                    .addOnFailureListener { cont.resumeWithException(it) }
            }.onFailure { cont.resumeWithException(it) }
        }

    private fun showArtifact(activity: MainActivity) {
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 16), dp(activity, 8), dp(activity, 16), dp(activity, 12))
        }
        val status = label(activity, "选择截图或直接拍照，识别主词条与副词条。", 12f, ink(activity))
        root.addView(status)
        val handle: (Uri) -> Unit = { uri ->
            status.text = "正在识别…"
            scope.launch {
                val text = withContext(Dispatchers.IO) {
                    runCatching { ocr(activity, uri) }.getOrElse { "截图没读明白，换一张更清楚的好吗？" }
                }
                val (score, detail) = scoreArtifact(text)
                status.text = buildString {
                    append("评分  $score / 100\n")
                    append(detail)
                    append("\n\n识别文字：\n")
                    append(text.take(900))
                }
            }
        }
        val actions = LinearLayout(activity).apply {
            orientation = LinearLayout.HORIZONTAL
        }
        actions.addView(button(activity, "选择截图") {
            pickImage(activity, handle)
        }, LinearLayout.LayoutParams(dp(activity, 104), dp(activity, 38)))
        actions.addView(button(activity, "拍照") {
            takePhoto(activity, handle)
        }, LinearLayout.LayoutParams(dp(activity, 78), dp(activity, 38)).apply {
            marginStart = dp(activity, 8)
        })
        root.addView(actions, LinearLayout.LayoutParams(-1, dp(activity, 38)).apply {
            topMargin = dp(activity, 8)
        })
        root.addView(label(activity, "评分是本地规则估算，只用于快速筛胚子，不等于实战收益。", 9f).apply {
            setPadding(0, dp(activity, 8), 0, 0)
        })
        dialog(activity, "圣遗物评分器", root, onBack = { d -> backToGroup(activity, d) }, breadcrumb = "工具箱 › 圣遗物与截图 › 圣遗物评分器")
    }

    private fun scoreArtifact(text: String): Pair<Int, String> {
        val stats = listOf(
            "暴击率" to 2.2,
            "暴击伤害" to 1.2,
            "攻击力" to 0.9,
            "元素精通" to 0.08,
            "元素充能效率" to 0.7,
            "生命值" to 0.35,
            "防御力" to 0.25
        )
        var score = 35.0
        val found = ArrayList<String>()
        val lines = text.lines().map { it.trim() }.filter { it.isNotBlank() }
        for ((name, weight) in stats) {
            val line = lines.firstOrNull { it.contains(name) } ?: continue
            val n = Regex("([0-9]+(?:\\.[0-9]+)?)").find(line)?.groupValues?.getOrNull(1)
                ?.toDoubleOrNull() ?: continue
            score += n * weight
            found.add("$name $n")
        }
        val s = score.coerceIn(0.0, 100.0).toInt()
        val detail = if (found.isEmpty()) {
            "没有识别到词条。请截取“圣遗物详情”整页，保证词条数字清晰。"
        } else {
            "识别词条：" + found.joinToString(" / ")
        }
        return s to detail
    }

    private fun showScreenshotQa(activity: MainActivity) {
        val prefs = Prefs(activity)
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 16), dp(activity, 8), dp(activity, 16), dp(activity, 12))
        }
        val status = label(activity, "选择截图后，先 OCR，再把文字交给希儿。", 12f, ink(activity))
        root.addView(status)
        val question = EditText(activity).apply {
            setText("这张图里有什么值得注意的？")
            setTextColor(ink(activity))
            setHintTextColor(muted(activity))
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(activity, 10), dp(activity, 6), dp(activity, 10), dp(activity, 6))
        }
        root.addView(question, LinearLayout.LayoutParams(-1, dp(activity, 52)).apply {
            topMargin = dp(activity, 8)
        })
        root.addView(button(activity, "选择截图并提问") {
            pickImage(activity) { uri ->
                status.text = "识别截图中…"
                scope.launch {
                    val text = withContext(Dispatchers.IO) {
                        runCatching { ocr(activity, uri) }.getOrElse { "截图没读明白，换一张更清楚的好吗？" }
                    }
                    if (text.isBlank() || text.startsWith("截图没读明白")) {
                        status.text = text
                        return@launch
                    }
                    val q = question.text?.toString()?.trim().orEmpty().ifBlank { "这张图里有什么值得注意的？" }
                    if (prefs.deepseekKey.isBlank()) {
                        status.text = "我还没拿到云端的钥匙（DeepSeek Key），先把看到的字给你：\n${text.take(700)}"
                        return@launch
                    }
                    status.text = "希儿在云端想一想…"
                    val answer = withContext(Dispatchers.IO) {
                        val engine = DeepSeekAgentEngine(prefs.deepseekKey, prefs.agentModel)
                        runCatching {
                            engine.reply(
                                "$q\n\n截图文字：\n${text.take(1600)}",
                                AgentContext(
                                    screenshotSummary = text.take(1600),
                                    character = if (SpineSkins.currentCharacter(prefs) == "elysia") "elysia" else "seele"
                                )
                            ).text
                        }.getOrElse { "云端那边没回应，我先陪你看看文字。" }.also { engine.shutdown() }
                    }
                    status.text = buildString {
                        append(answer)
                        append("\n\n识别文字：\n")
                        append(text.take(700))
                    }
                }
            }
        }, LinearLayout.LayoutParams(dp(activity, 150), dp(activity, 38)).apply {
            topMargin = dp(activity, 8)
        })
        dialog(activity, "截图问答", root, onBack = { d -> backToGroup(activity, d) }, breadcrumb = "工具箱 › 圣遗物与截图 › 截图问答")
    }
    private fun renderShareCard(
        activity: MainActivity,
        who: String,
        weapon: String,
        artifact: String,
        panel: String
    ): File {
        val w = 1080
        val h = 1440
        val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        val bg = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = LinearGradient(0f, 0f, 0f, h.toFloat(),
                Color.parseColor("#0B1020"), Color.parseColor("#20284A"), Shader.TileMode.CLAMP)
        }
        c.drawRect(0f, 0f, w.toFloat(), h.toFloat(), bg)

        val glow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.parseColor("#33E8A0C8")
            style = Paint.Style.FILL
        }
        c.drawCircle(900f, 220f, 260f, glow)
        c.drawCircle(140f, 1180f, 220f, glow)

        val accentColor = if (who.contains("爱莉")) Color.parseColor("#E8A0C8") else Color.parseColor("#9CCBFF")
        val accent = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = accentColor
            strokeWidth = 6f
            strokeCap = Paint.Cap.ROUND
        }
        c.drawLine(84f, 176f, 420f, 176f, accent)

        val band = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = LinearGradient(0f, 0f, 0f, h.toFloat(),
                Color.parseColor("#66FFFFFF") and 0x00FFFFFF or (accentColor and 0x00FFFFFF),
                accentColor, Shader.TileMode.CLAMP)
        }
        c.drawRect(0f, 0f, 16f, h.toFloat(), band)

        val small = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.parseColor("#9AA6C8")
            textSize = 30f
            typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        }
        c.drawText("SEELE 桌宠  ·  配 装 卡 v2", 84f, 140f, small)

        val title = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.WHITE
            textSize = 96f
            typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        }
        c.drawText(who.take(8), 84f, 320f, title)
        c.drawText("终端记录 · 本地生成", 88f, 380f, Paint(small).apply {
            textSize = 34f
            color = accentColor
        })

        val rows = listOf(
            "角色" to who,
            "武器" to weapon,
            "圣遗物" to artifact,
            "面板" to panel
        )
        val labelPaint = Paint(small).apply { textSize = 28f; color = Color.parseColor("#8E9AB8") }
        val valuePaint = Paint(title).apply {
            textSize = 42f
            typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        }
        val linePaint = Paint(accent).apply {
            color = Color.parseColor("#223050")
            strokeWidth = 2f
        }
        val colX = floatArrayOf(84f, 560f)
        rows.forEachIndexed { index, (label, value) ->
            val x = colX[index % 2]
            val y = 540f + (index / 2) * 250f
            c.drawText(label, x, y, labelPaint)
            c.drawText(value.take(16), x, y + 58f, valuePaint)
            c.drawLine(x, y + 96f, x + 420f, y + 96f, linePaint)
        }

        val qrX = 820f
        val qrY = 1160f
        val cell = 5.4f
        val qrPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.parseColor("#DCE6FF") }
        val qrBg = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.parseColor("#CC0B1020")
            style = Paint.Style.FILL
        }
        c.drawRoundRect(RectF(qrX - 12f, qrY - 12f, qrX + 21 * cell + 12f, qrY + 21 * cell + 12f), 14f, 14f, qrBg)
        for (r in 0 until 21) {
            for (col in 0 until 21) {
                val finder = (r < 7 && col < 7) || (r < 7 && col > 13) || (r > 13 && col < 7)
                if (finder || ((r * 31 + col * 17 + who.length * 7) % 5 < 2)) {
                    c.drawRect(qrX + col * cell, qrY + r * cell, qrX + (col + 1) * cell, qrY + (r + 1) * cell, qrPaint)
                }
            }
        }
        c.drawText("QR 占位", qrX, qrY + 21 * cell + 34f, Paint(small).apply { textSize = 22f })

        val footer = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.parseColor("#7C86A8")
            textSize = 26f
        }
        c.drawText("本地记录 · 非官方工具 · 希儿桌宠", 84f, 1360f, footer)
        c.drawText(stamp.format(Date()), 760f, 1360f, footer)

        val dir = File(activity.cacheDir, "share").apply { mkdirs() }
        val file = File(dir, "seele-card-${System.currentTimeMillis()}.png")
        FileOutputStream(file).use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }
        bmp.recycle()
        runCatching {
            val ext = File(activity.getExternalFilesDir("share") ?: dir, file.name)
            file.copyTo(ext, overwrite = true)
        }
        return file
    }
    // ---------------------------------------------------------------- 驾驶舱

    private fun showGamePlan(activity: MainActivity) {
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 2), dp(activity, 2), dp(activity, 2), dp(activity, 2))
        }
        val heading = label(activity, "", 12f, ink(activity))
        root.addView(heading)
        val columns = LinearLayout(activity).apply {
            orientation = LinearLayout.HORIZONTAL
            setPadding(0, dp(activity, 10), 0, 0)
        }

        val left = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 12), dp(activity, 12), dp(activity, 12), dp(activity, 12))
            setBackgroundResource(R.drawable.bg_card)
        }
        left.addView(label(activity, "当前树脂", 10f, muted(activity)))
        val input = EditText(activity).apply {
            setText("0")
            hint = "0 / 200"
            textSize = 20f
            gravity = Gravity.CENTER
            inputType = InputType.TYPE_CLASS_NUMBER
            setTextColor(ink(activity))
            setHintTextColor(muted(activity))
            setBackgroundResource(R.drawable.bg_input_dark)
            setPadding(dp(activity, 8), dp(activity, 6), dp(activity, 8), dp(activity, 6))
        }
        left.addView(input, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(activity, 48)
        ).apply { topMargin = dp(activity, 8) })
        val result = label(activity, "每 8 分钟恢复 1 点，200 点封顶。", 9f, muted(activity)).apply {
            setPadding(0, dp(activity, 8), 0, dp(activity, 2))
        }
        left.addView(result)
        val btn = actionButton(activity, "计算回满时间", true) {
            val v = input.text.toString().trim().toIntOrNull()
            if (v == null || v !in 0..200) {
                result.text = "请输入 0–200 之间的数字。"
            } else {
                val minutes = (200 - v) * 8
                val h = minutes / 60
                val m = minutes % 60
                result.text = if (minutes == 0) "已经满了。" else "还差 ${200 - v} 点，约 $h 小时 $m 分钟后回满。"
            }
        }.apply {
            stateListAnimator = null
            elevation = 0f
            minHeight = 0
            setPadding(0, dp(activity, 10), 0, dp(activity, 10))
        }
        left.addView(btn, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(activity, 40)
        ).apply { topMargin = dp(activity, 8) })
        columns.addView(left, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.40f).apply {
            marginEnd = dp(activity, 12)
        })

        val right = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 12), dp(activity, 12), dp(activity, 12), dp(activity, 12))
            setBackgroundResource(R.drawable.bg_card)
        }
        right.addView(label(activity, "天赋材料", 10f, accent(activity)))
        val booksBox = LinearLayout(activity).apply { orientation = LinearLayout.VERTICAL }
        right.addView(booksBox)
        columns.addView(right, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.60f))
        root.addView(columns)
        columns.post {
            val target = maxOf(left.height, right.height)
            if (target > 0) {
                left.layoutParams = left.layoutParams.apply { height = target }
                right.layoutParams = right.layoutParams.apply { height = target }
            }
        }

        fun refreshCalendar() {
            val now = java.util.Calendar.getInstance()
            val day = now.get(java.util.Calendar.DAY_OF_WEEK)
            val dayText = when (day) {
                java.util.Calendar.MONDAY -> "周一 / 周四"
                java.util.Calendar.TUESDAY -> "周二 / 周五"
                java.util.Calendar.WEDNESDAY -> "周三 / 周六"
                java.util.Calendar.THURSDAY -> "周一 / 周四"
                java.util.Calendar.FRIDAY -> "周二 / 周五"
                java.util.Calendar.SATURDAY -> "周三 / 周六"
                else -> "周日"
            }
            val books = when (day) {
                java.util.Calendar.MONDAY, java.util.Calendar.THURSDAY ->
                    "蒙德·自由\n璃月·繁荣\n稻妻·浮世\n须弥·诤言\n枫丹·公平"
                java.util.Calendar.TUESDAY, java.util.Calendar.FRIDAY ->
                    "蒙德·抗争\n璃月·勤劳\n稻妻·风雅\n须弥·巧思\n枫丹·正义"
                java.util.Calendar.WEDNESDAY, java.util.Calendar.SATURDAY ->
                    "蒙德·诗文\n璃月·黄金\n稻妻·天光\n须弥·笃行\n枫丹·秩序"
                else -> "周日全部天赋副本开放\n建议刷本周缺的材料"
            }
            heading.text = "今天 $dayText ｜ 天赋材料"
            booksBox.removeAllViews()
            books.split("\n").forEach { line ->
                booksBox.addView(label(activity, "•  $line", 12f, ink(activity)).apply {
                    setPadding(0, dp(activity, 6), 0, 0)
                })
            }
        }
        refreshCalendar()
        val handler = android.os.Handler(android.os.Looper.getMainLooper())
        val tick = object : Runnable {
            override fun run() {
                refreshCalendar()
                handler.postDelayed(this, 60_000L)
            }
        }
        handler.postDelayed(tick, 60_000L)

        root.addView(label(activity, "每 8 分钟恢复 1 点，200 点封顶；数据以游戏内为准。", 9f, muted(activity)).apply {
            setPadding(0, dp(activity, 8), 0, 0)
        })
        dialog(activity, "今日养成", root, 0.72f, onBack = { d -> backToGroup(activity, d) }).setOnDismissListener {
            handler.removeCallbacks(tick)
        }
    }

    private fun showDashboard(activity: MainActivity) {
        val ctx = activity
        val root = LinearLayout(ctx).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(ctx, 6), dp(ctx, 2), dp(ctx, 6), dp(ctx, 6))
        }

        // 左：环形树脂 + 标签 + 距回满
        val left = LinearLayout(ctx).apply { orientation = LinearLayout.VERTICAL }
        val ringWrap = FrameLayout(ctx)
        val ring = RingView(ctx)
        ringWrap.addView(ring, FrameLayout.LayoutParams(dp(ctx, 80), dp(ctx, 80)))
        val resinText = TextView(ctx).apply {
            text = "0"
            textSize = 22f
            setTypeface(Typeface.DEFAULT_BOLD)
            setTextColor(ink(ctx))
            gravity = Gravity.CENTER
        }
        ringWrap.addView(resinText, FrameLayout.LayoutParams(-1, -1, Gravity.CENTER))
        val resinLabel = label(ctx, "树脂", 11f, if (Theme.dark) Color.WHITE else 0xFF16202C.toInt()).apply { gravity = Gravity.CENTER }
        val etaText = label(ctx, "距回满：--", 9f, muted(ctx)).apply { gravity = Gravity.CENTER }
        left.addView(ringWrap, LinearLayout.LayoutParams(dp(ctx, 80), dp(ctx, 80)))
        left.addView(resinLabel, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(ctx, 6) })
        left.addView(etaText, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(ctx, 2) })

        // 右：每日委托 / 探索度（图标 + 标题 + 右侧数值）
        fun statRow(iconRes: Int, name: String): Triple<LinearLayout, TextView, TextView> {
            val row = LinearLayout(ctx).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            row.addView(ImageView(ctx).apply {
                setImageResource(iconRes)
                setColorFilter(accent(ctx))
            }, LinearLayout.LayoutParams(dp(ctx, 16), dp(ctx, 16)))
            val nameView = label(ctx, name, 11f, muted(ctx))
            row.addView(nameView, LinearLayout.LayoutParams(-2, -2).apply { marginStart = dp(ctx, 8) })
            val value = TextView(ctx).apply {
                text = "--"
                textSize = 16f
                setTypeface(Typeface.DEFAULT_BOLD)
                setTextColor(muted(ctx))
                gravity = Gravity.END
            }
            row.addView(value, LinearLayout.LayoutParams(0, -2, 1f))
            return Triple(row, nameView, value)
        }

        val stats = LinearLayout(ctx).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(ctx, 18), 0, 0, 0)
        }
        val (taskRow, _, taskValue) = statRow(R.drawable.ic_commission, "每日委托")
        val (exploreRow, _, exploreValue) = statRow(R.drawable.ic_compass, "探索度")
        stats.addView(taskRow)
        stats.addView(exploreRow, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(ctx, 14) })

        val body = LinearLayout(ctx).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        body.addView(left, LinearLayout.LayoutParams(dp(ctx, 80), -2))
        body.addView(stats, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(body)

        // 对话气泡
        val hint = TextView(ctx).apply {
            text = WARM_HINT
            textSize = 9.5f
            setTextColor(ink(ctx))
            setLineSpacing(dp(ctx, 2).toFloat(), 1f)
            setPadding(dp(ctx, 10), dp(ctx, 6), dp(ctx, 10), dp(ctx, 6))
            background = if (Theme.dark) ContextCompat.getDrawable(ctx, R.drawable.bg_bubble)
            else android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(ctx, 12).toFloat()
                setColor(0xFFE8F1F8.toInt()); setStroke(dp(ctx, 1), 0xFFB7C7D6.toInt())
            }
        }
        root.addView(hint, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(ctx, 10) })

        val d = dialog(
            activity,
            "今日陪伴",
            root,
            primary = "去登录" to { activity.openConnectionSettings() },
            secondary = "刷新数据" to {
                loadDashboardPage(activity, ring, resinText, taskValue, exploreValue, etaText, hint)
            },
            onBack = { dlg -> dlg.dismiss(); show(activity) }
        )
        d.setOnShowListener {
            activity.runOnUiThread {
                runCatching { activity.spineTiltHead() }
            }
        }
        loadDashboardPage(activity, ring, resinText, taskValue, exploreValue, etaText, hint)
    }

    private val WARM_HINT = "旅行者，我还没拿到你的米游社通行证呢。快去设置里扫个码吧。"

    private fun dayKey(ts: Long): String {
        val cal = java.util.Calendar.getInstance()
        cal.timeInMillis = ts
        if (cal.get(java.util.Calendar.HOUR_OF_DAY) < 4) cal.add(java.util.Calendar.DAY_OF_MONTH, -1)
        return String.format("%04d-%02d-%02d", cal.get(java.util.Calendar.YEAR), cal.get(java.util.Calendar.MONTH) + 1, cal.get(java.util.Calendar.DAY_OF_MONTH))
    }

    private fun applyLocalEstimate(
        prefs: Prefs, activity: MainActivity, resinText: TextView, ring: RingView,
        taskValue: TextView, exploreValue: TextView, etaText: TextView, hint: TextView
    ): Boolean {
        val base = prefs.resinCache
        if (base < 0 || prefs.resinAt <= 0L) return false
        val max = if (prefs.resinMax > 0) prefs.resinMax else 160
        val elapsedMin = ((System.currentTimeMillis() - prefs.resinAt) / 60_000L).coerceAtLeast(0)
        val gained = (elapsedMin / 8).toInt()
        val resin = (base + gained).coerceAtMost(max)
        val cycle = (elapsedMin % 8).toInt()
        val remain = (max - resin).coerceAtLeast(0)
        val fullMin = remain * 8 - cycle
        val tasks = if (prefs.taskCache >= 0 && prefs.taskDay == dayKey(System.currentTimeMillis())) prefs.taskCache else 0
        val total = if (prefs.taskTotal > 0) prefs.taskTotal else 4
        resinText.text = resin.toString()
        ring.setProgress(if (max > 0) resin.toFloat() / max else 0f)
        taskValue.text = "$tasks / $total"
        taskValue.setTextColor(ContextCompat.getColor(activity, R.color.gold))
        exploreValue.text = "离线估算"
        exploreValue.setTextColor(ContextCompat.getColor(activity, R.color.muted))
        etaText.text = if (remain <= 0) "距回满：已回满（本地估算）"
        else "距回满：${(fullMin.coerceAtLeast(0)) / 60} 小时 ${(fullMin.coerceAtLeast(0)) % 60} 分（本地估算）"
        val f = java.text.SimpleDateFormat("MM-dd HH:mm", java.util.Locale.CHINA)
        hint.text = "本地估算 · 缓存于 ${f.format(java.util.Date(prefs.resinAt))}；委托按每日 04:00 重置"
        return true
    }

    private fun loadDashboardPage(
        activity: MainActivity,
        ring: RingView,
        resinText: TextView,
        taskValue: TextView,
        exploreValue: TextView,
        etaText: TextView,
        hint: TextView
    ) {
        val prefs = Prefs(activity)
        scope.launch(Dispatchers.Main) {
            hint.text = "正在读取米游社数据…"
            if (prefs.mihoyoCookie.isBlank()) {
                hint.text = WARM_HINT
                return@launch
            }
            val note = withContext(Dispatchers.IO) {
                runCatching {
                    MihoyoClient().fetchDailyNote(
                        cookie = prefs.mihoyoCookie,
                        uid = prefs.mihoyoUid,
                        server = prefs.mihoyoServer,
                        deviceId = prefs.mihoyoDeviceId
                    )
                }
            }
            note.fold(
                onSuccess = { res ->
                    res.fold(
                        onSuccess = { n ->
                            val nowTs = System.currentTimeMillis()
                            prefs.resinCache = n.resin; prefs.resinMax = n.maxResin; prefs.resinAt = nowTs
                            prefs.taskCache = n.taskDone; prefs.taskTotal = n.taskTotal; prefs.taskAt = nowTs
                            prefs.taskDay = dayKey(nowTs)
                            resinText.text = n.resin.toString()
                            ring.setProgress(if (n.maxResin > 0) n.resin.toFloat() / n.maxResin else 0f)
                            taskValue.text = "${n.taskDone} / ${n.taskTotal}"
                            taskValue.setTextColor(ContextCompat.getColor(activity, R.color.gold))
                            exploreValue.text = "${n.expeditionDone} / ${n.expeditionTotal}"
                            exploreValue.setTextColor(ContextCompat.getColor(activity, R.color.ice))
                            val remain = (n.maxResin - n.resin).coerceAtLeast(0)
                            val minutes = remain * 8
                            etaText.text = if (remain <= 0) "距回满：已回满"
                            else "距回满：${minutes / 60} 小时 ${minutes % 60} 分"
                            hint.text = "数据来自米游社便签，只读展示。"
                        },
                        onFailure = { e ->
                            val shown = applyLocalEstimate(prefs, activity, resinText, ring, taskValue, exploreValue, etaText, hint)
                            if (!shown) hint.text = "米游社那边没回应：${e.message ?: "稍后再刷新试试"}"
                        }
                    )
                },
                onFailure = { e ->
                    val shown = applyLocalEstimate(prefs, activity, resinText, ring, taskValue, exploreValue, etaText, hint)
                    if (!shown) hint.text = "米游社那边没回应：${e.message ?: "稍后再刷新试试"}"
                }
            )
        }
    }
    // ---------------------------------------------------------------- 周报

    private fun showWeekly(activity: MainActivity) {
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 16), dp(activity, 8), dp(activity, 16), dp(activity, 12))
        }
        val status = label(activity, "统计近 7 天 diag.log…", 12f, ink(activity))
        root.addView(status)
        root.addView(label(activity, "周报只统计本机日志，不上传。", 9f).apply {
            setPadding(0, dp(activity, 5), 0, 0)
        })
        dialog(activity, "每周终端周报", root, onBack = { d -> backToGroup(activity, d) })
        scope.launch(Dispatchers.Main) {
            val report = withContext(Dispatchers.IO) { buildWeekly() }
            status.text = report
        }
    }

    private fun buildWeekly(): String {
        val f = DiagLog.file()
        if (!f.exists()) return "还没有 diag.log。\n运行一天后再来看周报。"
        val since = System.currentTimeMillis() - 7L * 24 * 3600 * 1000
        var total = 0
        var appStarts = 0
        var bridgeOnline = 0
        var bridgeOffline = 0
        var alarms = 0
        var voice = 0
        var reminders = 0
        var crashes = 0
        val events = LinkedHashMap<String, Int>()
        runCatching {
            f.useLines { lines ->
                for (line in lines) {
                    if (total > 6000) break
                    total++
                    val head = line.take(23)
                    val t = runCatching { stamp.parse(head)?.time ?: 0L }.getOrDefault(0L)
                    if (t < since) continue
                    when {
                        line.contains(" app onCreate") -> appStarts++
                        line.contains(" bridge online") -> bridgeOnline++
                        line.contains(" bridge offline") -> bridgeOffline++
                        line.contains(" alarm wake") -> alarms++
                        line.contains(" standby play") || line.contains(" voice play") -> voice++
                        line.contains(" reminder ") -> reminders++
                        line.contains(" crash") || line.contains("fatal") -> crashes++
                    }
                    val ev = Regex("\\s([a-z]+\\.[a-z]+)\\s").find(line)?.groupValues?.getOrNull(1)
                    if (ev != null && ev.length < 24) events[ev] = (events[ev] ?: 0) + 1
                }
            }
        }
        val top = events.entries.sortedByDescending { it.value }.take(3)
            .joinToString("、") { "${it.key} ${it.value}" }
            .ifBlank { "无" }
        return buildString {
            append("近 7 天本机统计\n")
            append("启动  $appStarts 次\n")
            append("中枢  在线 $bridgeOnline 次 / 离线 $bridgeOffline 次\n")
            append("定时唤醒  $alarms 次\n")
            append("语音播放  $voice 次\n")
            append("提醒触发  $reminders 次\n")
            append("异常  $crashes 次\n")
            append("高频事件  $top")
        }
    }

    // ---------------------------------------------------------------- 语音剧场

    private fun showTheater(activity: MainActivity) {
        val prefs = Prefs(activity)
        val character = when {
            SpineSkins.currentCharacter(prefs) == "elysia" -> "elysia"
            prefs.skinIndex == 2 -> "seele_black"
            else -> "seele"
        }
        val name = when (character) {
            "elysia" -> "爱莉希雅"
            "seele_black" -> "黑希"
            else -> "希儿"
        }
        val sp = activity.getSharedPreferences(SP, Context.MODE_PRIVATE)
        var affection = sp.getInt("affection_$character", 0)
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 16), dp(activity, 8), dp(activity, 16), dp(activity, 12))
            background = HoloMemoryPanelDrawable(activity).apply { alpha = 238 }
        }
        val status = label(activity, "", 12f, ink(activity))
        val list = LinearLayout(activity).apply { orientation = LinearLayout.VERTICAL }
        val entries = listOf(
            Triple("初识 · 量子之海", 0, if (character == "elysia") "「第一次见面，我就觉得你很特别。」" else "「布洛妮娅姐姐说，你会来。」"),
            Triple("并肩 · 长夜", 1, if (character == "elysia") "「别怕，粉色妖精小姐会一直陪着你。」" else "「别怕，我会一直在你身边。」"),
            Triple("约定 · 星海", 2, if (character == "elysia") "「等一切结束，一起去看星星吧？」" else "「等这一切结束，一起去看海吧。」"),
            Triple("生日 · 只属于你", 3, if (character == "elysia") "「今天……可以只属于我吗？」" else "「今天……可以只属于我吗？」"),
            Triple("深夜 · 耳语", 4, if (character == "elysia") "「还没睡吗？那就再陪我一会儿。」" else "「还没睡吗？那就再陪我一会儿。」")
        )
        fun level() = (affection / 10).coerceAtMost(9)
        fun render() {
            status.text = "$name · 好感度 $affection（Lv.${level()}）\n语音包：${standbyPackInfo(activity, character)}\n随好感度解锁剧场；听完会打勾并展示台词。"
            list.removeAllViews()
            entries.forEachIndexed { index, (title, need, quote) ->
                val unlocked = level() >= need
                val done = sp.getBoolean("theater_done_${character}_$index", false)
                val row = LinearLayout(activity).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(0, dp(activity, 6), 0, 0)
                }
                val head = LinearLayout(activity).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = android.view.Gravity.CENTER_VERTICAL
                }
                head.addView(label(activity, "${if (done) "✓ " else ""}$title", 12f, ink(activity)), LinearLayout.LayoutParams(0, -2, 1f))
                val playBtn = button(activity, if (unlocked) "播放" else "Lv.$need") {
                    if (!unlocked) {
                        SeeleToast.makeText(activity, "好感度到 Lv.$need 解锁", Toast.LENGTH_SHORT).show()
                        return@button
                    }
                    VoiceCenter.theaterActive = true
                    val ok = StandbyVoiceBank.playText(activity, character, quote, onDone = { VoiceCenter.theaterActive = false })
                    if (!ok) VoiceCenter.theaterActive = false
                    if (!ok) SeeleToast.makeText(activity, "这句台词还没有语音，稍后再来听听", Toast.LENGTH_SHORT).show()
                    else {
                        sp.edit().putBoolean("theater_done_${character}_$index", true).apply()
                        if (index == 4) SeeleToast.makeText(activity, "深夜特别语音已解锁", Toast.LENGTH_SHORT).show()
                        render()
                    }
                }
                playBtn.setTextColor(if (unlocked) 0xFFFFFFFF.toInt() else 0xFF8795B0.toInt())
                head.addView(playBtn, LinearLayout.LayoutParams(dp(activity, 64), dp(activity, 32)))
                row.addView(head)
                val text = if (unlocked) quote else "锁定 · 好感度 Lv.$need 解锁"
                row.addView(label(activity, text, 10f, if (unlocked) 0xFF7FD8F0.toInt() else 0xFF8795B0.toInt()).apply {
                    setPadding(dp(activity, 2), dp(activity, 2), 0, dp(activity, 2))
                })
                list.addView(row)
            }
        }
        render()
        root.addView(status)
        val actions = LinearLayout(activity).apply {
            orientation = LinearLayout.HORIZONTAL
            setPadding(0, dp(activity, 10), 0, 0)
        }
        actions.addView(button(activity, "听一段") {
            VoiceCenter.theaterActive = true
            val ok = StandbyVoiceBank.play(activity, character) { VoiceCenter.theaterActive = false }
            if (!ok) VoiceCenter.theaterActive = false
            if (!ok) {
                SeeleToast.makeText(activity, "语音包暂时不可用，稍后再试", Toast.LENGTH_SHORT).show()
            } else {
                affection = (affection + 1).coerceAtMost(9999)
                sp.edit().putInt("affection_$character", affection).apply()
                render()
            }
        }, LinearLayout.LayoutParams(dp(activity, 92), dp(activity, 36)))
        actions.addView(button(activity, "送花 +3") {
            affection = (affection + 3).coerceAtMost(9999)
            sp.edit().putInt("affection_$character", affection).apply()
            render()
            SeeleToast.makeText(activity, "好感度 +3", Toast.LENGTH_SHORT).show()
        }, LinearLayout.LayoutParams(dp(activity, 92), dp(activity, 36)).apply {
            marginStart = dp(activity, 8)
        })
        root.addView(actions)
        root.addView(list)
        dialog(activity, "语音剧场", root, onBack = { d -> backToGroup(activity, d) })
    }

    // ---------------------------------------------------------------- 桥管家
    private fun checkBridge(status: TextView, prefs: Prefs) {
        scope.launch(Dispatchers.Main) {
            status.text = "检查 8088 / 9880 / 9881…"
            val host = prefs.hubEndpoint.substringBeforeLast(':', "").ifBlank { "192.168.1.10" }
            val result = withContext(Dispatchers.IO) {
                buildString {
                    for (port in listOf(8088, 9880, 9881)) {
                        val ms = probe("http://$host:$port/health")
                        append("$port  ")
                        append(if (ms >= 0) "在线 ${ms}ms" else "离线")
                        append("\n")
                    }
                }
            }
            status.text = result +
                "\n最近中枢：${if (BridgeLink.online) "在线" else "离线"}" +
                "\n失败次数：${BridgeLink.failures}" +
                "\n最近错误：${BridgeLink.lastError.ifBlank { "无" }}"
        }
    }

    private fun probe(url: String): Long {
        val started = System.currentTimeMillis()
        return runCatching {
            val c = URL(url).openConnection() as HttpURLConnection
            c.connectTimeout = 1500
            c.readTimeout = 1500
            c.requestMethod = "GET"
            c.useCaches = false
            try {
                if (c.responseCode in 200..399) System.currentTimeMillis() - started else -1L
            } finally {
                c.disconnect()
            }
        }.getOrDefault(-1L)
    }

    // ---------------------------------------------------------------- 语音待办

    private fun showVoiceTodo(activity: MainActivity) {
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(activity, 16), dp(activity, 8), dp(activity, 16), dp(activity, 12))
        }
        root.addView(label(activity, "说一句待办，或直接输入：", 12f, ink(activity)))
        val input = EditText(activity).apply {
            hint = "例如：10 分钟后提醒我喝水"
            setSingleLine(false)
            minLines = 2
            setTextColor(ink(activity))
            setHintTextColor(muted(activity))
            setBackgroundResource(R.drawable.bg_row)
            setPadding(dp(activity, 10), dp(activity, 6), dp(activity, 10), dp(activity, 6))
        }
        root.addView(input, LinearLayout.LayoutParams(-1, dp(activity, 74)).apply {
            topMargin = dp(activity, 6)
        })
        root.addView(label(activity, "支持：N 分钟后 / N 小时后 / 今天 18:30 / 明天 8 点。", 9f).apply {
            setPadding(0, dp(activity, 6), 0, 0)
        })
        val save = button(activity, "写入提醒") {
            val text = input.text?.toString()?.trim().orEmpty()
            if (text.isBlank()) {
                SeeleToast.makeText(activity, "先写一句待办", Toast.LENGTH_SHORT).show()
                return@button
            }
            val at = parseWhen(text)
            if (at == null) {
                SeeleToast.makeText(activity, "没识别出时间，再明确一点", Toast.LENGTH_SHORT).show()
                return@button
            }
            ReminderCenter.add(activity, at, text)
            SeeleToast.makeText(activity, "已加入：${ReminderCenter.format(at)}", Toast.LENGTH_LONG).show()
            input.setText("")
        }
        root.addView(save, LinearLayout.LayoutParams(dp(activity, 110), dp(activity, 38)).apply {
            topMargin = dp(activity, 10)
        })
        dialog(activity, "语音待办", root, onBack = { d -> backToGroup(activity, d) })
    }

    private fun parseWhen(text: String): Long? {
        val now = Calendar.getInstance()
        Regex("(\\d+)\\s*分钟后").find(text)?.let {
            now.add(Calendar.MINUTE, it.groupValues[1].toIntOrNull() ?: 0)
            return now.timeInMillis
        }
        Regex("(\\d+)\\s*小时后").find(text)?.let {
            now.add(Calendar.HOUR_OF_DAY, it.groupValues[1].toIntOrNull() ?: 0)
            return now.timeInMillis
        }
        val day = when {
            text.contains("明天") -> 1
            text.contains("后天") -> 2
            else -> 0
        }
        val hm = Regex("(\\d{1,2})\\s*[:：点时]\\s*(\\d{1,2})?").find(text)
        if (hm != null) {
            val h = hm.groupValues[1].toIntOrNull() ?: return null
            val m = hm.groupValues.getOrNull(2)?.toIntOrNull() ?: 0
            now.add(Calendar.DAY_OF_YEAR, day)
            now.set(Calendar.HOUR_OF_DAY, h.coerceIn(0, 23))
            now.set(Calendar.MINUTE, m.coerceIn(0, 59))
            now.set(Calendar.SECOND, 0)
            if (day == 0 && now.timeInMillis <= System.currentTimeMillis()) {
                now.add(Calendar.DAY_OF_YEAR, 1)
            }
            return now.timeInMillis
        }
        if (day > 0) {
            now.add(Calendar.DAY_OF_YEAR, day)
            now.set(Calendar.HOUR_OF_DAY, 9)
            now.set(Calendar.MINUTE, 0)
            now.set(Calendar.SECOND, 0)
            return now.timeInMillis
        }
        return null
    }
}

private class RingView(context: Context) : View(context) {
    private var progress = 0f
    private val density = resources.displayMetrics.density
    private val track = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 9f * density
        strokeCap = Paint.Cap.ROUND
        color = Color.parseColor(if (Theme.dark) "#18273F" else "#D6E2EC")
    }
    private val glow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 12f * density
        strokeCap = Paint.Cap.ROUND
        color = Color.parseColor("#337FD8F0")
    }
    private val arc = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 9f * density
        strokeCap = Paint.Cap.ROUND
        color = Color.parseColor(if (Theme.dark) "#8FE3FF" else "#2C7A96")
        setShadowLayer(14f, 0f, 0f, Color.parseColor(if (Theme.dark) "#B38FE3FF" else "#552C7A96"))
    }
    private val rect = RectF()

    fun setProgress(value: Float) {
        progress = value.coerceIn(0f, 1f)
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val pad = 12f * density
        rect.set(pad, pad, width - pad, height - pad)
        canvas.drawArc(rect, -90f, 360f, false, track)
        if (progress > 0f) {
            canvas.drawArc(rect, -90f, 360f * progress, false, glow)
            canvas.drawArc(rect, -90f, 360f * progress, false, arc)
        }
    }
}
