package com.seele.agest

import android.content.Context

/**
 * 本地记忆门面。
 * - 结构化长期记忆在 MemoryStore(SQLite facts/profile)；
 * - 旧版 Prefs 字段保留兼容，但会同步进 SQLite，避免两套数据各说各话。
 */
object LocalMemory {

    fun observe(context: Context, text: String): Boolean =
        MemoryStore.get(context).observe(text)

    fun prompt(context: Context, query: String = ""): String {
        val store = MemoryStore.get(context)
        syncLegacy(context, store)
        return store.prompt(query)
    }

    /** 捕捉“记住……”的短句；没有明确“记住”时返回 false，不误报“已记住”。 */
    fun clear(context: Context) {
        MemoryStore.get(context).clear()
        val p = Prefs(context)
        p.memoryCity = ""
        p.memoryDrink = ""
        p.memorySleep = ""
        p.memoryFocus = ""
        p.memoryNote = ""
        listOf("city", "drink", "sleep", "focus", "note").forEach { p.setMemTs(it, 0L) }
    }

    fun summary(context: Context, query: String = ""): String =
        MemoryStore.get(context).prompt(query)

    private fun syncLegacy(context: Context, store: MemoryStore) {
        val p = Prefs(context)
        if (p.memoryCity.isNotBlank()) store.putProfile("city", p.memoryCity)
        if (p.memoryDrink.isNotBlank()) store.putProfile("drink", p.memoryDrink)
        if (p.memorySleep.isNotBlank()) store.putProfile("schedule", p.memorySleep)
        if (p.memoryFocus.isNotBlank()) store.putProfile("focus", p.memoryFocus)
        if (p.memoryNote.isNotBlank()) store.putProfile("note", p.memoryNote)
    }
}
