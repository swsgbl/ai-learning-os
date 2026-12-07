package com.ailearningos.app.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

/**
 * 标题走衬线（对应 Web 的 Newsreader / 宋体显示字体），正文用系统无衬线。
 * 设备没有内置衬线中文字体时由系统回退，不额外打包字体。
 * 正文行距比默认略松：这是读书的界面，不是仪表盘。
 */
val AiosTypography = Typography().let { base ->
    val serif = FontFamily.Serif
    base.copy(
        displaySmall = base.displaySmall.copy(fontFamily = serif, fontWeight = FontWeight.Medium),
        headlineLarge = base.headlineLarge.copy(fontFamily = serif, fontWeight = FontWeight.Medium),
        headlineMedium = base.headlineMedium.copy(
            fontFamily = serif,
            fontWeight = FontWeight.Medium,
            lineHeight = 40.sp,
        ),
        headlineSmall = base.headlineSmall.copy(fontFamily = serif, fontWeight = FontWeight.Medium),
        titleLarge = base.titleLarge.copy(fontFamily = serif, fontWeight = FontWeight.Medium),
        titleMedium = base.titleMedium.copy(fontFamily = serif, fontWeight = FontWeight.Medium),
        bodyLarge = base.bodyLarge.copy(lineHeight = 28.sp),
        bodyMedium = base.bodyMedium.copy(lineHeight = 24.sp),
    )
}

/** 品牌字（“砚席”）：大号衬线 */
val BrandStyle = TextStyle(
    fontFamily = FontFamily.Serif,
    fontWeight = FontWeight.Medium,
    fontSize = 32.sp,
    lineHeight = 40.sp,
    letterSpacing = 1.sp,
)
