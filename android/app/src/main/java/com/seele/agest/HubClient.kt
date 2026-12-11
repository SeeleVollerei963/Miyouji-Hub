package com.seele.agest

import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import java.net.URLEncoder
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

/** 中枢会话的进程内状态，供设置页与状态栏展示。 */
object HubRuntime {
    @Volatile var connected: Boolean = false
    @Volatile var clients: Int = 0
    @Volatile var resin: Int = -1
    @Volatile var maxResin: Int = -1
    @Volatile var tasks: String = ""
    @Volatile var expedition: String = ""
    @Volatile var updatedAt: Long = 0L
    @Volatile var reconnectCount: Int = 0
    /** 连续失败 ≥3 次后进入离线模式：不再刷屏重连，改为慢速重试并提示检查电脑。 */
    @Volatile var offlineMode: Boolean = false
    /** 下次重连的时间点（供界面显示倒计时/提示）。 */
    @Volatile var nextRetryAt: Long = 0L
    @Volatile var retryDelaySec: Int = 0
    @Volatile var backfillUntil: Long = 0L
    @Volatile var bgi: String = ""
    @Volatile var starPower: Int = -1
    @Volatile var starMax: Int = -1
    @Volatile var starRecoverSec: Int = -1
    @Volatile var starUid: String = ""
    @Volatile var starServer: String = ""
    @Volatile var starAt: Long = 0L
    @Volatile var starDailyDone: Int = -1
    @Volatile var starDailyTotal: Int = -1
    @Volatile var hubName: String = ""
    @Volatile var proto: Int = 0
    @Volatile var lastMsgAt: Long = 0L
    @Volatile var latencyMs: Int = -1
    @Volatile var pendingStatusAt: Long = 0L
    @Volatile var forceRediscover: Boolean = false
    @Volatile var hubVersion: String = ""
    @Volatile var hubVersionCode: Long = 0L
    @Volatile var minHubCode: Long = 0L
    @Volatile var minHub: String = ""
    /** 中枢版本低于协议要求时为 true（hello.min_hub_code > version_code），界面提示升级中枢。 */
    @Volatile var hubTooOld: Boolean = false
    val lastSpoken = java.util.concurrent.ConcurrentHashMap<String, Long>()
    private val logRing = ArrayDeque<String>(20)

    fun hubLog(line: String) {
        val ts = java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.getDefault()).format(java.util.Date())
        synchronized(logRing) {
            if (logRing.size >= 20) logRing.removeFirst()
            logRing.addLast(ts + "  " + line)
        }
    }

    fun hubLogs(): List<String> = synchronized(logRing) { logRing.toList() }

    private val seq = AtomicInteger(0)

    /** 中枢事件用递减的负数 id，避免与旧桥（正数）和米游社事件（时间戳负数）撞号。 */
    fun nextEventId(): Int = -1_500_000_000 + seq.incrementAndGet()
}

/**
 * 米游姬中枢 WebSocket 客户端（OkHttp 4.12）。
 * 协议：ws://host:port/?token=..&device=..，服务端下发 hello/event/status/unlock_phone。
 */
class HubClient(
    private val endpoint: HubEndpoint,
    private val device: String,
    private val listener: Listener
) {
    interface Listener {
        fun onOpen()
        fun onMessage(text: String)
        fun onClosed(code: Int, reason: String)
        fun onFailure(t: Throwable)
    }

    private val http = OkHttpClient.Builder()
        .connectTimeout(4, TimeUnit.SECONDS)
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .pingInterval(20, TimeUnit.SECONDS)
        .build()

    @Volatile private var ws: WebSocket? = null

    fun connect() {
        val dev = URLEncoder.encode(device, "UTF-8")
        val tok = URLEncoder.encode(endpoint.token, "UTF-8")
        val url = "ws://${endpoint.host}:${endpoint.port}/?token=$tok&device=$dev"
        val req = Request.Builder().url(url).build()
        ws = http.newWebSocket(req, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                listener.onOpen()
            }

            override fun onMessage(webSocket: WebSocket, text: String) {
                listener.onMessage(text)
            }

            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                listener.onClosed(code, reason)
            }

            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                listener.onFailure(t)
            }
        })
    }

    fun send(text: String): Boolean = ws?.send(text) == true

    fun close() {
        runCatching { ws?.close(1000, "bye") }
        ws = null
        runCatching { http.dispatcher.executorService.shutdown() }
        runCatching { http.connectionPool.evictAll() }
    }
}
