package com.seele.agest

import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetSocketAddress

/** 中枢广播里带出的连接参数（MIYOUJI_HUB:IP:WS端口:Token:中枢ID，旧版中枢可能没有第 5 段）。 */
data class HubEndpoint(
    val host: String,
    val port: Int,
    val token: String,
    val hubId: String = "",
)

/**
 * 监听 PC 端 UDP 广播，自动发现米游姬中枢。
 * 只收内网广播，不访问外网。
 */
object HubDiscovery {
    const val PORT = 18000
    private const val PREFIX = "MIYOUJI_HUB:"

    suspend fun discover(timeoutMs: Long = 4500L): HubEndpoint? = withContext(Dispatchers.IO) {
        val deadline = System.currentTimeMillis() + timeoutMs
        var sock: DatagramSocket? = null
        try {
            sock = DatagramSocket(null).apply {
                reuseAddress = true
                bind(InetSocketAddress(PORT))
                soTimeout = 500
            }
            val buf = ByteArray(512)
            while (System.currentTimeMillis() < deadline) {
                val packet = DatagramPacket(buf, buf.size)
                val got = runCatching { sock.receive(packet); true }.getOrDefault(false)
                if (!got) continue
                val text = String(packet.data, 0, packet.length, Charsets.UTF_8).trim()
                if (!text.startsWith(PREFIX)) continue
                val parts = text.removePrefix(PREFIX).split(':')
                if (parts.size < 2) continue
                val host = parts[0].trim()
                val port = parts[1].toIntOrNull() ?: continue
                val token = parts.getOrElse(2) { "" }.trim()
                val hubId = parts.getOrElse(3) { "" }.trim()
                if (host.isBlank() || port !in 1..65535) continue
                Log.i("SeeleAgest", "hub discovered $host:$port id=$hubId")
                return@withContext HubEndpoint(host, port, token, hubId)
            }
            null
        } catch (e: Throwable) {
            Log.w("SeeleAgest", "hub discovery failed: ${e.javaClass.simpleName}")
            null
        } finally {
            runCatching { sock?.close() }
        }
    }
}
