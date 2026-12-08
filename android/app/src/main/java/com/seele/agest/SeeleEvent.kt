package com.seele.agest

data class SeeleEvent(
    val id: Int,
    val event: String,
    val message: String,
    val receivedAt: String,
    val screenshotUrl: String?,
    val screenshotQuality: String?,
    val priority: String?
)

data class EventsResponse(
    val events: List<SeeleEvent>,
    val lastId: Int
)
