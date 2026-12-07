package com.ailearningos.app.ui.voice

import android.Manifest
import android.app.Activity
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect

/** 页面侧的「点麦克风」入口：没授权先申请，授权后自动开始录 */
class SpeechInputController(val tap: () -> Unit)

/**
 * 把 [SpeechInputViewModel] 接到界面上：进入页面时读一次系统授权，
 * 没授权就先弹系统申请，同意后直接开始录音（用户不必再点一次）。
 * App 退到后台时收掉没结束的录音——后台本来也采不到声音，麦克风指示灯不该一直亮着。
 */
@Composable
fun rememberSpeechInput(viewModel: SpeechInputViewModel): SpeechInputController {
    val context = LocalContext.current
    var startAfterGrant by remember { mutableStateOf(false) }
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        viewModel.setMicGranted(granted)
        if (granted && startAfterGrant) viewModel.toggle()
        startAfterGrant = false
    }
    LaunchedEffect(Unit) {
        viewModel.setMicGranted(
            ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED,
        )
    }
    // 转屏重建不算退到后台——那一下不该把正在录的这段丢掉
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        if ((context as? Activity)?.isChangingConfigurations != true) viewModel.cancel()
    }
    return remember(launcher) {
        SpeechInputController {
            if (viewModel.state.value.micGranted) {
                viewModel.toggle()
            } else {
                startAfterGrant = true
                launcher.launch(Manifest.permission.RECORD_AUDIO)
            }
        }
    }
}
