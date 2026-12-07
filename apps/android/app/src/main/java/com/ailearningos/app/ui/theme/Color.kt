package com.ailearningos.app.ui.theme

import androidx.compose.runtime.Composable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

/**
 * 「砚席」纸墨色板。
 *
 * ADR-001 的原始约定是「米色纸质背景、深绿 accent、衬线标题、低阴影卡片」。
 * 中途 Web 改版换成了瓷白，Android 壳又照搬了 Web，成品成了白底——这次按原始约定
 * 回到纸：页面是偏黄的宣纸底，卡片是压在上面的浅色纸页，文字用暖墨色。
 * 夜间（深色）是「墨夜」：墨色底、暖白字，同一套语义角色。
 */
data class AiosPalette(
    /** 页面底色（宣纸） */
    val bg: Color,
    /** 卡片纸页 */
    val paper: Color,
    /** 次级容器：输入框底、提示条 */
    val surface2: Color,
    /** 更深一层的纸：按压态、分隔块 */
    val surface3: Color,
    /** 正文墨色 */
    val ink: Color,
    /** 次级墨色 */
    val inkSoft: Color,
    /** 说明文字 */
    val muted: Color,
    /** 最弱一档文字：占位、注脚（对比度只够辅助信息，不用于正文） */
    val subtle: Color,
    /** 墨绿：主操作、选中态 */
    val accent: Color,
    val accentStrong: Color,
    /** 墨绿上的文字 */
    val accentFg: Color,
    /** 墨绿的浅底：选中项背景、标签 */
    val accentSoft: Color,
    val good: Color,
    val goodSoft: Color,
    /** 朱砂：错误、删除 */
    val bad: Color,
    val badSoft: Color,
    /** 琥珀：提醒 */
    val warn: Color,
    val warnSoft: Color,
    /** 发丝线 */
    val border: Color,
    val borderStrong: Color,
    /** 印章红：品牌印记、未读标记（比 bad 更暖，只做点缀） */
    val seal: Color,
    /** 纸纹颗粒：浅色纸用深颗粒，墨夜用浅颗粒 */
    val grain: Color,
)

val PaperPalette = AiosPalette(
    bg = Color(0xFFF3E9D2),
    paper = Color(0xFFFBF5E6),
    surface2 = Color(0xFFEBDFC2),
    surface3 = Color(0xFFE0D2AE),
    ink = Color(0xFF2B2622),
    inkSoft = Color(0xFF4A423A),
    muted = Color(0xFF6E6456),
    subtle = Color(0xFF8A7E6C),
    accent = Color(0xFF0D5B55),
    accentStrong = Color(0xFF094742),
    accentFg = Color(0xFFF4F1E6),
    accentSoft = Color(0xFFD9E6D5),
    good = Color(0xFF2A6B45),
    goodSoft = Color(0xFFDDEBDA),
    bad = Color(0xFFA63A2B),
    badSoft = Color(0xFFF5DDD1),
    warn = Color(0xFF8A5A10),
    warnSoft = Color(0xFFF3E3BE),
    border = Color(0xFFE0D2B0),
    borderStrong = Color(0xFFC9B98F),
    seal = Color(0xFFB23B2A),
    grain = Color(0xFF4A3A1E),
)

val NightPalette = AiosPalette(
    bg = Color(0xFF1A1713),
    paper = Color(0xFF252019),
    surface2 = Color(0xFF302A21),
    surface3 = Color(0xFF3B342A),
    ink = Color(0xFFEFE7D4),
    inkSoft = Color(0xFFD6CCB8),
    muted = Color(0xFFB5AA94),
    subtle = Color(0xFF8D8471),
    accent = Color(0xFF8CC8B8),
    accentStrong = Color(0xFFA6D8CA),
    accentFg = Color(0xFF10241F),
    accentSoft = Color(0xFF22413A),
    good = Color(0xFF93CFA6),
    goodSoft = Color(0xFF24392B),
    bad = Color(0xFFE89A88),
    badSoft = Color(0xFF46271F),
    warn = Color(0xFFDDB463),
    warnSoft = Color(0xFF42361C),
    border = Color(0xFF3E372C),
    borderStrong = Color(0xFF5A5243),
    seal = Color(0xFFD9715C),
    grain = Color(0xFFF2E6C8),
)

val LocalAiosPalette = staticCompositionLocalOf { PaperPalette }

/**
 * 语义色令牌：在可组合函数里直接取（`AiosColors.subtle`），随浅色/深色主题切换。
 * 取代以前散落在各页面的顶层常量——那些常量只有浅色一档。
 */
object AiosColors {
    val bg: Color @Composable get() = LocalAiosPalette.current.bg
    val paper: Color @Composable get() = LocalAiosPalette.current.paper
    val surface2: Color @Composable get() = LocalAiosPalette.current.surface2
    val surface3: Color @Composable get() = LocalAiosPalette.current.surface3
    val ink: Color @Composable get() = LocalAiosPalette.current.ink
    val inkSoft: Color @Composable get() = LocalAiosPalette.current.inkSoft
    val muted: Color @Composable get() = LocalAiosPalette.current.muted
    val subtle: Color @Composable get() = LocalAiosPalette.current.subtle
    val accent: Color @Composable get() = LocalAiosPalette.current.accent
    val accentStrong: Color @Composable get() = LocalAiosPalette.current.accentStrong
    val accentFg: Color @Composable get() = LocalAiosPalette.current.accentFg
    val accentSoft: Color @Composable get() = LocalAiosPalette.current.accentSoft
    val good: Color @Composable get() = LocalAiosPalette.current.good
    val goodSoft: Color @Composable get() = LocalAiosPalette.current.goodSoft
    val bad: Color @Composable get() = LocalAiosPalette.current.bad
    val badSoft: Color @Composable get() = LocalAiosPalette.current.badSoft
    val warn: Color @Composable get() = LocalAiosPalette.current.warn
    val warnSoft: Color @Composable get() = LocalAiosPalette.current.warnSoft
    val border: Color @Composable get() = LocalAiosPalette.current.border
    val borderStrong: Color @Composable get() = LocalAiosPalette.current.borderStrong
    val seal: Color @Composable get() = LocalAiosPalette.current.seal
}
