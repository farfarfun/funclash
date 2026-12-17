package com.farfarfun.funclash

import android.app.Activity
import android.content.Intent
import android.net.VpnService
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private var pending: Pair<MethodChannel.Result, ByteArray>? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "funclash/host")
            .setMethodCallHandler { call, reply ->
                val key = call.arguments as? ByteArray
                if (call.method != "connect") {
                    reply.notImplemented()
                } else if (key == null || key.size != 32) {
                    reply.error("invalid_key", null, null)
                } else if (pending != null) {
                    reply.error("busy", null, null)
                } else {
                    val prompt = VpnService.prepare(this)
                    if (prompt == null) connect(reply, key) else {
                        pending = reply to key
                        startActivityForResult(prompt, 194)
                    }
                }
            }
    }

    private fun connect(reply: MethodChannel.Result, key: ByteArray) {
        ServiceState.connect(applicationContext, key) { value ->
            if (value == null) reply.error("offline", null, null)
            else reply.success(value)
        }
    }

    override fun onDestroy() {
        pending?.first?.error("cancelled", null, null)
        pending = null
        super.onDestroy()
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != 194) return
        val (reply, key) = pending ?: return
        pending = null
        if (resultCode == Activity.RESULT_OK && VpnService.prepare(this) == null) connect(reply, key)
        else reply.error("denied", null, null)
    }
}
