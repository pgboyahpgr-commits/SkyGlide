package dev.glidecue

import android.app.*
import android.content.Intent
import android.os.Handler
import android.os.Looper

/** Keep the loopback receiver runnable while the system browser owns the foreground. */
class LoginSessionService : Service() {
    private val timer = Handler(Looper.getMainLooper())
    override fun onBind(intent: Intent) = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val channel = NotificationChannel("account_sign_in", "Account sign-in", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
        val note = Notification.Builder(this, channel.id)
            .setSmallIcon(R.drawable.sg_layers)
            .setContentTitle("Connecting to ChatGPT")
            .setContentText("Finish in the browser, then return to SkyGlide.")
            .setOngoing(true).setTimeoutAfter(165_000).build()
        try {
            startForeground(83, note)
            timer.postDelayed({ stopSelf(startId) }, 165_000)
        } catch (_: SecurityException) { stopSelf(startId) }
        return START_NOT_STICKY
    }

    override fun onTimeout(startId: Int) = stopSelf()
    override fun onDestroy() {
        timer.removeCallbacksAndMessages(null)
        super.onDestroy()
    }
}
