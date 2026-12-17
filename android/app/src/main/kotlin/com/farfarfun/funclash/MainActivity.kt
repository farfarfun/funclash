package com.farfarfun.funclash

import android.app.Activity
import android.content.Intent
import android.net.VpnService
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private var pending: MethodChannel.Result? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "funclash/host")
            .setMethodCallHandler { call, reply ->
                if (call.method != "connect") {
                    reply.notImplemented()
                } else if (pending != null) {
                    reply.error("busy", null, null)
                } else {
                    val prompt = VpnService.prepare(this)
                    if (prompt == null) connect(reply) else {
                        pending = reply
                        startActivityForResult(prompt, 194)
                    }
                }
            }
    }

    private fun connect(reply: MethodChannel.Result) {
        ServiceState.connect(applicationContext) { value ->
            if (value == null) reply.error("offline", null, null)
            else reply.success(value)
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != 194) return
        val reply = pending ?: return
        pending = null
        if (resultCode == Activity.RESULT_OK) connect(reply)
        else reply.error("denied", null, null)
    }
}
