package com.ailearningos.app.ui.theme

import android.graphics.Bitmap
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageShader
import androidx.compose.ui.graphics.ShaderBrush
import androidx.compose.ui.graphics.TileMode
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.toArgb
import kotlin.random.Random

/*
 * 纸纹：一张固定随机种子的细颗粒，平铺在纸底色上。
 * 纯色底再准也像塑料；一点点深浅不一的细屑才像纸。颗粒很淡（平均不到 3% 的不透明度），
 * 不影响文字对比度。只生成一次（两套：浅色纸用深颗粒，墨夜用浅颗粒），约 64KB 常驻。
 */
private const val GRAIN_TILE = 128

private fun grainBrush(grain: Color, seed: Long): ShaderBrush {
    val pixels = IntArray(GRAIN_TILE * GRAIN_TILE)
    val random = Random(seed)
    for (index in pixels.indices) {
        // 大多数像素是透明的，少数是带一点透明度的细屑——看起来是纸浆，不是噪点图
        val roll = random.nextInt(100)
        val alpha = when {
            roll < 58 -> 0
            roll < 92 -> random.nextInt(5, 14)
            else -> random.nextInt(14, 30)
        }
        pixels[index] = (alpha shl 24) or (grain.toArgb() and 0x00FFFFFF)
    }
    val bitmap = Bitmap.createBitmap(pixels, GRAIN_TILE, GRAIN_TILE, Bitmap.Config.ARGB_8888)
    return ShaderBrush(ImageShader(bitmap.asImageBitmap(), TileMode.Repeated, TileMode.Repeated))
}

private val paperGrain: ShaderBrush by lazy { grainBrush(PaperPalette.grain, seed = 2026_1207L) }
private val nightGrain: ShaderBrush by lazy { grainBrush(NightPalette.grain, seed = 2026_1208L) }

/** 给纸底加上纸纹与一点点四周变深（像一页放久了的纸）；`dark` 跟随主题 */
fun Modifier.paperGrain(dark: Boolean, vignette: Boolean = true): Modifier {
    val grain = if (dark) nightGrain else paperGrain
    val shade = if (dark) Color.Black else Color(0xFF6A4E14)
    return drawBehind {
        drawRect(grain)
        if (vignette) {
            val radius = size.maxDimension * 0.95f
            drawRect(
                Brush.radialGradient(
                    colors = listOf(Color.Transparent, shade.copy(alpha = 0.085f)),
                    center = Offset(size.width * 0.5f, size.height * 0.3f),
                    radius = radius,
                ),
            )
        }
    }
}
