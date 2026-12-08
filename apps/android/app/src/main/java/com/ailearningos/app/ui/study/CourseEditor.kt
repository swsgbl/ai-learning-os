package com.ailearningos.app.ui.study

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.ailearningos.app.data.remote.CourseManageRequest
import com.ailearningos.app.data.remote.StudyChapterDto
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 「管理课程」：生成好的定制课程随时可以改，不必重新生成一门。
 *
 * 入口在课程页右上角（[ManageCourseEntry]，五个动作的菜单）；选中哪一项，
 * 章节卡片的位置就换成编辑栏（[CourseEditor]）——不用弹窗：键盘弹出时
 * 输入框和按钮都还能滚到。改不了的时候原因就地写出来（考试还没交卷 /
 * 没有配置 AI / 网络问题），这时课程没有任何改动。
 */

/** 课程页右上角的「管理课程」与它的菜单 */
@Composable
fun ManageCourseEntry(
    open: Boolean,
    onOpenChange: (Boolean) -> Unit,
    chapterNo: Int?,
    onPick: (CourseEdit) -> Unit,
) {
    Box {
        TextButton(onClick = { onOpenChange(true) }) {
            Text("管理课程", color = AiosColors.accentStrong)
        }
        DropdownMenu(expanded = open, onDismissRequest = { onOpenChange(false) }) {
            ManageOption("改课程名", "换个名字或学习目标") { onPick(CourseEdit.Rename) }
            if (chapterNo != null) {
                ManageOption("手改第 $chapterNo 章", "这一章的标题、学习目标、练习") { onPick(CourseEdit.Chapter(chapterNo)) }
            }
            ManageOption("加深整门课", "AI 把每一章往深里改一步，难度各上调一级") { onPick(CourseEdit.Deepen) }
            ManageOption("往后接着写", "AI 续写 1–4 章，接着最后一章往下教") { onPick(CourseEdit.Extend) }
            ManageOption("按要求优化", "写一句想怎么改，AI 逐章改进") { onPick(CourseEdit.Optimize) }
        }
    }
}

@Composable
private fun ManageOption(title: String, detail: String, onClick: () -> Unit) {
    DropdownMenuItem(
        text = {
            Column {
                Text(title, style = MaterialTheme.typography.bodyLarge)
                Text(detail, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
            }
        },
        onClick = onClick,
    )
}

/** 编辑栏的一栏：标题、说明、输入区，以及「现在能不能提交、提交什么」 */
private class EditorForm(
    val heading: String,
    val description: String,
    val submitLabel: String,
    val busyLabel: String,
    // null = 还没什么可提交的（没填、没改）
    val request: CourseManageRequest?,
    val fields: @Composable () -> Unit,
)

/** 编辑栏里用户输入的东西（各栏只用其中几项） */
internal data class EditorInput(
    val text: String = "",
    val objectives: String = "",
    val stem: String = "",
    val count: Int = 2,
)

/** 打开某一栏时输入框里先放什么：改名放着现在的课程名，手改放着这一章现在的内容，其余是空的 */
internal fun initialEditorInput(edit: CourseEdit, goal: String, chapter: StudyChapterDto?): EditorInput = when (edit) {
    CourseEdit.Rename -> EditorInput(text = goal)
    is CourseEdit.Chapter -> EditorInput(
        text = chapter?.title.orEmpty(),
        objectives = chapter?.objectives.orEmpty(),
        stem = chapter?.assessment_stem.orEmpty(),
    )
    else -> EditorInput()
}

/** 现在的输入够不够提交、提交什么；null = 还没什么可提交的（没填、没改） */
internal fun editorRequest(
    edit: CourseEdit,
    input: EditorInput,
    goal: String,
    chapter: StudyChapterDto?,
): CourseManageRequest? = when (edit) {
    CourseEdit.Rename -> changed(input.text, goal)?.let { CourseManageRequest(action = "rename", goal = it) }

    is CourseEdit.Chapter -> CourseManageRequest(
        action = "edit",
        chapter_no = edit.chapterNo,
        title = changed(input.text, chapter?.title.orEmpty()),
        objectives = changed(input.objectives, chapter?.objectives.orEmpty()),
        assessment_stem = changed(input.stem, chapter?.assessment_stem.orEmpty()),
    ).takeIf { it.title != null || it.objectives != null || it.assessment_stem != null }

    CourseEdit.Deepen -> CourseManageRequest(action = "deepen")
    CourseEdit.Extend -> CourseManageRequest(action = "extend", count = input.count)
    CourseEdit.Optimize -> changed(input.text, "")?.let { CourseManageRequest(action = "optimize", note = it) }
}

// 改了才提交；清空的不算（服务端不接受空白字段）
private fun changed(value: String, old: String): String? = value.trim().takeIf { it.isNotBlank() && it != old }

/** 编辑栏：占着章节卡片的位置，内容可滚 */
@Composable
fun CourseEditor(
    edit: CourseEdit,
    goal: String,
    chapter: StudyChapterDto?,
    chapterCount: Int,
    saving: Boolean,
    saveError: String?,
    onSubmit: (CourseManageRequest) -> Unit,
    onCancel: () -> Unit,
) {
    val form = rememberEditorForm(edit, goal, chapter, chapterCount)
    Column(
        Modifier
            .fillMaxWidth()
            .imePadding()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 16.dp, vertical = 4.dp),
    ) {
        PaperCard(contentPadding = PaddingValues(16.dp)) {
            Text(form.heading, style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(4.dp))
            Text(form.description, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
            Spacer(Modifier.height(12.dp))
            form.fields()
            if (saveError != null) {
                Spacer(Modifier.height(10.dp))
                Text(
                    saveError,
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.warn,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                )
            }
            Spacer(Modifier.height(14.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedButton(onClick = onCancel, enabled = !saving, modifier = Modifier.weight(1f)) {
                    Text(if (saving) "请稍等…" else "先不改了", maxLines = 1)
                }
                Button(
                    onClick = { form.request?.let(onSubmit) },
                    enabled = !saving && form.request != null,
                    modifier = Modifier.weight(1f),
                ) {
                    if (saving) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(16.dp),
                            strokeWidth = 2.dp,
                            color = AiosColors.accentFg,
                        )
                        Spacer(Modifier.width(8.dp))
                    }
                    Text(if (saving) form.busyLabel else form.submitLabel, maxLines = 1)
                }
            }
        }
    }
}

@Composable
private fun rememberEditorForm(edit: CourseEdit, goal: String, chapter: StudyChapterDto?, chapterCount: Int): EditorForm {
    var input by remember(edit) { mutableStateOf(initialEditorInput(edit, goal, chapter)) }
    val request = editorRequest(edit, input, goal, chapter)
    return when (edit) {
        CourseEdit.Rename -> EditorForm(
            heading = "改课程名",
            description = "课程名就是这门课的学习目标。首页卡片、考场里显示的都会跟着改。",
            submitLabel = "保存新名字",
            busyLabel = "正在保存…",
            request = request,
            fields = { EditorField(input.text, { input = input.copy(text = it) }, "课程名（学习目标）", minLines = 2) },
        )

        is CourseEdit.Chapter -> EditorForm(
            heading = "手改第 ${edit.chapterNo} 章",
            description = "标题、学习目标、练习想怎么改就怎么改；没改的保持原样。",
            submitLabel = "保存这一章",
            busyLabel = "正在保存…",
            request = request,
            fields = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    EditorField(input.text, { input = input.copy(text = it) }, "标题")
                    EditorField(input.objectives, { input = input.copy(objectives = it) }, "学习目标", minLines = 2)
                    EditorField(input.stem, { input = input.copy(stem = it) }, "练一练", minLines = 3)
                }
            },
        )

        CourseEdit.Deepen -> EditorForm(
            heading = "加深整门课",
            description = "AI 把每一章的学习目标、练习、评分要点往深里改一步（原理、适用边界、易错点、综合应用），" +
                "难度各上调一级。现在共 $chapterCount 章。",
            submitLabel = "加深整门课",
            busyLabel = "AI 正在改稿…",
            request = request,
            fields = { AiRequirementNote() },
        )

        CourseEdit.Extend -> EditorForm(
            heading = "往后接着写",
            description = "AI 接着最后一章往下教，不重复已有内容。现在共 $chapterCount 章。",
            submitLabel = "续写 ${input.count} 章",
            busyLabel = "AI 正在改稿…",
            request = request,
            fields = {
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("续写", style = MaterialTheme.typography.bodyMedium)
                    for (option in 1..4) {
                        FilterChip(
                            selected = input.count == option,
                            onClick = { input = input.copy(count = option) },
                            label = { Text("$option 章") },
                        )
                    }
                }
                Spacer(Modifier.height(8.dp))
                AiRequirementNote()
            },
        )

        CourseEdit.Optimize -> EditorForm(
            heading = "按要求优化",
            description = "写一句想怎么改，AI 逐章改进标题、学习目标和练习；章数不变。",
            submitLabel = "开始优化",
            busyLabel = "AI 正在改稿…",
            request = request,
            fields = {
                EditorField(
                    input.text,
                    { input = input.copy(text = it) },
                    "想怎么改",
                    minLines = 3,
                    placeholder = "比如：多举生活里的例子、练习更贴近考试",
                )
            },
        )
    }
}

@Composable
private fun EditorField(
    value: String,
    onValueChange: (String) -> Unit,
    label: String,
    minLines: Int = 1,
    placeholder: String? = null,
) {
    OutlinedTextField(
        value = value,
        onValueChange = onValueChange,
        label = { Text(label) },
        placeholder = placeholder?.let { { Text(it) } },
        minLines = minLines,
        modifier = Modifier.fillMaxWidth(),
    )
}

@Composable
private fun AiRequirementNote() {
    Text(
        "加深、续写、优化需要 AI（个人密钥，或服务端自带的网关）。没有配置时会如实告诉你改不了，课程不会有任何改动。",
        style = MaterialTheme.typography.bodySmall,
        color = AiosColors.muted,
    )
}
