package com.seele.agest

import android.content.Context
import android.media.AudioManager
import kotlin.math.roundToInt

/** 系统媒体音量恒定为 50%：前台每 15 秒校正一次，说话前后再校正一次。 */
object VolumeKeeper {
    const val FRACTION = 0.5f
    const val LABEL = "50%"
}
