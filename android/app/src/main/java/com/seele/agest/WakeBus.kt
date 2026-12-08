package com.seele.agest

object WakeBus {
    @Volatile
    var muted: Boolean = false

    /** 播报中允许唤醒词打断（全双工）。 */
    @Volatile
    var bargeIn: Boolean = false

    /** 本次播报开始时间，用于过滤 TTS 自触发。 */
    @Volatile
    var speakStartAt: Long = 0L

    /** 聆听/录音/语音剧场期间，通知静音只点亮。 */
    @Volatile
    var quiet: Boolean = false
}
