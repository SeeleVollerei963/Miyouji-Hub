package com.seele.agest

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.util.Log
import java.util.LinkedHashMap
import java.util.LinkedHashSet
import java.util.Locale

/** 一条本地长期记忆。tags 用空格分隔，便于关键词检索。 */
data class MemoryFact(
    val id: Long,
    val kind: String,
    val text: String,
    val tags: String,
    val createdAt: Long,
    val updatedAt: Long
)

/**
 * SQLite 长期记忆：
 * - facts(kind/text/tags/created_at/updated_at)：偏好、雷点、称呼、明确要求记住的事；
 * - profile(key/value)：用户画像，单独一张小表，始终注入提示词。
 *
 * 只在本机保存，不参与训练、不上传。每轮只注入与当前问题相关的 top-k，
 * 避免把所有历史都塞进上下文。
 */
class MemoryStore private constructor(context: Context) {

    private val helper = Helper(context.applicationContext)
    private val db: SQLiteDatabase get() = helper.writableDatabase

    companion object {
        private const val TAG = "SeeleAgest"
        private const val DB_NAME = "seele_memory.db"
        private const val DB_VERSION = 1
        private const val MAX_FACTS = 600

        @Volatile
        private var instance: MemoryStore? = null

        fun get(context: Context): MemoryStore =
            instance ?: synchronized(this) {
                instance ?: MemoryStore(context).also { instance = it }
            }

        private val PROFILE_LABELS = linkedMapOf(
            "name" to "称呼",
            "schedule" to "作息",
            "game" to "常玩游戏",
            "character" to "角色偏好",
            "taboo" to "雷点/不喜欢",
            "hometown" to "故乡",
            "city" to "常驻城市",
            "drink" to "饮品偏好",
            "focus" to "专注目标",
            "note" to "备注"
        )

        private val STOPWORDS = setOf(
            "什么", "怎么", "可以", "一个", "这个", "那个", "我们", "你们",
            "现在", "今天", "明天", "然后", "就是", "还是", "但是", "因为",
            "所以", "如果", "已经", "没有", "不是", "知道", "觉得", "帮我",
            "一下", "一点", "真的", "比较", "非常", "东西", "事情", "时候"
        )

        private val TAG_WORDS = listOf(
            "原神", "配队", "深渊", "圣遗物", "武器", "角色", "树脂", "委托",
            "作息", "熬夜", "早睡", "起床", "午睡", "咖啡", "奶茶", "饮料",
            "辣", "甜", "忌口", "过敏", "雷点", "称呼", "专注", "提醒",
            "皮肤", "桌宠", "语音", "读书", "学习", "工作", "游戏"
        )
    }

    private class Helper(context: Context) :
        SQLiteOpenHelper(context, DB_NAME, null, DB_VERSION) {

        override fun onCreate(db: SQLiteDatabase) {
            db.execSQL(
                """
                CREATE TABLE facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL,
                    text TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '',
                    created_at INTEGER NOT NULL,
                    updated_at INTEGER NOT NULL
                )
                """.trimIndent()
            )
            db.execSQL("CREATE INDEX idx_facts_updated ON facts(updated_at DESC)")
            db.execSQL("CREATE INDEX idx_facts_kind ON facts(kind)")
            db.execSQL(
                """
                CREATE TABLE profile (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at INTEGER NOT NULL
                )
                """.trimIndent()
            )
        }

        override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
            // 目前只有 v1；以后迁移在这里逐版本 ALTER，绝不 DROP 用户记忆。
        }
    }

    // ---------------- 写入 ----------------

    /** 明确写入一条记忆；相同 kind+text 会更新时间而不是重复堆积。 */
    fun remember(text: String, kind: String = "note", tags: String = ""): Long {
        val value = clean(text)
        if (value.length < 2) return -1L
        val safeKind = if (kind.isBlank()) "note" else kind.take(24)
        val safeTags = (if (tags.isBlank()) inferTags(value) else tags).take(160)
        val now = System.currentTimeMillis()
        return try {
            val existing = db.rawQuery(
                "SELECT id FROM facts WHERE kind=? AND text=? LIMIT 1",
                arrayOf(safeKind, value)
            ).use { c -> if (c.moveToFirst()) c.getLong(0) else -1L }
            if (existing > 0L) {
                db.update(
                    "facts",
                    ContentValues().apply { put("updated_at", now); put("tags", safeTags) },
                    "id=?",
                    arrayOf(existing.toString())
                )
                existing
            } else {
                val id = db.insert(
                    "facts",
                    null,
                    ContentValues().apply {
                        put("kind", safeKind)
                        put("text", value)
                        put("tags", safeTags)
                        put("created_at", now)
                        put("updated_at", now)
                    }
                )
                trimFacts()
                id
            }
        } catch (e: Throwable) {
            Log.w(TAG, "remember failed: ${e.message}")
            -1L
        }
    }

    /** 从一轮用户输入里抽取画像和偏好；返回是否真的写入了新内容。 */
    fun observe(text: String): Boolean {
        val t = text.trim()
        if (t.length < 2) return false
        var learned = false
        return try {
            profileFrom(t).forEach { (key, value) ->
                if (putProfile(key, value)) learned = true
            }
            draftsFrom(t).forEach { draft ->
                if (remember(draft.text, draft.kind, draft.tags) > 0L) learned = true
            }
            if (learned) Log.d(TAG, "memory observed: ${t.take(30)}")
            learned
        } catch (e: Throwable) {
            Log.w(TAG, "observe failed: ${e.message}")
            learned
        }
    }

    fun putProfile(key: String, value: String): Boolean {
        val v = clean(value).trim('，', ',', '。', '.', '！', '!', '？', '?', ' ')
        if (v.isBlank() || v.length > 60) return false
        val old = getProfileMap()[key]
        if (old == v) return false
        return try {
            db.insertWithOnConflict(
                "profile",
                null,
                ContentValues().apply {
                    put("key", key)
                    put("value", v)
                    put("updated_at", System.currentTimeMillis())
                },
                SQLiteDatabase.CONFLICT_REPLACE
            ) >= 0L
        } catch (e: Throwable) {
            Log.w(TAG, "profile failed: ${e.message}")
            false
        }
    }

    // ---------------- 读取/检索 ----------------

    fun profilePrompt(): String {
        val map = getProfileMap()
        val lines = PROFILE_LABELS.mapNotNull { (key, label) ->
            map[key]?.takeIf { it.isNotBlank() }?.let { "- $label：$it" }
        }
        return if (lines.isEmpty()) "" else "用户画像（本地长期记忆）：\n" + lines.joinToString("\n")
    }

    /**
     * 关键词 + 时间检索 top-k。
     * - 中文按 2-gram 切词，英文/数字按词；
     * - 命中 text/tags/kind 计分，越新的记忆略微加权；
     * - query 为空时不乱塞历史，只返回最近几条。
     */
    fun relevant(query: String, limit: Int = 6): List<MemoryFact> {
        val all = try {
            db.query(
                "facts",
                arrayOf("id", "kind", "text", "tags", "created_at", "updated_at"),
                null, null, null, null, "updated_at DESC", "240"
            ).use { c ->
                buildList {
                    while (c.moveToNext()) {
                        add(
                            MemoryFact(
                                c.getLong(0), c.getString(1), c.getString(2),
                                c.getString(3), c.getLong(4), c.getLong(5)
                            )
                        )
                    }
                }
            }
        } catch (e: Throwable) {
            Log.w(TAG, "query facts failed: ${e.message}")
            emptyList()
        }
        if (all.isEmpty()) return emptyList()
        val q = query.trim()
        if (q.isBlank()) return all.take(limit.coerceIn(1, 10))

        val tokens = tokens(q)
        if (tokens.isEmpty()) return emptyList()
        val now = System.currentTimeMillis()
        return all.asSequence()
            .map { fact ->
                val hay = (fact.text + " " + fact.tags + " " + fact.kind).lowercase(Locale.ROOT)
                var score = 0.0
                tokens.forEach { token -> if (hay.contains(token)) score += 2.0 }
                if (hay.contains(q.lowercase(Locale.ROOT))) score += 5.0
                if (fact.kind == "explicit" || fact.kind == "taboo") score += 1.0
                val days = ((now - fact.updatedAt).coerceAtLeast(0L) / 86_400_000.0)
                score += 2.0 / (1.0 + days / 30.0)
                fact to score
            }
            .filter { it.second > 2.0 }
            .sortedByDescending { it.second }
            .take(limit.coerceIn(1, 10))
            .map { it.first }
            .toList()
    }

    fun allFacts(limit: Int = 80): List<MemoryFact> = try {
        db.query(
            "facts",
            arrayOf("id", "kind", "text", "tags", "created_at", "updated_at"),
            null, null, null, null, "updated_at DESC", limit.coerceIn(1, 200).toString()
        ).use { c ->
            buildList {
                while (c.moveToNext()) {
                    add(
                        MemoryFact(
                            c.getLong(0), c.getString(1), c.getString(2),
                            c.getString(3), c.getLong(4), c.getLong(5)
                        )
                    )
                }
            }
        }
    } catch (e: Throwable) {
        emptyList()
    }

    fun prompt(query: String = "", limit: Int = 6): String {
        val profile = profilePrompt()
        val facts = relevant(query, limit)
        val blocks = mutableListOf<String>()
        if (profile.isNotBlank()) blocks.add(profile)
        if (facts.isNotEmpty()) {
            blocks.add(
                "长期记忆（按当前话题检索，按相关度排序）：\n" +
                    facts.joinToString("\n") { "- [${it.kind}] ${it.text}" }
            )
        }
        if (blocks.isEmpty()) return ""
        return blocks.joinToString("\n\n") +
            "\n以上是本地已确认的记忆；没有记录的事不要编造，不确定就说不记得。"
    }

    fun clear() {
        try {
            db.delete("facts", null, null)
            db.delete("profile", null, null)
        } catch (e: Throwable) {
            Log.w(TAG, "clear failed: ${e.message}")
        }
    }

    /**
     * 清理历史 ASR 误识别写入的垃圾记忆。
     * 只匹配“主玩”被听错后的固定组合，避免误删正常偏好。
     */
    fun purgeBadAsr(): Int {
        val patterns = listOf(
            "%主人行超导%",
            "%主人星超导%",
            "%祝完原神%",
            "%煮完原神%",
            "%祝完星超导%",
            "%煮完星超导%",
            "%我主人原神%"
        )
        var removed = 0
        return try {
            patterns.forEach { p ->
                removed += db.delete("facts", "text LIKE ?", arrayOf(p))
            }
            if (removed > 0) Log.i(TAG, "memory purge bad_asr=$removed")
            removed
        } catch (e: Throwable) {
            Log.w(TAG, "purgeBadAsr failed: ${e.message}")
            removed
        }
    }

    // ---------------- 抽取规则 ----------------

    private data class Draft(val kind: String, val text: String, val tags: String)

    private fun draftsFrom(text: String): List<Draft> {
        val t = text.trim()
        val out = LinkedHashMap<String, Draft>()

        // 1. 明确要求记住：只取“记住”后面的短句。
        val markers = listOf("记住", "记一下", "帮我记", "记着", "别忘了", "记得")
        val marker = markers.map { it to t.indexOf(it) }
            .filter { it.second >= 0 }
            .minByOrNull { it.second }
        if (marker != null) {
            val tail = t.substring(marker.second + marker.first.length)
                .trim().trim('，', ',', '。', '.', '！', '!', '：', ':')
            if (tail.length in 2..80) {
                out["explicit:$tail"] = Draft("explicit", tail, inferTags(tail))
            }
        }

        fun add(kind: String, value: String) {
            val v = clean(value)
            if (v.length >= 2) out["$kind:$v"] = Draft(kind, v, inferTags(v))
        }

        Regex("""我(?:很|最|比较|超|特别)?(?:喜欢|爱|偏爱|中意)([^，。！？!?；;]{1,40})""")
            .findAll(t).forEach { add("preference", "喜欢" + it.groupValues[1]) }
        Regex("""我(?:不喜欢|讨厌|受不了|最烦|雷|怕|忌口|过敏)([^，。！？!?；;]{1,40})""")
            .findAll(t).forEach { add("dislike", "不喜欢" + it.groupValues[1]) }
        Regex("""(?:^|[，。！？!?；;\s])(?:我)?(?:主玩|最常玩|本命|常用|主力)([^，。！？!?；;]{1,30})""")
            .findAll(t).forEach { add("character", "主玩" + it.groupValues[1]) }
        Regex("""(?:我喜欢玩|我爱用)([^，。！？!?；;]{1,24}?)(?:角色|主c|主C|队|队伍)""")
            .findAll(t).forEach { add("character", it.groupValues[1]) }
        Regex("""我(?:一般|通常|平时|每天|经常)?(?:都)?([^，。！？!?；;]{0,10})(?:点|:)?(?:睡|睡觉|起床|醒来|午睡)""")
            .findAll(t).forEach {
                val v = ("作息：" + it.value.trim()).take(60)
                add("schedule", v)
            }
        if (t.contains("熬夜") && t.contains("我")) add("schedule", "作息：" + t.take(40))
        return out.values.toList()
    }

    private fun profileFrom(text: String): Map<String, String> {
        val out = LinkedHashMap<String, String>()
        Regex("""(?:以后|请)?(?:叫我|称呼我|喊我)([^，。！？!?；;\s]{1,12})""")
            .find(text)?.groupValues?.get(1)?.let { out["name"] = it }
        Regex("""我是([\u4e00-\u9fff]{2,12}?)人""")
            .find(text)?.groupValues?.get(1)?.let { out["hometown"] = it }
        Regex("""(?:我老家在|我老家是|我来自)([\u4e00-\u9fff]{2,12})""")
            .find(text)?.groupValues?.get(1)?.let { out["hometown"] = it }
        Regex("""(?:我)?(?:主玩|本名|本命|最喜欢玩|最常玩)([^，。！？!?；;]{1,24})""")
            .find(text)?.groupValues?.get(1)?.let {
                val value = it.trim()
                if (value.contains("原神") || value.contains("星穹铁道") ||
                    value.contains("崩坏") || value.contains("绝区零") || value.contains("鸣潮")
                ) {
                    out["game"] = value.take(24)
                } else {
                    val c = GenshinKnowledge.firstCharacterIn(value) ?: value.take(16)
                    out["character"] = c
                }
            }
        Regex("""我(?:最)?(?:讨厌|不喜欢|受不了|雷|忌口|过敏)([^，。！？!?；;]{1,30})""")
            .find(text)?.groupValues?.get(1)?.let { out["taboo"] = it }
        if (text.contains("我") && Regex("""(?:睡|起床|熬夜|午睡|作息)""").containsMatchIn(text)) {
            out["schedule"] = text.take(48)
        }
        if (text.contains("我") && Regex("""(?:喜欢|爱喝|常喝|每天喝)""").containsMatchIn(text)) {
            Regex("""(?:喜欢|爱喝|常喝|每天喝)([^，。！？!?；;]{1,20})""")
                .find(text)?.groupValues?.get(1)?.let { out["drink"] = it }
        }
        return out
    }

    private fun inferTags(text: String): String {
        val tags = LinkedHashSet<String>()
        TAG_WORDS.forEach { if (text.contains(it)) tags.add(it) }
        GenshinKnowledge.characterNames.forEach { if (text.contains(it)) tags.add(it) }
        Regex("[A-Za-z0-9_]{2,}").findAll(text).forEach { tags.add(it.value) }
        return tags.joinToString(" ").take(160)
    }

    private fun getProfileMap(): Map<String, String> = try {
        db.query("profile", arrayOf("key", "value"), null, null, null, null, null)
            .use { c ->
                val m = LinkedHashMap<String, String>()
                while (c.moveToNext()) m[c.getString(0)] = c.getString(1)
                m
            }
    } catch (e: Throwable) {
        emptyMap()
    }

    private fun trimFacts() {
        try {
            db.execSQL(
                "DELETE FROM facts WHERE id NOT IN (SELECT id FROM facts ORDER BY updated_at DESC LIMIT $MAX_FACTS)"
            )
        } catch (_: Throwable) {
        }
    }

    private fun clean(raw: String): String =
        raw.replace(Regex("\\s+"), " ")
            .trim()
            .trim('，', ',', '。', '.', '！', '!', '？', '?', '；', ';', '：', ':', ' ')

    private fun tokens(raw: String): List<String> {
        val s = raw.lowercase(Locale.ROOT)
        val out = LinkedHashSet<String>()
        Regex("[a-z0-9_]{2,}").findAll(s).forEach { out.add(it.value) }
        Regex("[\\u4e00-\\u9fff]+").findAll(s).forEach { m ->
            val run = m.value
            if (run.length <= 4) out.add(run)
            for (i in 0 until run.length - 1) out.add(run.substring(i, i + 2))
            if (run.length > 4) out.add(run)
        }
        return out.filter { it.length >= 2 && it !in STOPWORDS }
    }
}
