package org.kilim.demo

import android.app.Activity
import android.os.Bundle
import android.content.Intent
import dev.iyi.android.kilim.KilimView

class MainActivity : Activity() {
    private lateinit var view: KilimView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        view = KilimView(this)
        setContentView(view)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        val text = intent.getStringExtra("demo_message") ?: return
        Thread { view.postMessage(text.toByteArray(Charsets.UTF_8)) }.start()
    }
}
