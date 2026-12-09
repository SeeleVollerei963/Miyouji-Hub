package com.seele.agest;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.files.FileHandle;
import com.badlogic.gdx.graphics.g2d.TextureAtlas;
import com.badlogic.gdx.math.Vector2;
import com.badlogic.gdx.utils.FloatArray;
import com.esotericsoftware.spine.AnimationState;
import com.esotericsoftware.spine.AnimationStateData;
import com.esotericsoftware.spine.Bone;
import com.esotericsoftware.spine.Skeleton;
import com.esotericsoftware.spine.SkeletonBinary;
import com.esotericsoftware.spine.SkeletonData;
import com.esotericsoftware.spine.SkeletonJson;
import com.esotericsoftware.spine.SkeletonRenderer;
import com.esotericsoftware.spine.Slot;
import com.esotericsoftware.spine.attachments.Attachment;

/**
 * Java 侧负责 Spine 的构造，避开 Kotlin 对 Java 重载/构造器的歧义。
 */
public final class SpineBundle {
    public final TextureAtlas atlas;
    public final SkeletonData data;
    public final Skeleton skeleton;
    public final AnimationState state;
    public final SkeletonRenderer renderer;
    private boolean speaking = false;
    private boolean mouthOpen = false;
    private float mouthTimer = 0f;
    private String hiddenPrefix = null;
    private boolean listeningMode = false;

    public SpineBundle(FileHandle atlasFile, FileHandle skeletonFile) {
        this(atlasFile, skeletonFile, false);
    }

    /** json=true 时用 SkeletonJson 读取编辑器导出 JSON（星铁 Q 版资产）。 */
    public SpineBundle(FileHandle atlasFile, FileHandle skeletonFile, boolean json) {
        atlas = new TextureAtlas(atlasFile);
        if (json) {
            SkeletonJson j = new SkeletonJson(atlas);
            data = j.readSkeletonData(skeletonFile);
        } else {
            SkeletonBinary binary = new SkeletonBinary(atlas);
            data = binary.readSkeletonData(skeletonFile);
        }
        skeleton = new Skeleton(data);
        AnimationStateData stateData = new AnimationStateData(data);
        stateData.setDefaultMix(0.18f);
        state = new AnimationState(stateData);
        renderer = new SkeletonRenderer();
        renderer.setPremultipliedAlpha(true);
    }

    private String idleName() {
        if (hasAnimation("1_idle")) return "1_idle";
        if (hasAnimation("1_idle_hunmi")) return "1_idle_hunmi";
        if (hasAnimation("1_idle_cry")) return "1_idle_cry";
        for (com.esotericsoftware.spine.Animation a : data.getAnimations()) {
            String n = a.getName().toLowerCase();
            if (n.contains("idle") || n.contains("待机") || n.contains("stand") || n.contains("默认")) return a.getName();
        }
        if (data.getAnimations().size > 0) return data.getAnimations().get(0).getName();
        return null;
    }

    public void playIdle() {
        listeningMode = false;
        String name = idleName();
        if (name != null) {
            state.clearTracks();
            state.setAnimation(0, name, true);
        }
    }

    public void playListening() {
        listeningMode = true;
        String name = hasAnimation("6_Thinking") ? "6_Thinking"
            : hasAnimation("1_idle_hunmi") ? "1_idle_hunmi" : idleName();
        if (name != null) {
            state.clearTracks();
            state.setAnimation(0, name, true);
        }
        hideListeningMarks();
    }

    private void hideListeningMarks() {
        for (int i = 0; i < skeleton.getSlots().size; i++) {
            com.esotericsoftware.spine.Slot slot = skeleton.getSlots().get(i);
            String name = slot.getData().getName();
            if (name.startsWith("疑惑") || name.startsWith("卖萌-花")) {
                slot.setAttachment(null);
            }
        }
    }

    public void hideSlotsStartingWith(String prefix) {
        hiddenPrefix = prefix;
        hideHiddenSlots();
    }

    private void hideHiddenSlots() {
        if (hiddenPrefix == null || hiddenPrefix.isEmpty()) return;
        for (int i = 0; i < skeleton.getSlots().size; i++) {
            com.esotericsoftware.spine.Slot slot = skeleton.getSlots().get(i);
            if (slot.getData().getName().startsWith(hiddenPrefix)) slot.setAttachment(null);
        }
    }

    /**
     * 顶边对齐版本：角色放大后统一顶到屏幕上沿，四套皮肤的头顶不会一高一低。
     * topY 是变换后的目标顶边（世界坐标）。
     */
    public void fitToBodyTop(float centerX, float topY, float targetHeight, float maxWidth) {
        skeleton.setPosition(0f, 0f);
        skeleton.setScale(1f, 1f);
        // 校准必须基于 setup pose，不能基于当前 idle/动作姿势，否则同一皮肤会越切越大。
        skeleton.setToSetupPose();
        skeleton.updateWorldTransform();

        Bone head = skeleton.findBone("头");
        if (head == null) head = skeleton.findBone("b_头");
        Bone footL = skeleton.findBone("zuojiao");
        if (footL == null) footL = skeleton.findBone("b_L_FOOT");
        Bone footR = skeleton.findBone("youjiao");
        if (footR == null) footR = skeleton.findBone("b_R_FOOT");
        if (head == null || footL == null || footR == null) {
            fitTo(centerX, topY - targetHeight, targetHeight, maxWidth);
            return;
        }

        float headY = head.getWorldY();
        float footY = Math.min(footL.getWorldY(), footR.getWorldY());
        float bodyTop = headY;
        for (Bone b : skeleton.getBones()) {
            String name = b.getData().getName();
            if (name.startsWith("头") || name.startsWith("前发") ||
                name.startsWith("中刘海") || name.startsWith("右刘海") ||
                name.startsWith("左刘海") || name.startsWith("发") ||
                name.startsWith("b_头") || name.startsWith("b_头顶")) {
                bodyTop = Math.max(bodyTop, b.getWorldY());
            }
        }
        float bodyH = bodyTop - footY;
        if (bodyH <= 0f) {
            fitTo(centerX, topY - targetHeight, targetHeight, maxWidth);
            return;
        }

        float scale = targetHeight / bodyH;
        if (maxWidth > 0f) {
            Vector2 size = new Vector2();
            skeleton.getBounds(new Vector2(), size, new FloatArray());
            if (size.x * scale > maxWidth) scale = maxWidth / size.x;
        }

        Vector2 offset = new Vector2();
        Vector2 size = new Vector2();
        skeleton.getBounds(offset, size, new FloatArray());
        float visibleTop = offset.y + size.y;
        float x = centerX - head.getWorldX() * scale;
        float y = topY - visibleTop * scale;
        skeleton.setScale(scale, scale);
        skeleton.setPosition(x, y);
        skeleton.updateWorldTransform();
        Gdx.app.log(
            "SeeleAgest",
            "fitBodyTop bodyTop=" + bodyTop + " visibleTop=" + visibleTop +
                " bodyH=" + bodyH + " scale=" + scale + " pos=" + x + "," + y
        );
    }

    /**
     * 以“头骨—脚骨”而不是整张包围盒计算身高。
     * 这样发饰、飘带、镰刀等附件不会把角色本体压小。
     */
    public void fitToBody(float centerX, float bottomY, float targetHeight, float maxWidth) {
        skeleton.setPosition(0f, 0f);
        skeleton.setScale(1f, 1f);
        skeleton.updateWorldTransform();

        Bone head = skeleton.findBone("头");
        if (head == null) head = skeleton.findBone("b_头");
        Bone footL = skeleton.findBone("zuojiao");
        if (footL == null) footL = skeleton.findBone("b_L_FOOT");
        Bone footR = skeleton.findBone("youjiao");
        if (footR == null) footR = skeleton.findBone("b_R_FOOT");
        if (head == null || footL == null || footR == null) {
            fitTo(centerX, bottomY, targetHeight, maxWidth);
            return;
        }

        float headY = head.getWorldY();
        float footY = Math.min(footL.getWorldY(), footR.getWorldY());
        // 头骨本身在脖子附近；用头部/刘海骨骼的最高点作为“头顶”，
        // 这样不会把 04 的高发饰当成身高，也不会把本体压小。
        float topY = headY;
        for (Bone b : skeleton.getBones()) {
            String name = b.getData().getName();
            if (name.startsWith("头") || name.startsWith("前发") ||
                name.startsWith("中刘海") || name.startsWith("右刘海") ||
                name.startsWith("左刘海") || name.startsWith("发")) {
                topY = Math.max(topY, b.getWorldY());
            }
        }
        float bodyH = topY - footY;
        if (bodyH <= 0f) {
            fitTo(centerX, bottomY, targetHeight, maxWidth);
            return;
        }

        float scale = targetHeight / bodyH;
        // 以头部骨骼 x 为视觉中心；整体包围盒会被 04 的左侧花枝拉偏。
        float x = centerX - head.getWorldX() * scale;
        float y = bottomY - footY * scale;
        skeleton.setScale(scale, scale);
        skeleton.setPosition(x, y);
        skeleton.updateWorldTransform();
        Gdx.app.log(
            "SeeleAgest",
            "fitBody topY=" + topY + " footY=" + footY + " bodyH=" + bodyH +
                " scale=" + scale + " pos=" + x + "," + y
        );
    }

    /**
     * 按 setup pose 的实际包围盒缩放到统一视觉高度，避免四套模型手调 scale 不一致。
     * bottomY 是脚底/包围盒底边的屏幕位置，centerX 是水平中心。
     */
    /**
     * 按“头骨—脚骨”的真实身体高度校准，和头发/帽子/飘带等附件无关。
     * 六套爱莉希雅用同一 headTopY 与 bodyHeight，身体就必然同高、同位置。
     */
    public void fitToBone(float centerX, float headTopY, float targetBodyHeight) {
        skeleton.setPosition(0f, 0f);
        skeleton.setScale(1f, 1f);
        skeleton.setToSetupPose();
        skeleton.updateWorldTransform();

        Bone head = findBone("头", "b_头", "b_head", "head");
        Bone footL = findBone("zuojiao", "b_L_FOOT", "l_foot", "foot_l");
        Bone footR = findBone("youjiao", "b_R_FOOT", "r_foot", "foot_r");
        if (head == null || footL == null || footR == null) {
            fitTo(centerX, headTopY - targetBodyHeight, targetBodyHeight, 0f);
            return;
        }
        float headY = head.getWorldY();
        float footY = Math.min(footL.getWorldY(), footR.getWorldY());
        float bodyH = headY - footY;
        if (bodyH <= 1f) {
            fitTo(centerX, headTopY - targetBodyHeight, targetBodyHeight, 0f);
            return;
        }
        float scale = targetBodyHeight / bodyH;
        float x = centerX - head.getWorldX() * scale;
        float y = headTopY - headY * scale;
        skeleton.setScale(scale, scale);
        skeleton.setPosition(x, y);
        skeleton.updateWorldTransform();
        Gdx.app.log("SeeleAgest", "fitBone headY=" + headY + " footY=" + footY +
            " bodyH=" + bodyH + " scale=" + scale + " pos=" + x + "," + y);
    }

    /**
     * 按“脚底 + 身体骨高”校准：所有皮肤脚底在同一屏幕位置、头部到脚底同高。
     * 头发/帽子/披风允许顶部不同，但不会再因为包围盒宽度不同而缩小身体。
     */
    /** 按当前包围盒等比缩放，兼容没有“头/脚”骨骼命名的星铁 Q 版。 */
    public void fitByBounds(float centerX, float bottomY, float targetHeight) {
        skeleton.setPosition(0f, 0f);
        skeleton.setScale(1f, 1f);
        
        skeleton.updateWorldTransform();
        float bW;
        float bH;
        float offX = 0f;
        float offY = 0f;
        try {
            com.badlogic.gdx.math.Vector2 off = new com.badlogic.gdx.math.Vector2();
            com.badlogic.gdx.math.Vector2 size = new com.badlogic.gdx.math.Vector2();
            skeleton.getBounds(off, size, new com.badlogic.gdx.utils.FloatArray());
            bW = size.x;
            bH = size.y;
            offX = off.x;
            offY = off.y;
        } catch (Throwable t) {
            bW = data.getWidth();
            bH = data.getHeight();
        }
        if (bH <= 1f) return;
        float scale = targetHeight / bH;
        float x = centerX - (offX + bW / 2f) * scale;
        float y = bottomY - offY * scale;
        skeleton.setScale(scale, scale);
        skeleton.setPosition(x, y);
        skeleton.updateWorldTransform();
        Gdx.app.log("SeeleAgest", "fitBounds h=" + bH + " scale=" + scale);
    }

    public void fitToBoneAtFeet(float centerX, float bottomY, float targetBodyHeight) {
        skeleton.setPosition(0f, 0f);
        skeleton.setScale(1f, 1f);
        skeleton.setToSetupPose();
        skeleton.updateWorldTransform();

        Bone head = findBone("头", "b_头", "b_head", "head");
        Bone footL = findBone("zuojiao", "b_L_FOOT", "l_foot", "foot_l");
        Bone footR = findBone("youjiao", "b_R_FOOT", "r_foot", "foot_r");
        if (head == null || footL == null || footR == null) {
            fitTo(centerX, bottomY, targetBodyHeight, 0f);
            return;
        }
        float headY = head.getWorldY();
        float footY = Math.min(footL.getWorldY(), footR.getWorldY());
        float bodyH = headY - footY;
        if (bodyH <= 1f) {
            fitTo(centerX, bottomY, targetBodyHeight, 0f);
            return;
        }
        float scale = targetBodyHeight / bodyH;
        float x = centerX - head.getWorldX() * scale;
        float y = bottomY - footY * scale;
        skeleton.setScale(scale, scale);
        skeleton.setPosition(x, y);
        skeleton.updateWorldTransform();
        Gdx.app.log("SeeleAgest", "fitBoneFeet headY=" + headY + " footY=" + footY +
            " bodyH=" + bodyH + " scale=" + scale + " pos=" + x + "," + y);
    }

    private Bone findBone(String... names) {
        for (String n : names) {
            Bone b = skeleton.findBone(n);
            if (b != null) return b;
        }
        return null;
    }

    public void fitTo(float centerX, float bottomY, float targetHeight, float maxWidth) {
        skeleton.setPosition(0f, 0f);
        skeleton.setScale(1f, 1f);
        skeleton.updateWorldTransform();

        Vector2 offset = new Vector2();
        Vector2 size = new Vector2();
        skeleton.getBounds(offset, size, new FloatArray());
        if (size.y <= 0f) return;

        float scale = targetHeight / size.y;
        if (maxWidth > 0f && size.x * scale > maxWidth) {
            scale = maxWidth / size.x;
        }
        float x = centerX - (offset.x + size.x / 2f) * scale;
        float y = bottomY - offset.y * scale;
        skeleton.setScale(scale, scale);
        skeleton.setPosition(x, y);
        skeleton.updateWorldTransform();
        Gdx.app.log(
            "SeeleAgest",
            "fit offset=" + offset + " size=" + size + " targetH=" + targetHeight +
                " scale=" + scale + " pos=" + x + "," + y
        );
    }

    public void wave() {
        playOnce(hasAnimation("3_WaveHands") ? "3_WaveHands"
            : hasAnimation("4_wavehands") ? "4_wavehands" : "1_idle");
    }

    public void cheer() {
        playOnce(hasAnimation("4_Cheer") ? "4_Cheer"
            : hasAnimation("4_wavehands") ? "4_wavehands" : "1_idle");
    }

    public void clap() {
        playOnce(hasAnimation("5_Clap") ? "5_Clap"
            : hasAnimation("4_wavehands") ? "4_wavehands" : "1_idle");
    }

    public void think() {
        playOnce(hasAnimation("6_Thinking") ? "6_Thinking"
            : hasAnimation("1_idle_hunmi") ? "1_idle_hunmi" : "1_idle");
    }

    public void crossArms() {
        playOnce(hasAnimation("8_CrossArms") ? "8_CrossArms"
            : hasAnimation("1_idle_cry") ? "1_idle_cry" : "1_idle");
    }

    public void walking() {
        if (hasAnimation("2_walking_default")) {
            state.clearTracks();
            state.setAnimation(0, "2_walking_default", true);
        }
    }

    /** 爱莉希雅：左右走 + 挥手 + 思考，作为点按互动动作轮换。 */
    public void dance() {
        if (!hasAnimation("2_walking_left") || !hasAnimation("2_walking_right")) {
            wave();
            return;
        }
        listeningMode = false;
        state.clearTracks();
        state.setAnimation(0, "2_walking_left", false);
        state.addAnimation(0, "2_walking_right", false, 0f);
        if (hasAnimation("4_wavehands")) state.addAnimation(0, "4_wavehands", false, 0f);
        String idle = idleName();
        if (idle != null) state.addAnimation(0, idle, true, 0f);
    }

    /** 待机动作：随机挑一个当前皮肤存在的动作播一次，再回到 idle。 */
    public void playStandbyAction() {
        boolean elysia = hasAnimation("1_idle_hunmi") || hasAnimation("1_idle_cry");
        String[] candidates = elysia
            ? new String[]{
                "1_idle_hunmi", "1_idle_cry",
                "2_walking_default", "2_walking_left", "2_walking_right",
                "4_wavehands"
            }
            : new String[]{
                "7_Aerobics", "7_Transporting", "8_Meditation",
                "3_WaveHands", "4_wavehands", "4_Cheer", "5_Clap",
                "6_Thinking", "8_CrossArms", "3_applaud", "5_special_ani"
            };
        java.util.ArrayList<String> available = new java.util.ArrayList<String>();
        for (String name : candidates) {
            if (hasAnimation(name)) available.add(name);
        }
        if (available.isEmpty()) {
            playIdle();
            return;
        }
        playOnce(available.get((int) (Math.random() * available.size())));
    }

    /** 点按桌宠时轮换动作；没有对应动作的皮肤自动退回挥手/待机。 */
    public void playInteraction(int index) {
        boolean elysia = hasAnimation("1_idle_hunmi") || hasAnimation("1_idle_cry");
        if (elysia) {
            switch (Math.floorMod(index, 6)) {
                case 0: wave(); break;
                case 1: elysiaHum(); break;
                case 2: dance(); break;
                case 3: elysiaCry(); break;
                case 4: elysiaWalk(); break;
                default: elysiaGiggle(); break;
            }
            return;
        }
        switch (Math.floorMod(index, 4)) {
            case 0: wave(); break;
            case 1: cheer(); break;
            case 2: dance(); break;
            default: think(); break;
        }
    }

    /** 爱莉希雅：轻哼/开心小动作。 */
    public void elysiaHum() {
        playOnce("1_idle_hunmi");
    }

    /** 爱莉希雅：委屈/撒娇小动作。 */
    public void elysiaCry() {
        playOnce("1_idle_cry");
    }

    /** 爱莉希雅：走两步。 */
    public void elysiaWalk() {
        playOnce(hasAnimation("2_walking_default") ? "2_walking_default" : "2_walking_left");
    }

    /** 爱莉希雅：哼歌 + 挥手组合。 */
    public void elysiaGiggle() {
        if (!hasAnimation("1_idle_hunmi")) {
            wave();
            return;
        }
        listeningMode = false;
        state.clearTracks();
        state.setAnimation(0, "1_idle_hunmi", false);
        if (hasAnimation("4_wavehands")) state.addAnimation(0, "4_wavehands", false, 0f);
        String idle = idleName();
        if (idle != null) state.addAnimation(0, idle, true, 0f);
    }

    private boolean hasAnimation(String name) {
        return data.findAnimation(name) != null;
    }

    private void playOnce(String name) {
        listeningMode = false;
        if (!hasAnimation(name)) {
            playIdle();
            return;
        }
        // 新动作直接清空旧动作和排队中的 idle，避免上一个事件的动作拖尾。
        state.clearTracks();
        state.setAnimation(0, name, false);
        String idle = idleName();
        if (idle != null) state.addAnimation(0, idle, true, 0f);
    }

    public void advance(float delta) {
        state.update(delta);
        state.apply(skeleton);
        hideHiddenSlots();
        if (listeningMode) hideListeningMarks();
        if (speaking) {
            mouthTimer += delta;
            if (mouthTimer >= 0.12f) {
                mouthTimer = 0f;
                mouthOpen = !mouthOpen;
                setMouth(mouthOpen);
            }
        }
        skeleton.updateWorldTransform();
    }

    public void setSpeaking(boolean value) {
        speaking = value;
        if (!value) {
            mouthOpen = false;
            setMouth(false);
        }
    }

    private void setMouth(boolean open) {
        Slot slot = skeleton.findSlot("认真-嘴巴");
        if (slot == null) return;
        Attachment attachment = skeleton.getAttachment(
            "认真-嘴巴",
            open ? "开心-嘴" : "微笑-嘴巴"
        );
        if (attachment != null) slot.setAttachment(attachment);
    }

    public void dispose() {
        atlas.dispose();
    }
}
