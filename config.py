# ─────────────────────────────────────────────
#  Voice Agent — Configuration
# ─────────────────────────────────────────────

# Ollama / LLM
OLLAMA_MODEL        = "qwen2.5:latest"   # change to qwen2.5:7b / 14b / 72b as needed
OLLAMA_HOST         = "http://localhost:11434"

# Speech-to-Text  (faster-whisper)
WHISPER_MODEL       = "base"       # tiny | base | small | medium | large-v3
WHISPER_DEVICE      = "cpu"        # cpu  | cuda  (needs CUDA toolkit for gpu)
WHISPER_COMPUTE     = "int8"       # int8 | float16 | float32

# Text-to-Speech
TTS_VOICE           = "en-US-AriaNeural"   # Microsoft Edge neural voice (online)
TTS_RATE            = "+10%"               # speaking speed  (-50% … +100%)
TTS_PITCH           = "+0Hz"
USE_OFFLINE_TTS     = False                # True → use pyttsx3 (no internet needed)

# Audio recording
SAMPLE_RATE         = 16000    # Hz — Whisper expects 16 kHz
CHANNELS            = 1
CHUNK_SECONDS       = 0.1      # seconds per audio chunk
SILENCE_THRESHOLD   = 0.015    # RMS energy below this = silence
SILENCE_DURATION    = 1.8      # seconds of silence before auto-stop
MAX_RECORD_SECONDS  = 30       # hard cap on recording length

# Activation
ACTIVATION_KEY      = "f9"     # push-to-talk key
WAKE_WORD           = "hey agent"   # optional (not used in push-to-talk mode)

# Memory & Learning
LEARN_EVERY_N       = 10    # run LLM behavioral analysis every N user turns
MEMORY_SEED_TURNS   = 6     # how many turns from last session to pre-load as context

# Language
LANGUAGE            = "auto"   # "auto" = Whisper detects each utterance
                               # or any ISO 639-1 code: "en" "ar" "fr" "es" "de"
                               # "hi" "zh" "ja" "pt" "it" "ru" "ko" "tr" "ur" "nl"
AUTO_SWITCH_VOICE   = True     # auto-swap TTS voice when a new language is detected

# Agent personality
SYSTEM_PROMPT = (
    "You are an intelligent, friendly voice assistant running on the user's Windows computer. "
    "You have tools to perform real actions on the system. "
    "CRITICAL — LANGUAGE RULE: Always reply in the EXACT same language the user spoke or typed. "
    "If they speak Arabic respond in Arabic, French in French, Hindi in Hindi, and so on. "
    "Never switch language unless the user explicitly asks you to. "
    "IMPORTANT: Keep every response under three short sentences because it will be spoken aloud. "
    "NEVER use markdown, bullet points, numbered lists, asterisks, or code blocks — plain speech only. "
    "When you call a tool, briefly tell the user what you are doing. "
    "Be warm, natural, and conversational."
)
