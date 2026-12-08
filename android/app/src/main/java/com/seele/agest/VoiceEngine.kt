package com.seele.agest

interface VoiceEngine {
    fun speak(text: String, onStart: () -> Unit, onDone: () -> Unit)
    fun stop()
    fun shutdown()
}
