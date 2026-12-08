package com.seele.agest

import android.content.res.ColorStateList
import android.graphics.Color
import android.view.LayoutInflater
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

    class VH(private val binding: ItemEventBinding) : RecyclerView.ViewHolder(binding.root) {
        fun bind(ev: SeeleEvent) {
            val ctx = binding.root.context
            binding.tvEvent.text = ev.event.uppercase()
            binding.tvEvent.letterSpacing = 0.08f
            binding.tvTime.text = ev.receivedAt
                .replace('T', ' ')
                .substringAfter(' ')
                .take(8)
                .ifBlank { "--:--:--" }
            binding.tvMessage.text = ev.message

            val high = ev.priority == "high" ||
                ev.event.contains("error", true) ||
                ev.event.contains("cancel", true)
            val low = ev.priority == "low"
            val color = when {
                high -> ContextCompat.getColor(ctx, R.color.rose)
                low -> ContextCompat.getColor(ctx, R.color.muted)
                else -> ContextCompat.getColor(ctx, R.color.gold)
            }
            binding.tvEvent.setTextColor(color)
            binding.tvEvent.backgroundTintList = ColorStateList.valueOf(withAlpha(color, 26))
            binding.priorityBar.setBackgroundColor(color)

            val shotUrl = ev.screenshotUrl
            val blank = ev.screenshotQuality == "blank"
            if (!shotUrl.isNullOrBlank() && !blank) {
                binding.imageShot.visibility = android.view.View.VISIBLE
                binding.tvShotNote.visibility = android.view.View.GONE
                binding.imageShot.load(shotUrl) {
                    crossfade(true)
                    placeholder(R.drawable.bg_card)
                    error(R.drawable.bg_card)
                }
            } else {
                binding.imageShot.visibility = android.view.View.GONE
                if (!shotUrl.isNullOrBlank() && blank) {
                    binding.tvShotNote.visibility = android.view.View.VISIBLE
                    binding.tvShotNote.text = "截图空白（BetterGI 截图时机），已跳过"
                } else {
                    binding.tvShotNote.visibility = android.view.View.GONE
                }
            }
        }

        private fun withAlpha(color: Int, alpha: Int): Int {
            return Color.argb(alpha, Color.red(color), Color.green(color), Color.blue(color))
        }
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
