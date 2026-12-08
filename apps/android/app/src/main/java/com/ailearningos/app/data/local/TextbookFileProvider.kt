package com.ailearningos.app.data.local

import androidx.core.content.FileProvider

/**
 * 教材缓存的只读共享入口（files/textbooks/），交给系统 PDF 阅读器打开。
 *
 * 必须是独立的子类，不能直接登记 androidx 的原类：应用里已经有一个
 * FileProvider（应用内自更新）。同一个类名在清单里登记两次，系统按类名
 * 找提供方会找错——对方应用拿到的 authority 对不上，报
 * 「authority does not match the one of the contentProvider」，
 * 阅读器打开一片空白（模拟器实测）。
 */
class TextbookFileProvider : FileProvider()
