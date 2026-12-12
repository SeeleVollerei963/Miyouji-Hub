package com.seele.agest

import android.app.Service
import android.content.Intent
import android.os.IBinder
import android.os.PowerManager
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.withTimeoutOrNull
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeout
import org.json.JSONObject

class AssistantService : Service() {

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    /** 网络恢复/手动重连时用来打断退避等待。 */
    private val hubWake = kotlinx.coroutines.channels.Channel<Unit>(kotlinx.coroutines.channels.Channel.CONFLATED)
    private var pollJob: Job? = null
    private var mihoyoJob: Job? = null
    private val mihoyo = MihoyoClient()
    private lateinit var prefs: Prefs
    private var wakeLock: PowerManager.WakeLock? = null
    private var diagJob: Job? = null
    private var hubJob: Job? = null
    @Volatile private var hubClient: HubClient? = null
    @Volatile private var hubEncrypted = false
    @Volatile private var hubUpdateBlockedUntil = 0L
    @Volatile private var hubToken = ""

    private val chargeHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val chargeTick = object : Runnable {
        override fun run() {
            runCatching { ChargeNotifier.check(this@AssistantService) }
            chargeHandler.postDelayed(this, 1_000L)
        }
    }


    private fun starrailSpeak(title: String, content: String) {
        val t = title + " " + content
        // 台词必须逐字命中 manifest 里的 text（StandbyVoiceBank 按 normalizeText 精确匹配），
        // 所以这里统一用三个角色都存在、且语义对齐的现成句子，避免后台播报静默。
        val line = when {
            t.contains("锄大地") -> "一条龙跑完啦，今天也辛苦了。"
            t.contains("每日实训") && t.contains("完成") -> "任务完成啦"
            t.contains("模拟宇宙") && (t.contains("完成") || t.contains("领取")) -> "做完了，真棒。"
            t.contains("开拓力") && (t.contains("回满") || t.contains("溢出")) -> "体力溢出来啦，快去清一下吧。"
            t.contains("遗器背包") -> "满载而归"
            t.contains("通关") -> "做完了，真棒。"
            t.contains("新版本") -> "有新的动静。"
            t.contains("错误") || t.contains("失败") -> "这里出了点问题，先停一下好吗？"
            else -> null
        } ?: return
        val character = SpineSkins.currentCharacter(prefs)
        val generic = "完成了，辛苦了。"
        // 少数句子在各角色语音包里文案略有差异（如芙莉莲的「有新的动静呢～」），一并作为候选。
        val alt = if (t.contains("新版本")) "有新的动静呢～" else null
        runCatching {
            StandbyVoiceBank.playAny(this, character, listOfNotNull(line, alt, generic))
        }
    }

    override fun onCreate() {
        registerNetWatch()
        super.onCreate()
        AppContextHolder.init(this)
        prefs = Prefs(this)
        NotificationHelper.createChannels(this)
        startForeground(1, NotificationHelper.serviceNotification(this))
        chargeHandler.postDelayed(chargeTick, 8_000L)
        DiagLog.log("service", "create version=${AppInfo.shortVersion}")
        val pm = getSystemService(PowerManager::class.java)
        wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "SeeleAgest::poll").apply {
            setReferenceCounted(false)
            acquire()
        }
        val ignoring = pm.isIgnoringBatteryOptimizations(packageName)
        DiagLog.log("service", "batteryOptIgnored=$ignoring")
        DiagAlarm.schedule(this)
        ChargeNotifier.register(this)
        pollJob = scope.launch { pollLoop() }
        mihoyoJob = scope.launch { mihoyoLoop() }
        diagJob = scope.launch {
            while (scope.isActive) {
                delay(5 * 60 * 1000L)
                DiagLog.snapshot(this@AssistantService, "heartbeat")
            }
        }
        hubJob = scope.launch { hubLoop() }
    }

    // 网络恢复时立刻打断退避，避免 Wi-Fi 回来后还要等 30s。
    private val netCallback = object : android.net.ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: android.net.Network) {
            if (!HubRuntime.connected) {
                DiagLog.log("hub", "network available，触发立即重连")
                hubWake.trySend(Unit)
            }
        }
    }
    private var netRegistered = false

    private fun registerNetWatch() {
        if (netRegistered) return
        runCatching {
            val cm = getSystemService(android.content.Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
            cm.registerDefaultNetworkCallback(netCallback)
            netRegistered = true
            DiagLog.log("hub", "network callback registered")
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        intent?.getStringExtra("debugGame")?.let { g ->
            prefs.gameMode = g
            sendBroadcast(android.content.Intent("com.seele.agest.GAME_MODE").setPackage(packageName))
        }
        intent?.getStringExtra("debugStarPower")?.toIntOrNull()?.let { pw ->
            HubRuntime.starPower = pw
            HubRuntime.starMax = intent.getStringExtra("debugStarMax")?.toIntOrNull() ?: 240
            HubRuntime.starAt = System.currentTimeMillis()
            sendBroadcast(android.content.Intent("com.seele.agest.GAME_MODE").setPackage(packageName))
        }
        if (pollJob?.isActive != true) {
            pollJob = scope.launch { pollLoop() }
        }
        return START_STICKY
    }

    private suspend fun pollLoop() {
        var lastId = prefs.lastEventId
        while (scope.isActive) {
            runCatching { ChargeNotifier.check(this) }
            delay(5000)
        }
    }

    private suspend fun mihoyoLoop() {
        while (scope.isActive) {
            if (System.currentTimeMillis() < prefs.mihoyoRiskBlockedUntil) {
                hubDelay(60_000L)
                continue
            }
            if (false && !prefs.petMode && prefs.mihoyoCookie.isNotBlank() && prefs.mihoyoUid.isNotBlank()) {
                mihoyo.fetchDailyNote(
                    prefs.mihoyoCookie,
                    prefs.mihoyoUid,
                    prefs.mihoyoServer,
                    prefs.mihoyoDeviceId
                ).onSuccess { note ->
                    prefs.mihoyoCookieExpired = false
                    prefs.mihoyoRiskBlockedUntil = 0L
                    prefs.mihoyoNote = "树脂 ${note.resin}/${note.maxResin} · 委托 " +
                        "${note.taskDone}/${note.taskTotal} · 派遣 " +
                        "${note.expeditionDone}/${note.expeditionTotal}"
                    val full = note.maxResin > 0 && note.resin >= note.maxResin
                    if (full && !prefs.mihoyoResinFullNotified) {
                        prefs.mihoyoResinFullNotified = true
                        val now = System.currentTimeMillis()
                        EventRepository.add(
                            listOf(
                                SeeleEvent(
                                    id = -(now / 1000).toInt(),
                                    event = "mihoyo.resin",
                                    message = "原粹树脂已满 ${note.resin}/${note.maxResin}",
                                    receivedAt = SimpleDateFormat(
                                        "yyyy-MM-dd HH:mm:ss",
                                        Locale.getDefault()
                                    ).format(Date(now)),
                                    screenshotUrl = null,
                                    screenshotQuality = null,
                                    priority = "normal"
                                )
                            )
                        )
                    } else if (!full) {
                        prefs.mihoyoResinFullNotified = false
                    }
                    maybeFetchRoster()
                }.onFailure { e ->
                    if (e is MihoyoAuthExpired) {
                        alertMihoyoExpired()
                    } else if (e is MihoyoRiskControl) {
                        prefs.mihoyoRiskBlockedUntil =
                            System.currentTimeMillis() + 6 * 60 * 60 * 1000L
                    }
                }
            }
            delay(5 * 60 * 1000L)
        }
    }

    /** 养成数据每 6 小时刷新一次；有变化时进事件流，没变化只更新设置页。 */
    private suspend fun maybeFetchRoster() {
        val now = System.currentTimeMillis()
        if (prefs.mihoyoRoster.isNotBlank() && now - prefs.mihoyoRosterAt < 6 * 60 * 60 * 1000L) return
        mihoyo.fetchRoster(
            prefs.mihoyoCookie,
            prefs.mihoyoUid,
            prefs.mihoyoServer,
            prefs.mihoyoDeviceId
        ).onSuccess { roster ->
            val text = "养成 · 角色 ${roster.count} 名 · 最高 ${roster.maxLevel} 级 · " +
                "五星 ${roster.fiveStar} · 命座 ${roster.constellations}"
            val changed = text != prefs.mihoyoRoster
            prefs.mihoyoRosterAt = now
            prefs.mihoyoRoster = text
            if (changed) {
                val event = SeeleEvent(
                    id = -(now / 1000).toInt() - 7,
                    event = "mihoyo.roster",
                    message = text,
                    receivedAt = SimpleDateFormat(
                        "yyyy-MM-dd HH:mm:ss",
                        Locale.getDefault()
                    ).format(Date(now)),
                    screenshotUrl = null,
                    screenshotQuality = null,
                    priority = "normal"
                )
                EventRepository.add(listOf(event))
            }
        }
    }

    private fun alertMihoyoExpired() {
        if (prefs.mihoyoCookieExpired) return
        prefs.mihoyoCookieExpired = true
        NotificationHelper.showMihoyoExpired(this)
        val now = System.currentTimeMillis()
        EventRepository.add(
            listOf(
                SeeleEvent(
                    id = -(now / 1000).toInt(),
                    event = "mihoyo.auth",
                    message = "米游社登录已失效，请重新扫码",
                    receivedAt = SimpleDateFormat(
                        "yyyy-MM-dd HH:mm:ss",
                        Locale.getDefault()
                    ).format(Date(now)),
                    screenshotUrl = null,
                    screenshotQuality = null,
                    priority = "high"
                )
            )
        )
    }

    // ---------------- 米游姬中枢（WebSocket 直连，见手册） ----------------

    private suspend fun hubDelay(ms: Long) {
        if (ms <= 0L) return
        withTimeoutOrNull(ms) { hubWake.receive() }
    }

    private suspend fun hubLoop() {
        var failures = 0
        var attemptsSinceDiscovery = 0
        while (scope.isActive) {
            if (System.currentTimeMillis() < hubUpdateBlockedUntil) {
                hubDelay(60_000L)
                continue
            }
            var ep = currentHub()
            if (ep == null) {
                // 离线模式后只在必要时广播发现（省电），且发现窗口更短。
                val offline = HubRuntime.offlineMode
                attemptsSinceDiscovery += 1
                if (offline && attemptsSinceDiscovery % 3 != 0) {
                    val wait = retryDelaySec(failures)
                    HubRuntime.retryDelaySec = wait
                    HubRuntime.nextRetryAt = System.currentTimeMillis() + wait * 1000L
                    hubDelay(wait * 1000L)
                    continue
                }
                var found = HubDiscovery.discover(if (offline) 3000L else 6000L)
                // 防串台：已记住中枢 ID 时，忽略其他电脑的广播
                if (found != null && found.hubId.isNotBlank() && prefs.hubId.isNotBlank() &&
                    !found.hubId.equals(prefs.hubId, ignoreCase = true)
                ) {
                    // 原中枢彻底下线（重装/换机/换了 ID）时不能永远锁死在旧 ID：
                    // 连续失败 2 次后允许切换到广播里发现的新中枢。
                    if (failures >= 2) {
                        DiagLog.log("hub", "旧中枢 ${prefs.hubId} 已下线，切换到 ${found.hubId}")
                    } else {
                        DiagLog.log("hub", "忽略其他中枢 ${found.hubId}（已绑定 ${prefs.hubId}，失败 $failures）")
                        found = null
                    }
                }
                if (found == null) {
                    failures += 1
                    markHubFailure(failures)
                    val wait = retryDelaySec(failures)
                    HubRuntime.retryDelaySec = wait
                    HubRuntime.nextRetryAt = System.currentTimeMillis() + wait * 1000L
                    DiagLog.log("hub", "discovery timeout failures=$failures，${wait}s 后重试")
                    hubDelay(wait * 1000L)
                    continue
                }
                saveHub(found)
                ep = found
            }
            attemptsSinceDiscovery = 0
            val ok = runHubSession(ep)
            hubClient = null
            if (ok) failures = 0 else failures += 1
            markHubFailure(failures)
            if (!ok && failures >= 3 && prefs.hubEndpoint.isNotBlank()) {
                // 中枢重启后 WebSocket 端口会变，旧地址失效时回到广播发现
                prefs.hubEndpoint = ""
                DiagLog.log("hub", "endpoint 失效，重新广播发现")
            }
            val wait = retryDelaySec(failures)
            HubRuntime.retryDelaySec = wait
            HubRuntime.nextRetryAt = System.currentTimeMillis() + wait * 1000L
            hubDelay(wait * 1000L)
        }
    }

    /** 失败 1~2 次按秒级退避；第 3 次起进入离线模式，慢速 30s 重试，避免刷屏与耗电。 */
    private fun retryDelaySec(failures: Int): Int = when {
        failures <= 0 -> 1
        failures == 1 -> 2
        failures == 2 -> 5
        failures == 3 -> 10
        failures == 4 -> 20
        else -> 30
    }

    private fun markHubFailure(failures: Int) {
        HubRuntime.offlineMode = failures >= 3
        HubRuntime.reconnectCount = failures.coerceAtMost(3)
    }

    private fun currentHub(): HubEndpoint? {
        val ep = prefs.hubEndpoint
        if (ep.isBlank()) return null
        val host = ep.substringBeforeLast(':')
        val port = ep.substringAfterLast(':').toIntOrNull() ?: return null
        if (host.isBlank() || port !in 1..65535) return null
        return HubEndpoint(host, port, prefs.hubToken)
    }

    private fun saveHub(ep: HubEndpoint) {
        prefs.hubEndpoint = "${ep.host}:${ep.port}"
        if (ep.hubId.isNotBlank()) prefs.hubId = ep.hubId
        // 中枢关闭「广播携带令牌」时 token 为空：沿用已保存的令牌，避免把可用连接冲掉。
        if (ep.token.isNotBlank()) prefs.hubToken = ep.token
        prefs.hubLastSeenAt = System.currentTimeMillis()
    }

    private suspend fun runHubSession(ep: HubEndpoint): Boolean {
        hubToken = ep.token
        val done = CompletableDeferred<Boolean>()
        val device = runCatching { android.os.Build.MODEL }.getOrDefault("phone")
            .replace(' ', '_').take(24)
        val c = HubClient(ep, device, object : HubClient.Listener {
            override fun onOpen() {
                val wasOffline = HubRuntime.reconnectCount > 0 || HubRuntime.offlineMode
                HubRuntime.connected = true
                if (wasOffline) HubRuntime.backfillUntil = System.currentTimeMillis() + 8_000L
                HubRuntime.reconnectCount = 0
                HubRuntime.offlineMode = false
                HubRuntime.nextRetryAt = 0L
                HubRuntime.retryDelaySec = 0
                HubRuntime.forceRediscover = false
                HubRuntime.hubLog("ws open ${ep.host}:${ep.port}")
                BridgeLink.note(true)
                prefs.hubLastSeenAt = System.currentTimeMillis()
                HubRuntime.lastMsgAt = System.currentTimeMillis()
                DiagLog.log("hub", "ws open ${ep.host}:${ep.port}")
                sendPhoneStatus()
            }

            override fun onMessage(text: String) {
                prefs.hubLastSeenAt = System.currentTimeMillis()
                HubRuntime.lastMsgAt = System.currentTimeMillis()
                runCatching {
                    val body = if (HubCrypto.isEncrypted(text)) HubCrypto.decrypt(hubToken, text) else text
                    if (body != null) {
                        runCatching { DiagLog.log("hub", "rx len=${text.length} lead=${body.take(60)}") }
                        handleHubMessage(body)
                    } else {
                        DiagLog.log("hub", "rx decrypt-fail len=${text.length}")
                    }
                }
            }

            override fun onClosed(code: Int, reason: String) {
                HubRuntime.connected = false
                HubRuntime.reconnectCount = (HubRuntime.reconnectCount + 1).coerceAtMost(99)
                BridgeLink.note(false, "hub closed $code")
                DiagLog.log("hub", "closed code=$code reason=$reason")
                HubRuntime.hubLog("closed code=$code")
                done.complete(code == 1000)
            }

            override fun onFailure(t: Throwable) {
                HubRuntime.connected = false
                HubRuntime.reconnectCount = (HubRuntime.reconnectCount + 1).coerceAtMost(99)
                BridgeLink.note(false, t.javaClass.simpleName)
                DiagLog.log("hub", "fail ${t.javaClass.simpleName}")
                HubRuntime.hubLog("fail ${t.javaClass.simpleName}")
                done.complete(false)
            }
        })
        hubClient = c
        c.connect()
        var statusTick = 0
        val statusJob = scope.launch {
            while (scope.isActive) {
                delay(1_000L)
                if (HubRuntime.forceRediscover) {
                    HubRuntime.forceRediscover = false
                    HubRuntime.offlineMode = false
                    HubRuntime.reconnectCount = 0
                    HubRuntime.nextRetryAt = 0L
                    prefs.hubEndpoint = ""
                    HubRuntime.hubLog("manual rediscover")
                    DiagLog.log("hub", "manual rediscover")
                    runCatching { c.close() }
                    break
                }
                statusTick += 1
                if (statusTick % 18 == 0) sendPhoneStatus()
                if (statusTick % 20 == 0) runCatching { c.send("{\"type\":\"ping\"}") }
                val idle = System.currentTimeMillis() - HubRuntime.lastMsgAt
                if (HubRuntime.lastMsgAt > 0 && idle > 150_000L) {
                    // 半开连接看门狗：150s 无任何下行才重连（中枢 status_query 约 60s 一次，阈值必须大于它）
                    DiagLog.log("hub", "watchdog idle ${idle / 1000}s，主动重连")
                    HubRuntime.hubLog("watchdog idle ${idle / 1000}s")
                    runCatching { c.close() }
                    break
                }
            }
        }
        // 连接阶段最多等 30s；之后每 2s 巡检，150s 无任何下行才主动断开重连（大于中枢 60s 心跳）。
        // 原实现只等 done.await()，socket 半开且回调不来时会挂到 6 小时，是夜间断连不恢复的根因。
        val ok = try {
            val opened = withTimeoutOrNull(30_000L) {
                while (!HubRuntime.connected) delay(200L)
                true
            } ?: false
            DiagLog.log("hub", "session opened=$opened")
            if (!opened) {
                false
            } else {
                var result = false
                withTimeout(6 * 60 * 60 * 1000L) {
                    while (isActive) {
                        val r = withTimeoutOrNull(2_000L) { done.await() }
                        if (r != null) { result = r; break }
                        if (!HubRuntime.connected) break
                        val idle = System.currentTimeMillis() - HubRuntime.lastMsgAt
                        if (idle > 150_000L) {
                            DiagLog.log("hub", "watchdog idle ${idle / 1000}s，主动重连")
                            HubRuntime.hubLog("watchdog idle，主动重连")
                            runCatching { c.close() }
                            break
                        }
                    }
                }
                result
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            false
        } finally {
            statusJob.cancel()
            runCatching { c.close() }
        }
        HubRuntime.connected = false
        return ok
    }

    private fun handleHubMessage(text: String) {
        val obj = runCatching { JSONObject(text) }.getOrNull() ?: return
        when (obj.optString("type")) {
            "hello" -> {
                HubRuntime.hubName = obj.optString("hub", HubRuntime.hubName)
                HubRuntime.proto = obj.optInt("proto", 0)
                HubRuntime.hubVersion = obj.optString("version", HubRuntime.hubVersion)
                HubRuntime.minHub = obj.optString("min_hub", HubRuntime.minHub)
                HubRuntime.hubVersionCode = obj.optLong("version_code", 0L)
                HubRuntime.minHubCode = obj.optLong("min_hub_code", 0L)
                prefs.hubProto = HubRuntime.proto
                obj.optJSONObject("app")?.let { app ->
                    prefs.hubAppLatest = app.optString("latest", "")
                    prefs.hubAppMin = app.optString("min", "")
                }
                // v2 才有的加密链路：proto<2 一律走明文，避免老中枢收不到。
                val encName = obj.optString("enc")
                hubEncrypted = HubRuntime.proto >= 2 && encName.contains("aes") && hubToken.isNotBlank()
                // 中枢自报的最低版本高于自身版本：提示升级中枢。
                HubRuntime.hubTooOld = HubRuntime.minHubCode > 0L &&
                        HubRuntime.hubVersionCode > 0L &&
                        HubRuntime.hubVersionCode < HubRuntime.minHubCode
                HubRuntime.hubLog(
                    "hello hub=${HubRuntime.hubName} proto=${HubRuntime.proto} ver=${HubRuntime.hubVersion}" +
                        " enc=${if (hubEncrypted) "aes-gcm" else "plain"} tooOld=${HubRuntime.hubTooOld}"
                )
                BridgeLink.note(true)
                prefs.hubLastSeenAt = System.currentTimeMillis()
                sendPhoneStatus()
            }
            "weather" -> {
                // 中枢从 MSN 取数后下发：手机直接采用，不再本地拉取，保证两端数字完全一致。
                val w = obj.optJSONObject("weather")
                if (w != null) {
                    val place = w.optString("place").ifBlank { prefs.weatherCity }
                    val cond = w.optString("condition")
                    val temp = w.optInt("temp", Int.MIN_VALUE)
                    if (temp != Int.MIN_VALUE) {
                        prefs.weatherCity = place
                        prefs.weatherSummary = "$place $cond ${temp}°C"
                        prefs.weatherHubAt = System.currentTimeMillis()
                        prefs.sp.edit().putString("weather_temp", temp.toString()).putString("weather_desc", cond).apply()
                        HubRuntime.hubLog("天气下发：$place $cond ${temp}℃（以中枢为准）")
                        runCatching {
                            sendBroadcast(Intent("com.seele.agest.WEATHER").setPackage(packageName))
                        }
                    }
                }
            }
            "miyoushe_expired" -> {
                HubRuntime.hubLog("米游社 Cookie 已失效：请在中枢「账号」页重新粘贴 Cookie")
                runCatching { NotificationHelper.showMihoyoExpired(this) }
            }
            "voice_stop" -> {
                // 中枢下发打断（用户按全局热键/再次说话）：立刻停播，别再排队
                runCatching { StandbyVoiceBank.stop() }
                HubRuntime.hubLog("语音打断：已停止播报（${obj.optString("reason", "hub")}）")
            }
            "status_query" -> {
                HubRuntime.hubLog("hub 请求状态刷新")
                sendPhoneStatus()
            }
            "need_update" -> {
                val minName = obj.optString("min_name", "")
                val reason = obj.optString("reason", "通信协议已升级")
                HubRuntime.hubLog("hub 要求更新手机端: $reason (min=$minName)")
                hubUpdateBlockedUntil = System.currentTimeMillis() + 10 * 60_000L
                val url = obj.optString("url").ifBlank {
                    "https://github.com/SeeleVollerei963/Miyouji-Hub/releases/latest"
                }
                NotificationHelper.showUpdate(
                    this,
                    minName.ifBlank { "最新版" },
                    url,
                )
            }
            "event" -> obj.optJSONObject("event")?.let { dispatchHubEvent(it) }
            "status" -> obj.optJSONObject("status")?.let { st ->
                HubRuntime.clients = st.optInt("clients", HubRuntime.clients)
                val r = st.optInt("resin", -1)
                if (r >= 0) {
                    HubRuntime.resin = r
                    prefs.resinCache = r
                    prefs.resinAt = System.currentTimeMillis()
                }
                val mr = st.optInt("max_resin", -1)
                if (mr > 0) {
                    HubRuntime.maxResin = mr
                    prefs.resinMax = mr
                }
                val tk = st.optString("tasks", "")
                if (tk.isNotBlank()) HubRuntime.tasks = tk
                val ex = st.optString("expedition", "")
                if (ex.isNotBlank()) HubRuntime.expedition = ex
                st.optJSONObject("miyoushe")?.let { my ->
                val uid = my.optString("uid", "")
                if (uid.isNotBlank()) prefs.mihoyoUid = uid
                val srv = my.optString("server", "")
                if (srv.isNotBlank()) prefs.mihoyoServer = srv
            }
            st.optJSONObject("starrail")?.let { sr ->
                    val pw = sr.optInt("power", -1)
                    if (pw >= 0) HubRuntime.starPower = pw
                    val pm = sr.optInt("power_max", -1)
                    if (pm >= 0) HubRuntime.starMax = pm
                    HubRuntime.starRecoverSec = sr.optInt("recover_sec", HubRuntime.starRecoverSec)
                    HubRuntime.starUid = sr.optString("uid", HubRuntime.starUid)
                    HubRuntime.starServer = sr.optString("server", HubRuntime.starServer)
            HubRuntime.starDailyDone = sr.optInt("daily_done", HubRuntime.starDailyDone)
            HubRuntime.starDailyTotal = sr.optInt("daily_total", HubRuntime.starDailyTotal)
                    HubRuntime.starAt = System.currentTimeMillis()
                    if (HubRuntime.starMax > 0 && HubRuntime.starPower >= HubRuntime.starMax) {
                        val now = System.currentTimeMillis()
                        if (now - prefs.sp.getLong("star_power_notified", 0L) > 6 * 3600_000L) {
                            prefs.sp.edit().putLong("star_power_notified", now).apply()
                            StandbyVoiceBank.playText(this, SpineSkins.currentCharacter(prefs), "开拓者，你的体力溢出啦，快上车！")
                        }
                    }
                }
                if (r >= 0 || mr > 0) HubRuntime.updatedAt = System.currentTimeMillis()
                if (HubRuntime.pendingStatusAt > 0L) {
                    HubRuntime.latencyMs = (System.currentTimeMillis() - HubRuntime.pendingStatusAt).toInt()
                    HubRuntime.pendingStatusAt = 0L
                }
                HubRuntime.bgi = st.optString("bgi", HubRuntime.bgi)
            }
            "automation" -> {
                val game = obj.optString("game", "starrail")
                val title = obj.optString("title", "星铁自动化")
                val content = obj.optString("content", "")
                HubRuntime.hubLog("automation[$game] $title")
                val ev = SeeleEvent(
                    id = HubRuntime.nextEventId(),
                    event = "automation.$game",
                    message = if (content.isBlank()) title else "$title：$content",
                    receivedAt = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.getDefault())
                        .format(Date()),
                    screenshotUrl = null,
                    screenshotQuality = null,
                    priority = null
                )
                val dedupeKey = "auto_" + (title + content).hashCode().toString()
                val lastAt = prefs.sp.getLong(dedupeKey, 0L)
                val nowMs = System.currentTimeMillis()
                val dup = nowMs - lastAt < 10 * 60 * 1000L
                if (!dup) {
                    prefs.sp.edit().putLong(dedupeKey, nowMs).apply()
                    EventRepository.add(listOf(ev))
                    // 事件落库后主动通知主界面刷新：自动化事件以前要等下一条事件才出现在列表里。
                    runCatching {
                        sendBroadcast(Intent("com.seele.agest.EVENT_REFRESH").setPackage(packageName))
                    }
                    if (!AppState.foreground) NotificationHelper.showEvent(this, ev)
                    if (game == "starrail" && !prefs.dnd) {
                        if (prefs.inQuietHours()) {
                            HubRuntime.hubLog("quiet hours: skip starrail voice ${title.take(12)}")
                        } else {
                            starrailSpeak(title, content)
                        }
                    }
                } else {
                    HubRuntime.hubLog("automation dedupe ${title.take(20)}")
                }
            }
            "game" -> {
                val game = obj.optString("game", "genshin")
                prefs.gameMode = game
                HubRuntime.hubLog("切换到游戏模式: $game")
                sendBroadcast(android.content.Intent("com.seele.agest.GAME_MODE").setPackage(packageName))
                NotificationHelper.showReminder(this, if (game == "starrail") "已切换到星铁主题" else "已切换到原神主题")
                if (game == "starrail") {
                    val week = java.text.SimpleDateFormat("yyyy-ww", java.util.Locale.CHINA).format(java.util.Date())
                    if (prefs.sp.getString("star_su_week", "") != week) {
                        prefs.sp.edit().putString("star_su_week", week).apply()
                        StandbyVoiceBank.playText(this, SpineSkins.currentCharacter(prefs), "新的一周，要记得去打模拟宇宙哦~")
                    }
                }
            }
            "unlock_phone", "phone_unlock", "unlock" -> {
                DiagLog.log("hub", "unlock_phone received type=${obj.optString("type")}")
                prefs.kioskLocked = false
                runCatching { KioskActivity.suppressRelock = true }
                KioskActivity.finishSelf()
                AppState.kioskUnlockRequest?.invoke()
            }
            else -> DiagLog.log("hub", "msg unknown type=${obj.optString("type")}")
        }
    }

    private fun dispatchHubEvent(e: JSONObject) {
        val now = System.currentTimeMillis()
        val title = e.optString("title")
        val body = e.optString("body").trim()
        val kind = e.optString("kind").ifBlank { e.optString("type", "bgi") }
        var msg = when {
            body.isBlank() || body == title -> title.ifBlank { "中枢事件" }
            title.isBlank() -> body
            else -> "$title：$body"
        }
        if (now < HubRuntime.backfillUntil) msg = "（离线补发）" + msg
        val ts = e.optDouble("ts", 0.0)
        val ev = SeeleEvent(
            id = HubRuntime.nextEventId(),
            event = kind,
            message = msg,
            receivedAt = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.getDefault())
                .format(Date(if (ts > 0) (ts * 1000).toLong() else now)),
            screenshotUrl = null,
            screenshotQuality = null,
            priority = null
        )
        EventRepository.add(listOf(ev))
        val screenOff = runCatching {
            !(getSystemService(POWER_SERVICE) as PowerManager).isInteractive
        }.getOrDefault(false)
        if (!AppState.foreground || screenOff) {
            NotificationHelper.showEvent(this, ev)
            when {
                !prefs.eventVoice -> DiagLog.log("hub", "announce 跳过：播报开关关闭")
                prefs.inQuietHours() -> DiagLog.log("hub", "announce 跳过：静音时段")
                prefs.dnd -> DiagLog.log("hub", "announce 跳过：勿扰模式")
                else -> {
                    runCatching { ChargeVoice.announce(this, msg) }
                    DiagLog.log("hub", "voice announce: " + msg.take(40))
                }
            }
        }
        if (kind == "bgi") HubRuntime.bgi = body.ifBlank { title }
        DiagLog.log("hub", "event kind=$kind msg=${msg.take(60)}")
        HubRuntime.hubLog("event $kind: " + msg.take(28))
    }

    private var lowPowerLatched = false

    private fun sendPhoneStatus() {
        val c = hubClient ?: return
        HubRuntime.pendingStatusAt = System.currentTimeMillis()
        val battery = runCatching {
            (getSystemService(BATTERY_SERVICE) as android.os.BatteryManager)
                .getIntProperty(android.os.BatteryManager.BATTERY_PROPERTY_CAPACITY)
        }.getOrDefault(-1)
        val wifi = runCatching { WifiInfo.currentSsid(this) }.getOrNull() ?: ""
        val phone = JSONObject().apply {
            put("battery", battery)
            if (prefs.resinCache >= 0) put("resin", prefs.resinCache)
            put("wifi", wifi)
            put("bgi", HubRuntime.bgi)
            val latched = when {
                battery in 1..15 -> true
                battery >= 20 -> false
                else -> lowPowerLatched
            }
            if (battery in 1..100) lowPowerLatched = latched
            put("low_power", latched)
            put("app_version", runCatching { packageManager.getPackageInfo(packageName, 0).versionName }.getOrNull() ?: "")
            put("app_version_code", runCatching {
                packageManager.getPackageInfo(packageName, 0).longVersionCode
            }.getOrNull() ?: 0L)
        }
        val payload = JSONObject().apply {
            put("type", "phone_status")
            put("phone", phone)
        }
        val text = payload.toString()
        c.send(if (hubEncrypted) HubCrypto.encrypt(hubToken, text) else text)
    }

    override fun onDestroy() {
        DiagLog.log("service", "destroy")
        ChargeNotifier.unregister(this)
        pollJob?.cancel()
        mihoyoJob?.cancel()
        diagJob?.cancel()
        hubJob?.cancel()
        runCatching { hubClient?.close() }
        hubClient = null
        scope.cancel()
        wakeLock?.let { if (it.isHeld) it.release() }
        wakeLock = null
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}