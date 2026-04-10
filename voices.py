# ─────────────────────────────────────────────
#  Voice Agent — Voice Catalog  (multilingual)
#
#  42 voices across 15 languages.
#  All use Microsoft Azure Neural TTS via edge-tts (free, no API key).
# ─────────────────────────────────────────────

# ── Language metadata ─────────────────────────────────────────────────── #

LANGUAGE_NAMES: dict[str, str] = {
    "en": "English",
    "ar": "Arabic  (العربية)",
    "fr": "French  (Français)",
    "es": "Spanish (Español)",
    "de": "German  (Deutsch)",
    "hi": "Hindi   (हिन्दी)",
    "zh": "Chinese (中文)",
    "ja": "Japanese (日本語)",
    "pt": "Portuguese (Português)",
    "it": "Italian (Italiano)",
    "ru": "Russian (Русский)",
    "ko": "Korean  (한국어)",
    "tr": "Turkish (Türkçe)",
    "ur": "Urdu    (اردو)",
    "nl": "Dutch   (Nederlands)",
}

# ── Voice catalog ─────────────────────────────────────────────────────── #
#  Keys are short friendly names used in voice commands.

VOICE_CATALOG: dict[str, dict] = {

    # ══ English ══════════════════════════════════════════════════════════ #
    "aria": {
        "id": "en-US-AriaNeural", "gender": "female",
        "accent": "American English", "language": "en",
        "description": "Friendly and warm — great all-rounder",
    },
    "jenny": {
        "id": "en-US-JennyNeural", "gender": "female",
        "accent": "American English", "language": "en",
        "description": "Conversational and expressive",
    },
    "michelle": {
        "id": "en-US-MichelleNeural", "gender": "female",
        "accent": "American English", "language": "en",
        "description": "Warm and measured pace",
    },
    "guy": {
        "id": "en-US-GuyNeural", "gender": "male",
        "accent": "American English", "language": "en",
        "description": "Professional and clear",
    },
    "eric": {
        "id": "en-US-EricNeural", "gender": "male",
        "accent": "American English", "language": "en",
        "description": "Natural and calm",
    },
    "christopher": {
        "id": "en-US-ChristopherNeural", "gender": "male",
        "accent": "American English", "language": "en",
        "description": "Deep and confident",
    },
    "roger": {
        "id": "en-US-RogerNeural", "gender": "male",
        "accent": "American English", "language": "en",
        "description": "Energetic and upbeat",
    },
    "sonia": {
        "id": "en-GB-SoniaNeural", "gender": "female",
        "accent": "British English", "language": "en",
        "description": "Elegant and polished",
    },
    "libby": {
        "id": "en-GB-LibbyNeural", "gender": "female",
        "accent": "British English", "language": "en",
        "description": "Bright and cheerful",
    },
    "ryan": {
        "id": "en-GB-RyanNeural", "gender": "male",
        "accent": "British English", "language": "en",
        "description": "Articulate and composed",
    },
    "natasha": {
        "id": "en-AU-NatashaNeural", "gender": "female",
        "accent": "Australian English", "language": "en",
        "description": "Natural and approachable",
    },
    "william": {
        "id": "en-AU-WilliamNeural", "gender": "male",
        "accent": "Australian English", "language": "en",
        "description": "Relaxed and casual",
    },
    "neerja": {
        "id": "en-IN-NeerjaNeural", "gender": "female",
        "accent": "Indian English", "language": "en",
        "description": "Clear and melodic",
    },
    "prabhat": {
        "id": "en-IN-PrabhatNeural", "gender": "male",
        "accent": "Indian English", "language": "en",
        "description": "Clear and formal",
    },

    # ══ Arabic ════════════════════════════════════════════════════════════ #
    "zariyah": {
        "id": "ar-SA-ZariyahNeural", "gender": "female",
        "accent": "Arabic (Saudi)", "language": "ar",
        "description": "Clear and expressive Arabic",
    },
    "hamed": {
        "id": "ar-SA-HamedNeural", "gender": "male",
        "accent": "Arabic (Saudi)", "language": "ar",
        "description": "Natural Arabic male voice",
    },
    "salma": {
        "id": "ar-EG-SalmaNeural", "gender": "female",
        "accent": "Arabic (Egyptian)", "language": "ar",
        "description": "Warm Egyptian Arabic",
    },

    # ══ French ═══════════════════════════════════════════════════════════ #
    "denise": {
        "id": "fr-FR-DeniseNeural", "gender": "female",
        "accent": "French (France)", "language": "fr",
        "description": "Natural and elegant",
    },
    "henri": {
        "id": "fr-FR-HenriNeural", "gender": "male",
        "accent": "French (France)", "language": "fr",
        "description": "Smooth and professional",
    },
    "sylvie": {
        "id": "fr-CA-SylvieNeural", "gender": "female",
        "accent": "French (Canadian)", "language": "fr",
        "description": "Warm Canadian French",
    },

    # ══ Spanish ══════════════════════════════════════════════════════════ #
    "elvira": {
        "id": "es-ES-ElviraNeural", "gender": "female",
        "accent": "Spanish (Spain)", "language": "es",
        "description": "Expressive Castilian Spanish",
    },
    "alvaro": {
        "id": "es-ES-AlvaroNeural", "gender": "male",
        "accent": "Spanish (Spain)", "language": "es",
        "description": "Clear and natural",
    },
    "dalia": {
        "id": "es-MX-DaliaNeural", "gender": "female",
        "accent": "Spanish (Mexico)", "language": "es",
        "description": "Friendly Mexican Spanish",
    },
    "jorge": {
        "id": "es-MX-JorgeNeural", "gender": "male",
        "accent": "Spanish (Mexico)", "language": "es",
        "description": "Warm Mexican Spanish",
    },

    # ══ German ═══════════════════════════════════════════════════════════ #
    "katja": {
        "id": "de-DE-KatjaNeural", "gender": "female",
        "accent": "German (Germany)", "language": "de",
        "description": "Clear and professional",
    },
    "conrad": {
        "id": "de-DE-ConradNeural", "gender": "male",
        "accent": "German (Germany)", "language": "de",
        "description": "Deep and natural",
    },

    # ══ Hindi ════════════════════════════════════════════════════════════ #
    "swara": {
        "id": "hi-IN-SwaraNeural", "gender": "female",
        "accent": "Hindi (India)", "language": "hi",
        "description": "Natural and expressive",
    },
    "madhur": {
        "id": "hi-IN-MadhurNeural", "gender": "male",
        "accent": "Hindi (India)", "language": "hi",
        "description": "Clear and warm",
    },

    # ══ Chinese (Mandarin) ════════════════════════════════════════════════ #
    "xiaoxiao": {
        "id": "zh-CN-XiaoxiaoNeural", "gender": "female",
        "accent": "Chinese (Mainland)", "language": "zh",
        "description": "Bright and natural Mandarin",
    },
    "yunxi": {
        "id": "zh-CN-YunxiNeural", "gender": "male",
        "accent": "Chinese (Mainland)", "language": "zh",
        "description": "Young and energetic",
    },
    "hiugaai": {
        "id": "zh-HK-HiuGaaiNeural", "gender": "female",
        "accent": "Chinese (Cantonese)", "language": "zh",
        "description": "Natural Cantonese",
    },

    # ══ Japanese ═════════════════════════════════════════════════════════ #
    "nanami": {
        "id": "ja-JP-NanamiNeural", "gender": "female",
        "accent": "Japanese", "language": "ja",
        "description": "Warm and natural",
    },
    "keita": {
        "id": "ja-JP-KeitaNeural", "gender": "male",
        "accent": "Japanese", "language": "ja",
        "description": "Clear and calm",
    },

    # ══ Portuguese ═══════════════════════════════════════════════════════ #
    "francisca": {
        "id": "pt-BR-FranciscaNeural", "gender": "female",
        "accent": "Portuguese (Brazil)", "language": "pt",
        "description": "Warm and expressive",
    },
    "antonio": {
        "id": "pt-BR-AntonioNeural", "gender": "male",
        "accent": "Portuguese (Brazil)", "language": "pt",
        "description": "Natural Brazilian Portuguese",
    },

    # ══ Italian ══════════════════════════════════════════════════════════ #
    "elsa": {
        "id": "it-IT-ElsaNeural", "gender": "female",
        "accent": "Italian", "language": "it",
        "description": "Expressive and clear",
    },
    "diego": {
        "id": "it-IT-DiegoNeural", "gender": "male",
        "accent": "Italian", "language": "it",
        "description": "Natural Italian male voice",
    },

    # ══ Russian ══════════════════════════════════════════════════════════ #
    "svetlana": {
        "id": "ru-RU-SvetlanaNeural", "gender": "female",
        "accent": "Russian", "language": "ru",
        "description": "Clear and natural",
    },
    "dmitry": {
        "id": "ru-RU-DmitryNeural", "gender": "male",
        "accent": "Russian", "language": "ru",
        "description": "Deep and measured",
    },

    # ══ Korean ═══════════════════════════════════════════════════════════ #
    "sunhi": {
        "id": "ko-KR-SunHiNeural", "gender": "female",
        "accent": "Korean", "language": "ko",
        "description": "Natural and clear",
    },
    "injoon": {
        "id": "ko-KR-InJoonNeural", "gender": "male",
        "accent": "Korean", "language": "ko",
        "description": "Warm and conversational",
    },

    # ══ Turkish ══════════════════════════════════════════════════════════ #
    "emel": {
        "id": "tr-TR-EmelNeural", "gender": "female",
        "accent": "Turkish", "language": "tr",
        "description": "Clear and expressive",
    },
    "ahmet": {
        "id": "tr-TR-AhmetNeural", "gender": "male",
        "accent": "Turkish", "language": "tr",
        "description": "Natural and calm",
    },

    # ══ Urdu ═════════════════════════════════════════════════════════════ #
    "uzma": {
        "id": "ur-PK-UzmaNeural", "gender": "female",
        "accent": "Urdu (Pakistan)", "language": "ur",
        "description": "Warm and natural",
    },
    "asad": {
        "id": "ur-PK-AsadNeural", "gender": "male",
        "accent": "Urdu (Pakistan)", "language": "ur",
        "description": "Clear and natural",
    },

    # ══ Dutch ════════════════════════════════════════════════════════════ #
    "colette": {
        "id": "nl-NL-ColetteNeural", "gender": "female",
        "accent": "Dutch (Netherlands)", "language": "nl",
        "description": "Natural and expressive",
    },
    "maarten": {
        "id": "nl-NL-MaartenNeural", "gender": "male",
        "accent": "Dutch (Netherlands)", "language": "nl",
        "description": "Clear and professional",
    },
}

DEFAULT_VOICE_NAME = "aria"

# ── Default voice per detected language (for auto-switch) ─────────────── #
# Whisper ISO 639-1 code → voice name from VOICE_CATALOG

LANGUAGE_TO_VOICE: dict[str, str] = {
    "en": "aria",
    "ar": "zariyah",
    "fr": "denise",
    "es": "elvira",
    "de": "katja",
    "hi": "swara",
    "zh": "xiaoxiao",
    "ja": "nanami",
    "pt": "francisca",
    "it": "elsa",
    "ru": "svetlana",
    "ko": "sunhi",
    "tr": "emel",
    "ur": "uzma",
    "nl": "colette",
}

SAMPLE_PHRASE = (
    "Hello! I'm your voice assistant. I can help you with tasks, "
    "answer questions, and control your computer."
)

# ── Lookup helpers ─────────────────────────────────────────────────────── #

def resolve_voice(query: str) -> tuple[str, dict] | tuple[None, None]:
    """
    Find a voice by:
      • exact name            ("sonia")
      • partial name          ("son")
      • edge-tts ID           ("en-GB-SoniaNeural")
      • gender + accent/lang  ("british female", "arabic male", "french")
      • language code alone   ("fr", "ar")

    Returns (name, info) or (None, None).
    """
    q = query.lower().strip()

    # 1. Exact name
    if q in VOICE_CATALOG:
        return q, VOICE_CATALOG[q]

    # 2. Partial name
    for name, info in VOICE_CATALOG.items():
        if q in name:
            return name, info

    # 3. Voice ID
    for name, info in VOICE_CATALOG.items():
        if q in info["id"].lower():
            return name, info

    # 4. Language code → default voice for that language
    if q in LANGUAGE_TO_VOICE:
        target = LANGUAGE_TO_VOICE[q]
        return target, VOICE_CATALOG[target]

    # 5. Language name keyword  ("arabic", "french", "hindi" …)
    lang_keyword_map = {
        "arabic": "ar", "french": "fr", "spanish": "es",
        "german": "de", "hindi": "hi", "chinese": "zh",
        "mandarin": "zh", "cantonese": "zh",
        "japanese": "ja", "portuguese": "pt",
        "italian": "it", "russian": "ru",
        "korean": "ko", "turkish": "tr",
        "urdu": "ur", "dutch": "nl",
        "english": "en", "british": "en", "american": "en",
        "australian": "en", "indian": "en",
    }

    # 6. Gender + language/accent keywords in any order
    words    = set(q.split())
    want_gen = None
    want_lang: str | None = None

    gender_map  = {"female": "female", "woman": "female", "girl": "female",
                   "male": "male", "man": "male", "boy": "male"}
    accent_map  = {"british": "British", "american": "American", "uk": "British",
                   "us": "American", "australian": "Australian", "au": "Australian",
                   "indian": "Indian", "saudi": "Saudi", "egyptian": "Egyptian",
                   "mexican": "Mexico", "canadian": "Canadian",
                   "brazil": "Brazil", "brazilian": "Brazil"}

    for w in words:
        if w in gender_map:
            want_gen = gender_map[w]
        if w in lang_keyword_map:
            want_lang = lang_keyword_map[w]
        if w in accent_map:
            # treat accent as a text filter on the accent field
            for name, info in VOICE_CATALOG.items():
                if accent_map[w].lower() in info["accent"].lower():
                    gender_ok = want_gen is None or info["gender"] == want_gen
                    if gender_ok:
                        return name, info

    if want_lang:
        target = LANGUAGE_TO_VOICE.get(want_lang)
        if target:
            info = VOICE_CATALOG[target]
            if want_gen is None or info["gender"] == want_gen:
                return target, info
            # find the other gender for that language
            for name, vi in VOICE_CATALOG.items():
                if vi["language"] == want_lang and vi["gender"] == want_gen:
                    return name, vi

    if want_gen:
        for name, info in VOICE_CATALOG.items():
            if info["gender"] == want_gen:
                return name, info

    return None, None


def catalog_table(language_filter: str | None = None) -> str:
    """Formatted table of voices, optionally filtered by language code."""
    lines = [
        f"  {'#':<4} {'Name':<13} {'Gender':<8} {'Accent/Language':<25} Description",
        "  " + "─" * 72,
    ]
    i = 0
    for name, info in VOICE_CATALOG.items():
        if language_filter and info["language"] != language_filter:
            continue
        i += 1
        lines.append(
            f"  {i:<4} {name:<13} {info['gender']:<8} "
            f"{info['accent']:<25} {info['description']}"
        )
    return "\n".join(lines)


def list_languages_table() -> str:
    """Formatted table of all supported languages."""
    lines = [
        f"  {'Code':<6} {'Language':<25} Default Voice",
        "  " + "─" * 55,
    ]
    for code, label in LANGUAGE_NAMES.items():
        default = LANGUAGE_TO_VOICE.get(code, "—")
        lines.append(f"  {code:<6} {label:<25} {default}")
    return "\n".join(lines)
