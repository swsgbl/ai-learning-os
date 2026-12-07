package com.ailearningos.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color

private fun scheme(p: AiosPalette, dark: Boolean): ColorScheme {
    val base = if (dark) darkColorScheme() else lightColorScheme()
    return base.copy(
        primary = p.accent,
        onPrimary = p.accentFg,
        primaryContainer = p.accentSoft,
        onPrimaryContainer = if (dark) p.accentFg else p.accentStrong,
        inversePrimary = p.accent,
        secondary = p.inkSoft,
        onSecondary = p.accentFg,
        secondaryContainer = p.surface2,
        onSecondaryContainer = p.ink,
        tertiary = p.warn,
        onTertiary = if (dark) p.bg else p.paper,
        tertiaryContainer = p.warnSoft,
        onTertiaryContainer = p.warn,
        error = p.bad,
        onError = if (dark) p.bg else p.paper,
        errorContainer = p.badSoft,
        onErrorContainer = p.bad,
        background = p.bg,
        onBackground = p.ink,
        surface = p.bg,
        onSurface = p.ink,
        surfaceVariant = p.surface2,
        onSurfaceVariant = p.muted,
        outline = p.borderStrong,
        outlineVariant = p.border,
        // 卡片不做主色染色（默认的 surfaceTint 会让高一层容器泛绿）
        surfaceTint = Color.Transparent,
        inverseSurface = p.ink,
        inverseOnSurface = p.bg,
        surfaceDim = if (dark) p.bg else p.surface3,
        surfaceBright = if (dark) p.surface3 else p.paper,
        surfaceContainerLowest = if (dark) p.bg else p.paper,
        surfaceContainerLow = if (dark) p.bg else p.paper,
        surfaceContainer = p.paper,
        surfaceContainerHigh = p.paper,
        surfaceContainerHighest = p.surface3,
    )
}

/**
 * 纸墨主题。`darkTheme` 默认跟随系统；深色是「墨夜」。
 * `surface` 就是纸底色（页面与卡片同族），卡片另用 `AiosColors.paper` 当容器色压出层次。
 */
@Composable
fun AiosTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    val palette = if (darkTheme) NightPalette else PaperPalette
    CompositionLocalProvider(LocalAiosPalette provides palette) {
        MaterialTheme(
            colorScheme = scheme(palette, darkTheme),
            typography = AiosTypography,
            shapes = AiosShapes,
            content = content,
        )
    }
}
