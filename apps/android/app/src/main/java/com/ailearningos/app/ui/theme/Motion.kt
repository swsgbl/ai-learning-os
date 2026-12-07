package com.ailearningos.app.ui.theme

import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.graphics.graphicsLayer

/**
 * 动效约定（「苹果味」的那部分）：
 * - 位移用强调缓动：起步快、收尾慢，不拖泥带水；
 * - 缩放、选中这类状态变化用弹簧，带一点点回弹但不夸张；
 * - 退场永远比进场短；
 * - 跟随系统的「移除动画」设置（Compose 动画按系统动画时长缩放，关掉就是瞬变）。
 */
object AiosMotion {
    /** 强调缓动：进场、页面切换 */
    val Emphasized = CubicBezierEasing(0.2f, 0f, 0f, 1f)

    /** 强调减速：从屏幕外进入 */
    val EmphasizedDecelerate = CubicBezierEasing(0.05f, 0.7f, 0.1f, 1f)

    /** 强调加速：退到屏幕外 */
    val EmphasizedAccelerate = CubicBezierEasing(0.3f, 0f, 0.8f, 0.15f)

    /** 列表条目进场 */
    fun enter(delayMillis: Int = 0) = tween<Float>(durationMillis = 360, delayMillis = delayMillis, easing = EmphasizedDecelerate)

    /** 列表条目退场 */
    fun exit() = tween<Float>(durationMillis = 120, easing = EmphasizedAccelerate)

    /** 页面切换 */
    fun page() = tween<Float>(durationMillis = 320, easing = Emphasized)

    /** 平滑弹簧：按压回弹、缩放 */
    fun <T> smooth() = spring<T>(dampingRatio = 0.86f, stiffness = Spring.StiffnessMediumLow)

    /** 带一点回弹：选中、切换 */
    fun <T> bouncy() = spring<T>(dampingRatio = 0.62f, stiffness = Spring.StiffnessMedium)

    /** 列表逐条进场的时间差（毫秒） */
    const val STAGGER = 36

    const val MAX_STAGGER_INDEX = 8
}

/** 按下时轻微缩小、松手弹回：卡片、图标的触感反馈 */
fun Modifier.pressScale(
    interactionSource: MutableInteractionSource,
    pressedScale: Float = 0.97f,
): Modifier = composed {
    val pressed by interactionSource.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed) pressedScale else 1f,
        animationSpec = AiosMotion.smooth(),
        label = "pressScale",
    )
    graphicsLayer {
        scaleX = scale
        scaleY = scale
    }
}
