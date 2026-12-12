package com.nexora.livingai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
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
    var answer by remember { mutableStateOf("Connect to your Linux host to begin.") }
    var busy by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Text("NEXORA", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            Text("Living AI", style = MaterialTheme.typography.headlineLarge)
            Text("Your personal local-first intelligence companion.")
            Card(shape = RoundedCornerShape(18.dp)) { Text(answer, Modifier.padding(18.dp)) }
            Spacer(Modifier.weight(1f))
            OutlinedTextField(value = input, onValueChange = { input = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Message your AI") })
            Button(onClick = {
                val prompt = input.trim()
                if (prompt.isNotEmpty() && !busy) {
                    input = ""; busy = true
                    scope.launch {
                        answer = try {
                            withContext(Dispatchers.IO) {
                                val json = JSONObject().put("message", prompt).put("conversation_id", "android-default")
                                val body = json.toString().toRequestBody("application/json".toMediaType())
                                val request = Request.Builder().url("http://10.0.2.2:8000/api/chat").post(body).build()
                                OkHttpClient().newCall(request).execute().use { response ->
                                    if (!response.isSuccessful) error("HTTP ${response.code}")
                                    JSONObject(response.body!!.string()).getString("response")
                                }
                            }
                        } catch (e: Exception) { "Connection error: ${e.message}. Configure the Linux host address." }
                        busy = false
                    }
                }
            }, enabled = !busy, modifier = Modifier.fillMaxWidth()) { Text(if (busy) "Thinking…" else "Send message") }
        }
    }
}
