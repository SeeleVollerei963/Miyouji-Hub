package com.seele.agest

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

object EventRepository {
    private val _events = MutableStateFlow<List<SeeleEvent>>(emptyList())
    val events: StateFlow<List<SeeleEvent>> = _events.asStateFlow()

    @Synchronized
    fun add(incoming: List<SeeleEvent>) {
        if (incoming.isEmpty()) return
        val merged = (incoming.reversed() + _events.value)
            .distinctBy { it.id }
            .take(50)
        _events.value = merged
    }

    @Synchronized
    fun clear() {
        _events.value = emptyList()
    }
}
