package com.seele.agest

import android.content.res.ColorStateList
import android.graphics.Color
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import coil.load
import com.seele.agest.databinding.ItemEventBinding

class EventAdapter : ListAdapter<SeeleEvent, EventAdapter.VH>(DIFF) {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val binding = ItemEventBinding.inflate(LayoutInflater.from(parent.context), parent, false)
        return VH(binding)
    }

    override fun onBindViewHolder(holder: VH, position: Int) {
        holder.bind(getItem(position))
    }

    inner class VH(private val binding: ItemEventBinding) : RecyclerView.ViewHolder(binding.root) {
        fun bind(ev: SeeleEvent) {
            val ctx = binding.root.context
            // 卡片材质跟随当前角色皮肤：希儿＝蓝青微光，爱莉希雅＝粉色微光。
            binding.root.background = EventCardDrawable.of(Theme.character)
            val game = gameOf(ev.event)
            binding.tvEvent.text = game.label
            binding.tvEvent.letterSpacing = 0f

            binding.tvTime.text = ev.receivedAt
                .replace('T', ' ')
                .substringAfter(' ')
                .take(8)
                .ifBlank { "--:--:--" }

            val parts = splitMessage(ev.message)
            binding.tvHeadline.text = friendlyHeadline(parts.first, parts.second, game.key)
            val code = codeOf(parts.second)
            if (code.isNullOrBlank()) {
                binding.tvCode.visibility = View.GONE
            } else {
                binding.tvCode.visibility = View.VISIBLE
                binding.tvCode.text = "任务代码 · $code"
            }

            val high = ev.priority == "high" ||
                ev.event.contains("error", true) ||
                ev.event.contains("stuck", true) ||
                ev.event.contains("cancel", true)
            val low = ev.priority == "low"
            val color = when {
                high -> ContextCompat.getColor(ctx, R.color.rose)
                low -> ContextCompat.getColor(ctx, R.color.muted)
                else -> game.tint
            }
            binding.tvEvent.setTextColor(color)
            // 不再给标签加胶囊底色：卡片里套小卡片会被看成『双层面板』，改为纯文字标签。
            binding.tvEvent.background = null

            val shotUrl = ev.screenshotUrl
            val blank = ev.screenshotQuality == "blank"
            if (!shotUrl.isNullOrBlank() && !blank) {
                binding.imageShot.visibility = View.VISIBLE
                binding.tvShotNote.visibility = View.GONE
                binding.imageShot.load(shotUrl) {
                    crossfade(true)
                    placeholder(R.drawable.bg_card)
                    error(R.drawable.bg_card)
                }
            } else {
                binding.imageShot.visibility = View.GONE
                if (!shotUrl.isNullOrBlank() && blank) {
                    binding.tvShotNote.visibility = View.VISIBLE
                    binding.tvShotNote.text = "截图空白（BetterGI 截图时机），已跳过"
                } else {
                    binding.tvShotNote.visibility = View.GONE
                }
            }
        }

        private fun withAlpha(color: Int, alpha: Int): Int {
            return Color.argb(alpha, Color.red(color), Color.green(color), Color.blue(color))
        }
    }

    private data class Game(val key: String, val label: String, val tint: Int) {
        companion object {
            val PINK = 0xFFFF9EC4.toInt()
            val ICE = 0xFF9CCBFF.toInt()
            val GREEN = 0xFF9FE8C8.toInt()
            val GOLD = 0xFFE3D2A0.toInt()
            val RED = 0xFFFF8E8E.toInt()
        }
    }

    /** 事件来源 → 图标 + 中文标签（不再直接显示 STARRAIL 这类代码）。 */
    private fun gameOf(event: String): Game {
        val e = event.lowercase()
        return when {
            e.contains("starrail") || e.contains("hsr") || e.contains("dragon") ->
                Game("starrail", "🌸 星铁日常", Game.PINK)
            // 周本优先于「原神」：BetterGI 的 GENSHIN.WEEKLY 也带 genshin 字样，先判周本才不会串色。
            e.contains("weekly") || e.contains("周本") || e.contains("abyss") ->
                Game("weekly", "🗡️ 周本", Game.ICE)
            e.contains("genshin") || e.contains("原神") -> Game("genshin", "🌾 原神日常", Game.GOLD)
            e.startsWith("device.") -> Game("device", "📱 设备", Game.ICE)
            e.contains("reminder") -> Game("reminder", "⏰ 提醒", Game.GOLD)
            e.contains("mihoyo") || e.contains("miyoushe") -> Game("mihoyo", "🎫 米游社", Game.ICE)
            e.contains("kiosk") -> Game("kiosk", "🔒 锁屏", Game.ICE)
            e.contains("error") || e.contains("stuck") || e.contains("fail") ->
                Game("error", "⚠️ 异常", Game.RED)
            e.contains("charge") -> Game("charge", "🔋 充电", Game.GREEN)
            else -> Game("other", "✨ 通知", Game.PINK)
        }
    }

    /** "一条龙完成：quiet-test-D" → (标题, 内容) */
    private fun splitMessage(message: String): Pair<String, String> {
        val idx = message.indexOfFirst { it == '：' || it == ':' }
        return if (idx in 0 until message.length - 1) {
            message.substring(0, idx).trim() to message.substring(idx + 1).trim()
        } else {
            message.trim() to ""
        }
    }

    /** 标题 → 有温度的中文播报，去掉机械感。 */
    private fun friendlyHeadline(title: String, detail: String, game: String): String {
        val t = title.ifBlank { detail }.ifBlank { "有新的进展" }
        val hit = when {
            t.contains("一条龙") ->
                if (game == "genshin") "原神一条龙跑完啦，今天也辛苦啦！" else "星铁一条龙跑完啦，今天也辛苦啦！"
            t.contains("锄地") || t.contains("锄大地") -> "大地锄完啦，材料满满！"
            t.contains("每日实训") || t.contains("实训") -> "每日实训完成，经验到手啦！"
            t.contains("模拟宇宙") -> "模拟宇宙通关，星琼拿到手了！"
            t.contains("清体力") || t.contains("树脂") -> "体力清完啦，记得去领奖励～"
            t.contains("委托") -> "委托都做完啦，今天很勤快呢！"
            t.contains("遗器") || t.contains("深渊") -> "遗器/深渊收工，战果不错哦！"
            t.contains("失败") || t.contains("错误") || t.contains("异常") ->
                "出了点小状况，我帮你盯着。"
            t.contains("完成") || t.contains("全清") -> "「" + t.removeSuffix("完成") + "」完成啦！"
            else -> "「$t」有新消息。"
        }
        return if (game == "error" && !hit.startsWith("出了点")) "「$t」需要你留意一下。" else hit
    }

    /** 取任务代码（如 quiet-test-D）：拉丁字母/数字/连字符，长度适中。 */
    private fun codeOf(text: String): String? {
        if (text.isBlank()) return null
        val trimmed = text.trim()
        val looksCode = trimmed.length in 3..48 &&
            trimmed.any { it.isLetterOrDigit() } &&
            trimmed.all { it.isLetterOrDigit() || it in "-_.:/ " }
        return if (looksCode) trimmed else null
    }

    companion object {
        private val DIFF = object : DiffUtil.ItemCallback<SeeleEvent>() {
            override fun areItemsTheSame(oldItem: SeeleEvent, newItem: SeeleEvent): Boolean =
                oldItem.id == newItem.id

            override fun areContentsTheSame(oldItem: SeeleEvent, newItem: SeeleEvent): Boolean =
                oldItem == newItem
        }
    }
}
