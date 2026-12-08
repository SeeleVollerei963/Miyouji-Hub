package com.seele.agest

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class GenshinKnowledgeTest {

    @Test
    fun coversAtLeast217UniqueEntries() {
        assertTrue("KB should have at least 217 entries", GenshinKnowledge.count() >= 217)
    }

    @Test
    fun findsDilucByMisspelling() {
        val hits = GenshinKnowledge.search("狄罗克圣遗物", 4)
        assertTrue(hits.any { it.title == "迪卢克" })
    }

    @Test
    fun findsFurinaTeam() {
        val hits = GenshinKnowledge.search("芙宁娜配队", 4)
        assertTrue(hits.any { it.title == "芙宁娜" || it.category == "配队" })
    }

    @Test
    fun findsNewWeapon() {
        val hits = GenshinKnowledge.search("和璞鸢", 4)
        assertTrue(hits.any { it.title == "和璞鸢" })
    }

    @Test
    fun findsNewCharacter() {
        val hits = GenshinKnowledge.search("卡维", 4)
        assertTrue(hits.any { it.title == "卡维" })
    }

    @Test
    fun unknownQueryReturnsEmpty() {
        assertTrue(GenshinKnowledge.search("完全不存在的角色xyz", 4).isEmpty())
    }

    @Test
    fun promptHasKnowledgeBanner() {
        val prompt = GenshinKnowledge.prompt("迪卢克配队", 4)
        assertTrue(prompt.contains("原神资料库"))
        assertTrue(prompt.contains("迪卢克"))
    }
}
