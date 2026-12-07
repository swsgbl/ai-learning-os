package com.ailearningos.app.ui.narration

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.FilledIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.IconButtonDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.narration.NarratorState
import com.ailearningos.app.narration.NarratorStatus
import com.ailearningos.app.ui.components.AiosTopBar
import com.ailearningos.app.ui.components.LocalNarrator
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.theme.AiosColors
import com.ailearningos.app.ui.theme.AiosMotion

/**
 * 开始朗读前申请通知权限（Android 13+）：通知栏里的播放控制是后台朗读的控制面。
 * 拒绝也照常朗读——只是没有通知栏控制，不因此拦住用户。
 */
@Composable
fun rememberNarrationStart(): (() -> Unit) -> Unit {
    val context = LocalContext.current
    var pending by remember { mutableStateOf<(() -> Unit)?>(null) }
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { pending?.invoke() }
    return { start ->
        val needsPermission = Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        if (needsPermission) {
            pending = start
            launcher.launch(Manifest.permission.POST_NOTIFICATIONS)
        } else {
            start()
        }
    }
}

/** 讲师图标：正在讲时有一圈呼吸的光晕 */
@Composable
fun LecturerGlyph(playing: Boolean, modifier: Modifier = Modifier) {
    val transition = rememberInfiniteTransition(label = "lecturerPulse")
    val pulse by transition.animateFloat(
        initialValue = 0.78f,
        targetValue = 1.18f,
        animationSpec = infiniteRepeatable(tween(1100, easing = AiosMotion.Emphasized), RepeatMode.Reverse),
        label = "lecturerPulseRadius",
    )
    Box(modifier.size(40.dp), contentAlignment = Alignment.Center) {
        if (playing) {
            Box(
                Modifier
                    .size(36.dp)
                    .graphicsLayer {
                        scaleX = pulse
                        scaleY = pulse
                        alpha = 0.45f
                    }
                    .clip(CircleShape)
                    .background(AiosColors.accent),
            )
        }
        Icon(
            AiosIcons.Headphones,
            contentDescription = null,
            tint = if (playing) AiosColors.accentFg else AiosColors.accentStrong,
            modifier = Modifier.size(22.dp),
        )
    }
}

/**
 * 迷你播放条：只要朗读器里有内容就显示，挂在每个页面底部。
 * 点条身进播放器页；右侧是 播放/暂停、下一段、关闭。
 */
@Composable
fun NarratorDock(onOpen: () -> Unit, modifier: Modifier = Modifier) {
    val narrator = LocalNarrator.current
    val state by narrator.state.collectAsStateWithLifecycle()
    AnimatedVisibility(
        visible = state.hasContent,
        modifier = modifier,
        enter = slideInVertically(tween(260, easing = AiosMotion.Emphasized)) { it } + fadeIn(tween(200)),
        exit = slideOutVertically(tween(200, easing = AiosMotion.EmphasizedAccelerate)) { it } + fadeOut(tween(140)),
    ) {
        val playing = state.status == NarratorStatus.Playing
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 8.dp)
                .clip(MaterialTheme.shapes.large)
                .background(AiosColors.accent)
                .clickable(onClick = onOpen)
                .padding(start = 12.dp, end = 6.dp, top = 6.dp, bottom = 6.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            LecturerGlyph(playing = playing)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(1.dp)) {
                Text(
                    state.currentItem?.heading ?: state.title,
                    style = MaterialTheme.typography.titleSmall,
                    color = AiosColors.accentFg,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    "${state.title} · ${state.itemIndex + 1} / ${state.items.size}",
                    style = MaterialTheme.typography.labelSmall,
                    color = AiosColors.accentFg.copy(alpha = 0.78f),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            IconButton(onClick = narrator::next, enabled = state.hasNext, colors = IconButtonDefaults.iconButtonColors(contentColor = AiosColors.accentFg)) {
                Icon(AiosIcons.ChevronRight, contentDescription = "下一段")
            }
            FilledIconButton(
                onClick = { if (playing) narrator.pause() else narrator.resume() },
                colors = IconButtonDefaults.filledIconButtonColors(
                    containerColor = AiosColors.accentFg,
                    contentColor = AiosColors.accentStrong,
                ),
                modifier = Modifier.size(44.dp),
            ) {
                Icon(
                    if (playing) AiosIcons.Pause else AiosIcons.Play,
                    contentDescription = if (playing) "暂停" else "播放",
                    modifier = Modifier.size(22.dp),
                )
            }
            IconButton(onClick = narrator::stop, colors = IconButtonDefaults.iconButtonColors(contentColor = AiosColors.accentFg.copy(alpha = 0.78f))) {
                Icon(AiosIcons.Close, contentDescription = "关闭朗读", modifier = Modifier.size(20.dp))
            }
        }
    }
}

/** 播放器页：大标题、控制、章节列表（点哪章讲哪章） */
@Composable
fun NarratorScreen(onBack: () -> Unit) {
    val narrator = LocalNarrator.current
    val state by narrator.state.collectAsStateWithLifecycle()
    Column(Modifier.fillMaxSize()) {
        AiosTopBar(
            title = "AI 讲师",
            onBack = onBack,
            trailing = {
                if (state.hasContent) {
                    TextButton(onClick = narrator::stop) { Text("清除", color = AiosColors.bad) }
                }
            },
        )
        if (!state.hasContent) {
            Column(
                Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 32.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                LecturerGlyph(playing = false, modifier = Modifier.size(64.dp))
                Text("还没有要听的内容", style = MaterialTheme.typography.titleLarge, textAlign = TextAlign.Center)
                Text(
                    "在课程页点「AI 讲师讲这门课」，或任何内容旁的「朗读」。退到后台、锁屏都会继续讲，通知栏里可以暂停和切换。",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.muted,
                    textAlign = TextAlign.Center,
                )
            }
            return
        }
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 24.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            item(key = "hero") {
                Column(Modifier.fillMaxWidth().padding(horizontal = 6.dp, vertical = 8.dp)) {
                    Text(state.title, style = MaterialTheme.typography.headlineMedium)
                    Spacer(Modifier.height(4.dp))
                    val message = state.message
                    Text(
                        when {
                            message != null -> message
                            state.status == NarratorStatus.Playing -> "正在讲 · ${state.itemIndex + 1} / ${state.items.size}"
                            state.status == NarratorStatus.Ended -> "已讲完，点播放可以再听一遍"
                            else -> "已暂停 · ${state.itemIndex + 1} / ${state.items.size}"
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = if (message != null) AiosColors.bad else AiosColors.muted,
                    )
                    state.note?.let { note ->
                        Spacer(Modifier.height(8.dp))
                        Text(note, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
                    }
                    Spacer(Modifier.height(12.dp))
                    LinearProgressIndicator(
                        progress = { (state.itemIndex + 1f) / state.items.size.coerceAtLeast(1) },
                        modifier = Modifier.fillMaxWidth(),
                        color = AiosColors.accent,
                        trackColor = AiosColors.surface3,
                    )
                }
            }
            item(key = "controls") {
                Row(
                    Modifier.fillMaxWidth().padding(vertical = 10.dp),
                    horizontalArrangement = Arrangement.spacedBy(20.dp, Alignment.CenterHorizontally),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    IconButton(onClick = narrator::previous, enabled = state.hasPrevious, modifier = Modifier.size(52.dp)) {
                        Icon(
                            AiosIcons.ChevronRight,
                            contentDescription = "上一段",
                            modifier = Modifier.size(30.dp).graphicsLayer { scaleX = -1f },
                        )
                    }
                    FilledIconButton(
                        onClick = { if (state.status == NarratorStatus.Playing) narrator.pause() else narrator.resume() },
                        colors = IconButtonDefaults.filledIconButtonColors(
                            containerColor = AiosColors.accent,
                            contentColor = AiosColors.accentFg,
                        ),
                        modifier = Modifier.size(76.dp),
                    ) {
                        Icon(
                            if (state.status == NarratorStatus.Playing) AiosIcons.Pause else AiosIcons.Play,
                            contentDescription = if (state.status == NarratorStatus.Playing) "暂停" else "播放",
                            modifier = Modifier.size(36.dp),
                        )
                    }
                    IconButton(onClick = narrator::next, enabled = state.hasNext, modifier = Modifier.size(52.dp)) {
                        Icon(AiosIcons.ChevronRight, contentDescription = "下一段", modifier = Modifier.size(30.dp))
                    }
                }
            }
            item(key = "list-title") {
                Text("内容", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(start = 6.dp, top = 8.dp))
            }
            itemsIndexed(state.items, key = { _, item -> item.id }) { index, item ->
                val current = index == state.itemIndex
                PaperCard(
                    onClick = {
                        // 点列表里的某一项就是要听它：暂停状态下点另一章也直接开讲
                        narrator.playFrom(index)
                        narrator.resume()
                    },
                    shape = MaterialTheme.shapes.medium,
                    contentPadding = PaddingValues(horizontal = 16.dp, vertical = 12.dp),
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        Box(
                            Modifier.size(26.dp).clip(CircleShape)
                                .background(if (current) AiosColors.accent else AiosColors.surface2),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text(
                                "${index + 1}",
                                style = MaterialTheme.typography.labelMedium,
                                color = if (current) AiosColors.accentFg else AiosColors.muted,
                            )
                        }
                        Text(
                            item.heading,
                            style = if (current) MaterialTheme.typography.titleSmall else MaterialTheme.typography.bodyLarge,
                            color = if (current) AiosColors.accentStrong else AiosColors.ink,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        }
    }
}
