package com.ailearningos.app.ui.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Shapes
import androidx.compose.ui.unit.dp

/**
 * 纸页的圆角：卡片是大圆角的「一张纸」，按钮和标签跟着走同一族弧度。
 * 不用 Material 默认的一组小圆角——那偏工具感，纸页应该更柔和、更整体。
 */
val AiosShapes = Shapes(
    extraSmall = RoundedCornerShape(8.dp),
    small = RoundedCornerShape(12.dp),
    medium = RoundedCornerShape(18.dp),
    large = RoundedCornerShape(24.dp),
    extraLarge = RoundedCornerShape(32.dp),
)
