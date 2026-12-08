package com.ailearningos.app.ui.components

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import com.ailearningos.app.ui.theme.AiosColors
import com.ailearningos.app.ui.theme.AiosMotion

/**
 * 二级菜单（分段切换）：同一个标签页下并列的几个视图，一眼看得到、一下点得着。
 * 选中项是墨绿底——它始终显示全部选项，不像折叠区那样把入口藏起来。
 */
@Composable
fun <T> SegmentedMenu(
    options: List<T>,
    selected: T,
    onSelect: (T) -> Unit,
    label: (T) -> String,
    modifier: Modifier = Modifier,
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(50))
            .background(AiosColors.surface2)
            .padding(4.dp)
            .selectableGroup(),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        options.forEach { option ->
            val active = option == selected
            val container by animateColorAsState(
                targetValue = if (active) AiosColors.accent else Color.Transparent,
                animationSpec = AiosMotion.smooth(),
                label = "menuPill",
            )
            Box(
                modifier = Modifier
                    .weight(1f)
                    .clip(RoundedCornerShape(50))
                    .background(container)
                    .selectable(selected = active, role = Role.Tab, onClick = { onSelect(option) })
                    .padding(vertical = 9.dp, horizontal = 6.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    label(option),
                    style = MaterialTheme.typography.titleSmall,
                    color = if (active) AiosColors.accentFg else AiosColors.inkSoft,
                    maxLines = 1,
                )
            }
        }
    }
}
