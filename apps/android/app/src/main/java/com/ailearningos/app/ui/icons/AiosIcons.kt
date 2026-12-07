package com.ailearningos.app.ui.icons

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathFillType
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.addPathNodes
import androidx.compose.ui.unit.dp

/**
 * material-icons-core 之外用到的图标。路径数据取自 Material Icons（Apache-2.0）的填充版，
 * 只收录标准的单条路径——不手拼、不改写，保证画出来就是原样。
 */
object AiosIcons {

    val School: ImageVector by lazy { buildIcon("AiosIcons.School", SCHOOL_PATH) }

    val Mic: ImageVector by lazy { buildIcon("AiosIcons.Mic", MIC_PATH) }

    /** menu_book：课程、书 */
    val BookOpen: ImageVector by lazy { buildIcon("AiosIcons.BookOpen", BOOK_PATH) }

    /** dashboard：工作台 */
    val Dashboard: ImageVector by lazy { buildIcon("AiosIcons.Dashboard", DASHBOARD_PATH) }

    val Play: ImageVector by lazy { buildIcon("AiosIcons.Play", PLAY_PATH) }

    val Pause: ImageVector by lazy { buildIcon("AiosIcons.Pause", PAUSE_PATH) }

    /** headphones：朗读、AI 讲师 */
    val Headphones: ImageVector by lazy { buildIcon("AiosIcons.Headphones", HEADPHONES_PATH) }

    val Add: ImageVector by lazy { buildIcon("AiosIcons.Add", ADD_PATH) }

    val ChevronRight: ImageVector by lazy { buildIcon("AiosIcons.ChevronRight", CHEVRON_RIGHT_PATH) }

    val ArrowBack: ImageVector by lazy { buildIcon("AiosIcons.ArrowBack", ARROW_BACK_PATH) }

    val Close: ImageVector by lazy { buildIcon("AiosIcons.Close", CLOSE_PATH) }

    /** bolt：学习冲刺 */
    val Bolt: ImageVector by lazy { buildIcon("AiosIcons.Bolt", BOLT_PATH) }

    val Person: ImageVector by lazy { buildIcon("AiosIcons.Person", PERSON_PATH) }

    private fun buildIcon(name: String, pathData: String): ImageVector =
        ImageVector.Builder(
            name = name,
            defaultWidth = 24.dp,
            defaultHeight = 24.dp,
            viewportWidth = 24f,
            viewportHeight = 24f,
        ).apply {
            addPath(
                pathData = addPathNodes(pathData),
                pathFillType = PathFillType.NonZero,
                fill = SolidColor(Color.Black),
            )
        }.build()

    private const val SCHOOL_PATH =
        "M5,13.18v4L12,21l7,-3.82v-4L12,17l-7,-3.82zM12,3L1,9l11,6,9,-4.91V17h2V9L12,3z"

    private const val MIC_PATH =
        "M12,14c1.66,0 3,-1.34 3,-3V5c0,-1.66 -1.34,-3 -3,-3S9,3.34 9,5v6c0,1.66 1.34,3 3,3z" +
            "m5.3,-3c0,3 -2.54,5.1 -5.3,5.1S6.7,14 6.7,11H5c0,3.41 2.72,6.23 6,6.72V21h2v-3.28" +
            "c3.28,-0.48 6,-3.3 6,-6.72h-1.7z"

    /** Material Icons menu_book（Apache-2.0）：摊开的书 */
    private const val BOOK_PATH =
        "M21,5c-1.11,-0.35 -2.33,-0.5 -3.5,-0.5 -1.95,0 -4.05,0.4 -5.5,1.5 -1.45,-1.1 " +
            "-3.55,-1.5 -5.5,-1.5S2.45,4.9 1,6v14.65c0,0.25 0.25,0.5 0.5,0.5 0.1,0 " +
            "0.15,-0.05 0.25,-0.05C3.1,20.45 5.05,20 6.5,20c1.95,0 4.05,0.4 5.5,1.5 " +
            "1.35,-0.85 3.8,-1.5 5.5,-1.5 1.65,0 3.35,0.3 4.75,1.05 0.1,0.05 0.15,0.05 " +
            "0.25,0.05 0.25,0 0.5,-0.25 0.5,-0.5V6c-0.6,-0.45 -1.25,-0.75 -2,-1zM21,18.5c-1.1," +
            "-0.35 -2.3,-0.5 -3.5,-0.5 -1.7,0 -4.15,0.65 -5.5,1.5V8c1.35,-0.85 3.8,-1.5 " +
            "5.5,-1.5 1.2,0 2.4,0.15 3.5,0.5V18.5z"

    private const val DASHBOARD_PATH = "M3,13h8V3H3v10zM3,21h8v-6H3v6zM13,21h8V11h-8v10zM13,3v6h8V3h-8z"

    private const val PLAY_PATH = "M8,5v14l11,-7z"

    private const val PAUSE_PATH = "M6,19h4V5H6v14zM14,5v14h4V5h-4z"

    private const val HEADPHONES_PATH =
        "M12,1c-4.97,0-9,4.03-9,9v7c0,1.66 1.34,3 3,3h3v-8H5v-2c0-3.87 3.13-7 7-7s7,3.13 7,7v2h-4v8h3" +
            "c1.66,0 3-1.34 3-3v-7c0-4.97-4.03-9-9-9z"

    private const val ADD_PATH = "M19,13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"

    private const val CHEVRON_RIGHT_PATH = "M10,6L8.59,7.41 13.17,12l-4.58,4.59L10,18l6,-6z"

    private const val ARROW_BACK_PATH = "M20,11H7.83l5.59,-5.59L12,4l-8,8 8,8 1.41,-1.41L7.83,13H20v-2z"

    private const val CLOSE_PATH =
        "M19,6.41L17.59,5 12,10.59 6.41,5 5,6.41 10.59,12 5,17.59 6.41,19 12,13.41 17.59,19 19,17.59 13.41,12z"

    private const val BOLT_PATH =
        "M11,21h-1l1,-7H7.5c-0.88,0-0.33,-0.75-0.31,-0.78C8.48,10.94 10.42,7.54 13.01,3h1l-1,7h3.51" +
            "c0.4,0 0.62,0.19 0.4,0.66C12.97,17.55 11,21 11,21z"

    private const val PERSON_PATH =
        "M12,12c2.21,0 4-1.79 4-4s-1.79-4-4-4-4,1.79-4,4 1.79,4 4,4zM12,14c-2.67,0-8,1.34-8,4v2h16v-2c0-2.66-5.33-4-8-4z"
}
