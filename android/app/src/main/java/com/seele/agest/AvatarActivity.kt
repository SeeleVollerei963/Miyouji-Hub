package com.seele.agest

import android.os.Bundle
import com.badlogic.gdx.ApplicationListener
import com.badlogic.gdx.Gdx
import com.badlogic.gdx.InputAdapter
import com.badlogic.gdx.backends.android.AndroidApplication
import com.badlogic.gdx.graphics.GL20
import com.badlogic.gdx.graphics.OrthographicCamera
import com.badlogic.gdx.graphics.g2d.PolygonSpriteBatch
import com.badlogic.gdx.utils.viewport.FitViewport

/**
 * 最小 Spine 验证页：
 * - 加载 assets/spine/SeeleSpine01
 * - 播放 1_idle
 * - 点击屏幕播放 3_WaveHands，然后回到 idle
 *
 * 先验证 4.1.24 资产能在 Android 上跑，再接进主界面。
 */
class AvatarActivity : AndroidApplication(), ApplicationListener {

    private lateinit var batch: PolygonSpriteBatch
    private lateinit var camera: OrthographicCamera
    private lateinit var viewport: FitViewport
    private lateinit var bundle: SpineBundle

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(initializeForView(this))
    }

    override fun create() {
        batch = PolygonSpriteBatch()
        camera = OrthographicCamera()
        viewport = FitViewport(VIEW_W, VIEW_H, camera)
        camera.position.set(VIEW_W / 2f, VIEW_H / 2f, 0f)
        camera.update()

        bundle = SpineBundle(
            Gdx.files.internal("spine/SeeleSpine01.atlas"),
            Gdx.files.internal("spine/SeeleSpine01.skel")
        )
        bundle.playIdle()
        bundle.advance(0f)
        bundle.fitToBody(VIEW_W / 2f, 36f, VIEW_H * 0.82f, VIEW_W * 1.10f)
        bundle.advance(0f)

        Gdx.input.setInputProcessor(object : InputAdapter() {
            override fun touchDown(screenX: Int, screenY: Int, pointer: Int, button: Int): Boolean {
                bundle.wave()
                return true
            }
        })
    }

    override fun render() {
        Gdx.gl.glClearColor(0.043f, 0.035f, 0.070f, 1f)
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT)
        val delta = Gdx.graphics.deltaTime.coerceAtMost(1f / 20f)
        bundle.advance(delta)

        viewport.apply()
        batch.projectionMatrix = camera.combined
        batch.begin()
        bundle.renderer.draw(batch, bundle.skeleton)
        batch.end()
    }

    override fun resize(width: Int, height: Int) {
        viewport.update(width, height, true)
    }

    override fun pause() {
        // AndroidApplication handles the GL lifecycle.
    }

    override fun resume() {
        // AndroidApplication handles the GL lifecycle.
    }

    override fun dispose() {
        if (::batch.isInitialized) batch.dispose()
        if (::bundle.isInitialized) bundle.dispose()
    }

    companion object {
        private const val VIEW_W = 600f
        private const val VIEW_H = 900f
    }
}
