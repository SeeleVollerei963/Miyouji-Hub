from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
start = s.index("    private fun startListening() {")
end = s.index("    private fun speak(text: String) {")
new = r'''    private fun startListening() {
        if (recording) return
        if (ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.RECORD_AUDIO
            ) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1001)
            return
        }
        recording = true
        if (WakeWordService.isRunning) stopWakeService()
        WavRecorder.reset()
        binding.tvDialog.visibility = View.GONE
        Toast.makeText(this, "录音 5 秒，请说话", Toast.LENGTH_SHORT).show()
        audioExecutor.execute {
            val wav = WavRecorder.record(5)
            runOnUiThread { handleWav(wav) }
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 1001) {
            recording = false
            val ok = grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED
            Toast.makeText(
                this,
                if (ok) "麦克风权限已开，再点“听我说”" else "需要麦克风权限才能听你说话",
                Toast.LENGTH_SHORT
            ).show()
        }
    }

    private fun handleWav(wav: ByteArray?) {
        if (wav == null) {
            recording = false
            Toast.makeText(this, "没录到声音", Toast.LENGTH_SHORT).show()
            restartWakeIfNeeded()
            return
        }
        scope.launch {
            val text = client.transcribe(wav)
            if (text == null) {
                binding.tvDialog.text = "没听清，再说一次？"
                binding.tvDialog.visibility = View.VISIBLE
                setMood("SPEAK")
                speak("没听清，再说一次？")
            } else {
                val ctx = AgentContext(
                    recentEvents = EventRepository.events.value.take(5).map {
                        "${it.event}: ${it.message}"
                    },
                    history = memory.snapshot()
                )
                val reply = runCatching { agent.reply(text, ctx) }.getOrElse {
                    AgentReply(LocalAgent.reply(text))
                }
                memory.addUser(text)
                memory.addAssistant(reply.text)
                Log.d(
                    "SeeleAgest",
                    "agent source=${reply.source} history=${ctx.history.size} len=${reply.text.length}"
                )
                binding.tvDialog.text = "你：$text\n希儿：${reply.text}"
                binding.tvDialog.visibility = View.VISIBLE
                setMood(reply.mood)
                speak(reply.text)
            }
            recording = false
        }
    }

'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("patched listening")
