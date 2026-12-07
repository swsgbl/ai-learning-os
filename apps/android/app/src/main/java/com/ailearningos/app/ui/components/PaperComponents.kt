package com.ailearningos.app.ui.components

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.ailearningos.app.narration.Narration
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.narration.rememberNarrationStart
import com.ailearningos.app.ui.theme.AiosColors
import com.ailearningos.app.ui.theme.AiosMotion

/** 全局朗读器：在应用根部提供，任何页面都能取到它来朗读 */
val LocalNarrator = staticCompositionLocalOf<Narrator> { error("Narrator 未提供") }

/**
 * 纸页卡片：压在宣纸底上的一张浅色纸——大圆角、发丝边、很淡的暖色投影。
 * 可点击时按下轻微缩小、松手弹回，并给一下轻触感反馈。
 */
@Composable
fun PaperCard(
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
    shape: Shape = MaterialTheme.shapes.large,
    contentPadding: PaddingValues = PaddingValues(18.dp),
    content: @Composable ColumnScope.() -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed) 0.98f else 1f,
        animationSpec = AiosMotion.smooth(),
        label = "cardPress",
    )
    val haptics = LocalHapticFeedback.current
    val shadowColor = AiosColors.ink.copy(alpha = 0.12f)
    Column(
        modifier = modifier
            .fillMaxWidth()
            .graphicsLayer {
                scaleX = scale
                scaleY = scale
            }
            .shadow(
                elevation = if (onClick != null) 3.dp else 0.dp,
                shape = shape,
                ambientColor = shadowColor,
                spotColor = shadowColor,
            )
            .clip(shape)
            .background(AiosColors.paper)
            .border(1.dp, AiosColors.border, shape)
            .then(
                if (onClick != null) {
                    Modifier.clickable(
                        interactionSource = interaction,
                        indication = ripple(),
                        onClick = {
                            haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                            onClick()
                        },
                    )
                } else {
                    Modifier
                },
            )
            .padding(contentPadding),
        content = content,
    )
}

/** 分区标题：衬线标题 + 可选说明 + 右侧动作（如「新建」） */
@Composable
fun SectionHeader(
    title: String,
    modifier: Modifier = Modifier,
    caption: String? = null,
    action: (@Composable RowScope.() -> Unit)? = null,
) {
    Row(
        modifier = modifier.fillMaxWidth().padding(top = 10.dp, bottom = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            if (caption != null) {
                Text(caption, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
            }
        }
        if (action != null) {
            Spacer(Modifier.width(12.dp))
            action()
        }
    }
}

/** 搜索框：首页与搜索页共用。点整条进入搜索；右侧麦克风是语音输入 */
@Composable
fun SearchBarField(
    placeholder: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    query: String? = null,
    listening: Boolean = false,
    onMic: (() -> Unit)? = null,
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .height(54.dp)
            .clip(CircleShape)
            .background(AiosColors.surface2)
            .border(1.dp, AiosColors.border, CircleShape)
            .clickable(onClick = onClick)
            .padding(start = 18.dp, end = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(
            Icons.Filled.Search,
            contentDescription = null,
            tint = AiosColors.muted,
            modifier = Modifier.size(22.dp),
        )
        Spacer(Modifier.width(10.dp))
        Text(
            query ?: placeholder,
            style = MaterialTheme.typography.bodyLarge,
            color = if (query != null) AiosColors.ink else AiosColors.muted,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.weight(1f),
        )
        if (onMic != null) {
            IconButton(onClick = onMic, modifier = Modifier.size(46.dp)) {
                MicWithPulse(active = listening)
            }
        }
    }
}

/** 麦克风图标；正在听时后面有一圈呼吸的光晕 */
@Composable
fun MicWithPulse(active: Boolean, tint: Color = AiosColors.accent) {
    val transition = rememberInfiniteTransition(label = "micPulse")
    val pulse by transition.animateFloat(
        initialValue = 0.72f,
        targetValue = 1.12f,
        animationSpec = infiniteRepeatable(tween(860, easing = FastOutSlowInEasing), RepeatMode.Reverse),
        label = "micPulseRadius",
    )
    Box(Modifier.size(40.dp), contentAlignment = Alignment.Center) {
        if (active) {
            Box(
                Modifier
                    .size(34.dp)
                    .graphicsLayer {
                        scaleX = pulse
                        scaleY = pulse
                        alpha = 0.5f
                    }
                    .clip(CircleShape)
                    .background(AiosColors.seal.copy(alpha = 0.28f)),
            )
        }
        Icon(
            AiosIcons.Mic,
            contentDescription = if (active) "正在听，点一下结束" else "语音输入",
            tint = if (active) AiosColors.seal else tint,
            modifier = Modifier.size(22.dp),
        )
    }
}

/** 小标签（科目、难度这类元信息） */
@Composable
fun PillChip(
    text: String,
    modifier: Modifier = Modifier,
    color: Color = AiosColors.surface2,
    contentColor: Color = AiosColors.muted,
) {
    Text(
        text,
        style = MaterialTheme.typography.labelMedium,
        color = contentColor,
        maxLines = 1,
        modifier = modifier
            .clip(RoundedCornerShape(50))
            .background(color)
            .padding(horizontal = 10.dp, vertical = 4.dp),
    )
}

/** 页面顶栏：返回 + 标题 + 右侧动作（不画分割线，纸底直接透出来） */
@Composable
fun AiosTopBar(
    title: String,
    modifier: Modifier = Modifier,
    onBack: (() -> Unit)? = null,
    trailing: (@Composable RowScope.() -> Unit)? = null,
) {
    Row(
        modifier = modifier.fillMaxWidth().heightIn(min = 52.dp).padding(horizontal = 6.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (onBack != null) {
            IconButton(onClick = onBack, modifier = Modifier.size(44.dp)) {
                Icon(AiosIcons.ArrowBack, contentDescription = "返回")
            }
        } else {
            Spacer(Modifier.width(10.dp))
        }
        Text(
            title,
            style = MaterialTheme.typography.titleMedium,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.weight(1f),
        )
        if (trailing != null) {
            Spacer(Modifier.width(6.dp))
            trailing()
        }
    }
}

/** 圆角小方块里的图标：列表行的前导图标 */
@Composable
fun IconBadge(
    icon: ImageVector,
    tint: Color = AiosColors.accent,
    background: Color = AiosColors.accentSoft,
    size: Dp = 40.dp,
) {
    Box(
        Modifier
            .size(size)
            .clip(RoundedCornerShape(size / 3))
            .background(background),
        contentAlignment = Alignment.Center,
    ) {
        Icon(icon, contentDescription = null, tint = tint, modifier = Modifier.size(size * 0.52f))
    }
}

/** 列表行：图标 + 标题/副标题 + 右侧「›」 */
@Composable
fun ListRow(
    icon: ImageVector,
    title: String,
    subtitle: String?,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    tint: Color = AiosColors.accent,
    tintBackground: Color = AiosColors.accentSoft,
    trailing: (@Composable () -> Unit)? = null,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed) 0.985f else 1f,
        animationSpec = AiosMotion.smooth(),
        label = "rowPress",
    )
    Row(
        modifier = modifier
            .fillMaxWidth()
            .graphicsLayer {
                scaleX = scale
                scaleY = scale
            }
            .clip(MaterialTheme.shapes.medium)
            .clickable(interactionSource = interaction, indication = ripple(), onClick = onClick)
            .padding(horizontal = 10.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        IconBadge(icon, tint = tint, background = tintBackground)
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            if (!subtitle.isNullOrBlank()) {
                Text(
                    subtitle,
                    style = MaterialTheme.typography.bodySmall,
                    color = AiosColors.muted,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
        if (trailing != null) trailing() else Icon(AiosIcons.ChevronRight, contentDescription = null, tint = AiosColors.subtle)
    }
}

/** 居中的状态说明（空态、出错、提示） */
@Composable
fun NoteCard(text: String, modifier: Modifier = Modifier, actionLabel: String? = null, onAction: (() -> Unit)? = null) {
    PaperCard(modifier = modifier) {
        Text(
            text,
            style = MaterialTheme.typography.bodyMedium,
            color = AiosColors.muted,
            textAlign = TextAlign.Start,
        )
        if (actionLabel != null && onAction != null) {
            Spacer(Modifier.height(10.dp))
            FilledTonalButton(onClick = onAction, colors = ButtonDefaults.filledTonalButtonColors(containerColor = AiosColors.accentSoft)) {
                Text(actionLabel, color = AiosColors.accentStrong)
            }
        }
    }
}

/** 「朗读」：把一段文字交给全局朗读器（后台也能继续听） */
@Composable
fun ReadAloudButton(
    text: String,
    title: String,
    modifier: Modifier = Modifier,
    label: String = "朗读",
    heading: String = title,
) {
    val narrator = LocalNarrator.current
    // 与其它朗读入口一致：先申请通知权限（通知栏里的控制是后台收听的控制面），拒绝也照常朗读
    val start = rememberNarrationStart()
    FilledTonalButton(
        onClick = { start { narrator.play(title, Narration.fromText(title, heading, text)) } },
        modifier = modifier,
        colors = ButtonDefaults.filledTonalButtonColors(
            containerColor = AiosColors.accentSoft,
            contentColor = AiosColors.accentStrong,
        ),
    ) {
        Icon(AiosIcons.Headphones, contentDescription = null, modifier = Modifier.size(18.dp))
        Spacer(Modifier.width(6.dp))
        Text(label)
    }
}
