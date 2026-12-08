package com.ailearningos.app.data.local

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

/**
 * 清单里 FileProvider 的登记形态（源码契约——这个坑在单测里跑不出来，
 * 只在「别的应用来读文件」时暴露，所以钉在这里）。
 */
class TextbookFileProviderManifestTest {

    private fun manifest() = DocumentBuilderFactory.newInstance().newDocumentBuilder()
        .parse(File("src/main/AndroidManifest.xml"))

    private fun providers() = manifest().getElementsByTagName("provider").let { nodes ->
        (0 until nodes.length).map { index -> nodes.item(index) as org.w3c.dom.Element }
    }

    @Test
    fun `each file provider is registered under its own class`() {
        val classes = providers().map { it.getAttribute("android:name") }

        // androidx 的原类最多出现一次：同类名登记两次，系统按类名找提供方会找错
        val rawFileProvider = classes.count { it == "androidx.core.content.FileProvider" }
        assertTrue("androidx.core.content.FileProvider 只能登记一次，实际 $rawFileProvider 次", rawFileProvider <= 1)
        assertEquals("provider 类名不能重复", classes.size, classes.toSet().size)
    }

    @Test
    fun `the textbook provider shares only the textbooks folder read-only`() {
        val textbook = providers().single { it.getAttribute("android:authorities").endsWith(".textbookfileprovider") }

        assertEquals(".data.local.TextbookFileProvider", textbook.getAttribute("android:name"))
        assertEquals("false", textbook.getAttribute("android:exported")) // 不对外公开：靠逐次授权
        assertEquals("true", textbook.getAttribute("android:grantUriPermissions"))
        val paths = textbook.getElementsByTagName("meta-data").let { nodes ->
            (0 until nodes.length).map { (nodes.item(it) as org.w3c.dom.Element).getAttribute("android:resource") }
        }
        assertEquals(listOf("@xml/textbook_file_paths"), paths)
    }
}
