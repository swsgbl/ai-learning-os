package com.ailearningos.app.ui.learning

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import androidx.core.content.FileProvider
import java.io.File

/**
 * 打开本机缓存的教材（系统 PDF 阅读器）。
 *
 * 文件经 FileProvider 只读共享（范围仅 files/textbooks/）；手机上没有能打开
 * PDF 的应用时如实返回 false——由页面提示，不假装打开了。
 */
internal object TextbookPdfOpener {

    private const val AUTHORITY_SUFFIX = ".textbookfileprovider"

    fun canOpen(context: Context): Boolean =
        Intent(Intent.ACTION_VIEW).setType("application/pdf").resolveActivity(context.packageManager) != null

    fun open(context: Context, file: File): Boolean {
        // 先问系统有没有人能接（Android 11+ 需清单里的 <queries> 声明，否则恒为 null）
        if (!canOpen(context)) return false
        val uri = FileProvider.getUriForFile(context, context.packageName + AUTHORITY_SUFFIX, file)
        // 不套 Intent.createChooser：经系统选择器转发时读授权到不了对方应用
        // （模拟器实测：阅读器起来了，日志里却是 SecurityException: Permission Denial，
        // 页面一片空白）。直接启动——有多个阅读器时系统自己会弹选择，授权随意图送达。
        val view = Intent(Intent.ACTION_VIEW)
            .setDataAndType(uri, "application/pdf")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        return try {
            context.startActivity(view)
            true
        } catch (_: ActivityNotFoundException) {
            false
        }
    }
}
