package com.ailearningos.app.narration

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.ServiceInfo
import android.graphics.drawable.Icon
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.session.MediaSession
import android.media.session.PlaybackState
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import androidx.core.content.ContextCompat
import com.ailearningos.app.AiosApplication
import com.ailearningos.app.MainActivity
import com.ailearningos.app.R
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

/**
 * 音频焦点（API 26+ 的 AudioFocusRequest）。朗读是「讲话」，不是背景音乐：
 * 别的应用短促出声（导航提示）时宁可暂停也不压低音量——讲课被压低等于听不清。
 */
class AndroidAudioFocus(context: Context) : AudioFocus {
    private val audioManager = context.getSystemService(AudioManager::class.java)
    private val handler = Handler(Looper.getMainLooper())
    private var request: AudioFocusRequest? = null

    override fun request(onLoss: (transient: Boolean) -> Unit): Boolean {
        abandon()
        val built = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build(),
            )
            .setWillPauseWhenDucked(true)
            .setOnAudioFocusChangeListener(
                { change ->
                    when (change) {
                        AudioManager.AUDIOFOCUS_LOSS -> onLoss(false)
                        AudioManager.AUDIOFOCUS_LOSS_TRANSIENT -> onLoss(true)
                    }
                },
                handler,
            )
            .build()
        request = built
        return audioManager.requestAudioFocus(built) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
    }

    override fun abandon() {
        request?.let { audioManager.abandonAudioFocusRequest(it) }
        request = null
    }
}

/** 前台媒体服务的开关：朗读器只说「跑起来 / 收掉」，通知栏与媒体会话由服务自己维护 */
class NarratorServiceController(private val context: Context) : NarratorServiceBridge {
    override fun ensureRunning() {
        ContextCompat.startForegroundService(context, Intent(context, NarratorService::class.java))
    }

    override fun stop() {
        context.stopService(Intent(context, NarratorService::class.java))
    }
}

/**
 * AI 讲师的前台媒体服务：退到后台、锁屏时继续朗读，并在通知栏 / 锁屏 / 耳机线上提供控制。
 *
 * 设计取舍：音频由 [Narrator]（应用级单例）驱动，这个服务只做三件事——
 * 1. 保持前台（播放中挂部分唤醒锁，屏幕关了也不停）；
 * 2. 把朗读状态投影到系统媒体会话（android.media.session）与媒体通知；
 * 3. 把通知栏 / 蓝牙 / 耳机线的操作转回朗读器。
 * 暂停时退出前台但保留一条可划掉的通知，几分钟后自动收掉。
 */
class NarratorService : Service() {

    private lateinit var mediaSession: MediaSession
    private val scope = MainScope()
    private val handler = Handler(Looper.getMainLooper())
    private var wakeLock: PowerManager.WakeLock? = null
    private var noisyReceiver: BroadcastReceiver? = null
    private var idleStop: Runnable? = null

    private val narrator: Narrator get() = (application as AiosApplication).container.narrator
    private val notifications: NotificationManager get() = getSystemService(NotificationManager::class.java)

    override fun onCreate() {
        super.onCreate()
        ensureChannel()
        mediaSession = MediaSession(this, SESSION_TAG).apply {
            setCallback(
                object : MediaSession.Callback() {
                    override fun onPlay() = narrator.resume()

                    override fun onPause() = narrator.pause()

                    override fun onSkipToNext() = narrator.next()

                    override fun onSkipToPrevious() = narrator.previous()

                    override fun onStop() {
                        narrator.stop()
                        stopSelf()
                    }
                },
            )
        }
        scope.launch { narrator.state.collect { render(it) } }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        ensureChannel()
        // startForegroundService 起来的服务必须在 5 秒内进入前台，先放一张当前状态的通知
        showForeground(buildNotification(narrator.state.value))
        when (intent?.action) {
            ACTION_PLAY_PAUSE -> if (narrator.state.value.isBusy) narrator.pause() else narrator.resume()
            ACTION_NEXT -> narrator.next()
            ACTION_PREVIOUS -> narrator.previous()
            ACTION_STOP -> {
                narrator.stop()
                stopSelf()
            }
        }
        return START_NOT_STICKY
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onTaskRemoved(rootIntent: Intent?) {
        // 用户划掉任务：正在讲就继续（这是前台服务的意义），暂停中的顺手收掉
        if (!narrator.state.value.isBusy) stopSelf()
    }

    override fun onDestroy() {
        idleStop?.let(handler::removeCallbacks)
        unregisterNoisy()
        releaseWakeup()
        scope.cancel()
        if (::mediaSession.isInitialized) {
            mediaSession.isActive = false
            mediaSession.release()
        }
        super.onDestroy()
    }

    // ---------- 状态 → 前台 / 通知 / 媒体会话 ----------

    private fun render(state: NarratorState) {
        idleStop?.let(handler::removeCallbacks)
        idleStop = null
        when {
            !state.hasContent -> {
                stopForegroundSafely()
                stopSelf()
            }

            state.isBusy -> {
                showForeground(buildNotification(state))
                acquireWakeup()
                registerNoisy()
            }

            state.status == NarratorStatus.Ended -> {
                unregisterNoisy()
                releaseWakeup()
                stopForegroundSafely()
                stopSelf()
            }

            else -> {
                // 暂停 / 失败：退出前台，留一条可划掉的通知；几分钟后没人管就收掉
                unregisterNoisy()
                releaseWakeup()
                stopForeground(Service.STOP_FOREGROUND_DETACH)
                notifications.notify(NOTIFICATION_ID, buildNotification(state))
                idleStop = Runnable { if (!narrator.state.value.isBusy) stopSelf() }
                    .also { handler.postDelayed(it, IDLE_STOP_MILLIS) }
            }
        }
        updateSession(state)
    }

    private fun stopForegroundSafely() {
        stopForeground(Service.STOP_FOREGROUND_REMOVE)
    }

    private fun showForeground(notification: Notification) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIFICATION_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK)
        } else {
            startForeground(NOTIFICATION_ID, notification)
        }
    }

    private fun updateSession(state: NarratorState) {
        val heading = state.currentItem?.heading ?: state.title
        mediaSession.setMetadata(
            android.media.MediaMetadata.Builder()
                .putString(android.media.MediaMetadata.METADATA_KEY_TITLE, heading)
                .putString(android.media.MediaMetadata.METADATA_KEY_DISPLAY_TITLE, heading)
                .putString(android.media.MediaMetadata.METADATA_KEY_ARTIST, state.title)
                .putString(android.media.MediaMetadata.METADATA_KEY_DISPLAY_SUBTITLE, state.title)
                .build(),
        )
        val code = when (state.status) {
            NarratorStatus.Playing -> PlaybackState.STATE_PLAYING
            NarratorStatus.Paused -> PlaybackState.STATE_PAUSED
            NarratorStatus.Failed -> PlaybackState.STATE_ERROR
            NarratorStatus.Ended -> PlaybackState.STATE_STOPPED
            NarratorStatus.Idle -> PlaybackState.STATE_NONE
        }
        mediaSession.setPlaybackState(
            PlaybackState.Builder()
                .setActions(
                    PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or PlaybackState.ACTION_PLAY_PAUSE or
                        PlaybackState.ACTION_SKIP_TO_NEXT or PlaybackState.ACTION_SKIP_TO_PREVIOUS or
                        PlaybackState.ACTION_STOP,
                )
                .setState(code, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 1f)
                .build(),
        )
        mediaSession.isActive = state.hasContent
    }

    // ---------- 通知 ----------

    private fun ensureChannel() {
        val manager = notifications ?: return
        manager.createNotificationChannel(
            NotificationChannel(CHANNEL_ID, getString(R.string.narrator_channel), NotificationManager.IMPORTANCE_LOW),
        )
    }

    private fun buildNotification(state: NarratorState): Notification {
        val heading = state.currentItem?.heading ?: state.title
        val position = if (state.items.size > 1) "${state.itemIndex + 1} / ${state.items.size}" else ""
        val openApp = PendingIntent.getActivity(
            this,
            0,
            Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
        )
        // 用系统自带的媒体通知样式（minSdk 26 ≥ 21）：不需要再引 androidx.media
        val builder = Notification.Builder(this, CHANNEL_ID)
            .setSmallIcon(Icon.createWithResource(this, R.drawable.ic_stat_narrator))
            .setContentTitle(heading)
            .setContentText(position.ifEmpty { state.title })
            .setSubText(position.ifEmpty { null } ?: state.title)
            .setContentIntent(openApp)
            .setOnlyAlertOnce(true)
            .setShowWhen(false)
            .setOngoing(state.isBusy)
            .setAutoCancel(!state.isBusy)
            .setVisibility(Notification.VISIBILITY_PUBLIC)
            .setCategory(Notification.CATEGORY_TRANSPORT)
            .addAction(action(R.drawable.ic_stat_previous, R.string.narrator_previous, ACTION_PREVIOUS, 1))
            .addAction(
                action(
                    if (state.isBusy) R.drawable.ic_stat_pause else R.drawable.ic_stat_play,
                    if (state.isBusy) R.string.narrator_pause else R.string.narrator_play,
                    ACTION_PLAY_PAUSE,
                    2,
                ),
            )
            .addAction(action(R.drawable.ic_stat_next, R.string.narrator_next, ACTION_NEXT, 3))
            .setStyle(
                Notification.MediaStyle()
                    .setMediaSession(mediaSession.sessionToken)
                    .setShowActionsInCompactView(0, 1, 2),
            )
        state.message?.let { builder.setContentText(it) }
        return builder.build()
    }

    private fun action(icon: Int, label: Int, intentAction: String, requestCode: Int): Notification.Action =
        Notification.Action.Builder(
            Icon.createWithResource(this, icon),
            getString(label),
            servicePendingIntent(intentAction, requestCode),
        ).build()

    private fun servicePendingIntent(action: String, requestCode: Int): PendingIntent =
        PendingIntent.getForegroundService(
            this,
            requestCode,
            Intent(this, NarratorService::class.java).setAction(action),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
        )

    // ---------- 屏幕关了也要讲 / 拔掉耳机就停 ----------

    private fun acquireWakeup() {
        if (wakeLock?.isHeld == true) return
        val power = getSystemService(PowerManager::class.java)
        wakeLock = power.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, WAKE_LOCK_TAG).apply {
            setReferenceCounted(false)
            acquire()
        }
    }

    private fun releaseWakeup() {
        wakeLock?.takeIf { it.isHeld }?.release()
        wakeLock = null
    }

    private fun registerNoisy() {
        if (noisyReceiver != null) return
        val receiver = object : BroadcastReceiver() {
            override fun onReceive(context: Context?, intent: Intent?) {
                if (intent?.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) narrator.pause()
            }
        }
        ContextCompat.registerReceiver(
            this,
            receiver,
            IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
            ContextCompat.RECEIVER_NOT_EXPORTED,
        )
        noisyReceiver = receiver
    }

    private fun unregisterNoisy() {
        noisyReceiver?.let { runCatching { unregisterReceiver(it) } }
        noisyReceiver = null
    }

    companion object {
        const val CHANNEL_ID = "aios_narrator"
        const val NOTIFICATION_ID = 4_201
        private const val SESSION_TAG = "AiosNarrator"
        private const val WAKE_LOCK_TAG = "aios:narrator"
        private const val ACTION_PLAY_PAUSE = "com.ailearningos.app.narration.PLAY_PAUSE"
        private const val ACTION_NEXT = "com.ailearningos.app.narration.NEXT"
        private const val ACTION_PREVIOUS = "com.ailearningos.app.narration.PREVIOUS"
        private const val ACTION_STOP = "com.ailearningos.app.narration.STOP"

        /** 暂停后通知栏保留这么久，没人再点就收掉服务 */
        const val IDLE_STOP_MILLIS = 5 * 60 * 1000L
    }
}
