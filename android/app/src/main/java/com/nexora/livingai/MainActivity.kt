package com.nexora.livingai

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { LivingScreen() } }
    }
}

@Composable
fun LivingScreen() {
    var input by remember { mutableStateOf("") }
    var answer by remember { mutableStateOf("Connect to your trusted NEXORA host to begin.") }
    var apiBase by remember { mutableStateOf("http://10.0.2.2:8000") }
    var busy by remember { mutableStateOf(false) }
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Text("NEXORA", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            Text("Living AI", style = MaterialTheme.typography.headlineLarge)
            Text("Your personal local-first intelligence companion.")
            Card(shape = RoundedCornerShape(18.dp)) { Text(answer, Modifier.padding(18.dp)) }
            OutlinedTextField(value = apiBase, onValueChange = { apiBase = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Trusted AI host URL") }, singleLine = true)
            OutlinedTextField(value = input, onValueChange = { input = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Message your AI") })
            Button(onClick = {
                val prompt = input.trim()
                val base = apiBase.trim().trimEnd('/')
                if (prompt.isNotEmpty() && !busy && (base.startsWith("http://") || base.startsWith("https://"))) {
                    input = ""; busy = true
                    scope.launch {
                        answer = try {
                            withContext(Dispatchers.IO) {
                                val json = JSONObject().put("message", prompt).put("conversation_id", "android-default")
                                val body = json.toString().toRequestBody("application/json".toMediaType())
                                val request = Request.Builder().url("$base/api/chat").post(body).build()
                                OkHttpClient().newCall(request).execute().use { response ->
                                    if (!response.isSuccessful) error("HTTP ${response.code}")
                                    JSONObject(response.body!!.string()).getString("response")
                                }
                            }
                        } catch (e: Exception) { "Connection error: ${e.message}. Check host URL, network and backend access policy." }
                        busy = false
                    }
                } else if (!base.startsWith("http://") && !base.startsWith("https://")) {
                    answer = "Enter a valid trusted host URL beginning with http:// or https://."
                }
            }, enabled = !busy, modifier = Modifier.fillMaxWidth()) { Text(if (busy) "Thinking…" else "Send message") }
            HorizontalDivider()
            Text("Device shortcuts", style = MaterialTheme.typography.titleMedium)
            Text("These open Android-owned settings screens. Android keeps control of permissions and confirmations.")
            OutlinedButton(onClick = { context.startActivity(Intent(Settings.ACTION_SETTINGS)) }, modifier = Modifier.fillMaxWidth()) { Text("Open Android settings") }
            OutlinedButton(onClick = { context.startActivity(Intent(Settings.ACTION_WIFI_SETTINGS)) }, modifier = Modifier.fillMaxWidth()) { Text("Open Wi-Fi settings") }
            OutlinedButton(onClick = { context.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + context.packageName))) }, modifier = Modifier.fillMaxWidth()) { Text("Open NEXORA app permissions") }
            OutlinedButton(onClick = { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://github.com/abdulraheemnohri/NEXORA-LIVING-AI"))) }, modifier = Modifier.fillMaxWidth()) { Text("Open project website") }
            Text("No silent settings changes, background screen capture or permission bypass. More device integrations require explicit Android permissions and user activation.", style = MaterialTheme.typography.bodySmall)
        }
    }
}
