package com.seele.agest

import android.util.Base64
import java.security.MessageDigest
import javax.crypto.Cipher
import javax.crypto.spec.GCMParameterSpec
import javax.crypto.spec.SecretKeySpec

/** WebSocket 应用层加密：AES-256-GCM，密钥由中枢 Token 派生（与 PC 端一致）。 */
object HubCrypto {
    private const val PREFIX = "ENC1:"
    private const val AAD = "ENC1:"

    private fun key(token: String): ByteArray =
        MessageDigest.getInstance("SHA-256")
            .digest(("miyouji-hub:" + token).toByteArray(Charsets.UTF_8))

    fun isEncrypted(frame: String): Boolean = frame.startsWith(PREFIX)

    fun encrypt(token: String, plain: String): String {
        return try {
            val nonce = ByteArray(12).also { java.security.SecureRandom().nextBytes(it) }
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.ENCRYPT_MODE, SecretKeySpec(key(token), "AES"), GCMParameterSpec(128, nonce))
            cipher.updateAAD(AAD.toByteArray(Charsets.UTF_8))
            val ct = cipher.doFinal(plain.toByteArray(Charsets.UTF_8))
            PREFIX + Base64.encodeToString(nonce + ct, Base64.NO_WRAP)
        } catch (t: Throwable) {
            plain
        }
    }

    fun decrypt(token: String, frame: String): String? {
        if (!isEncrypted(frame)) return frame
        return try {
            val raw = Base64.decode(frame.substring(PREFIX.length), Base64.NO_WRAP)
            val nonce = raw.copyOfRange(0, 12)
            val ct = raw.copyOfRange(12, raw.size)
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.DECRYPT_MODE, SecretKeySpec(key(token), "AES"), GCMParameterSpec(128, nonce))
            cipher.updateAAD(AAD.toByteArray(Charsets.UTF_8))
            String(cipher.doFinal(ct), Charsets.UTF_8)
        } catch (t: Throwable) {
            null
        }
    }
}
