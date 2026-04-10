# ─────────────────────────────────────────────
#  Voice Agent — Text-to-Speech
#
#  Primary  : edge-tts (Microsoft neural voices, internet required)
#  Fallback : pyttsx3  (fully offline, SAPI voices)
#
#  Voice switching is live — call tts.set_voice("ryan") at any time.
#  The chosen voice persists to memory/user_profile.json.
# ─────────────────────────────────────────────
import asyncio
import os
import re
import tempfile

import config
from voices import (
    VOICE_CATALOG,
    LANGUAGE_TO_VOICE,
    LANGUAGE_NAMES,
    DEFAULT_VOICE_NAME,
    SAMPLE_PHRASE,
    resolve_voice,
    catalog_table,
)

# ── Module-level singleton so tools can reach TTS without circular imports ─ #
_instance: "TextToSpeech | None" = None

def get_tts() -> "TextToSpeech | None":
    """Return the active TextToSpeech instance (set on first __init__)."""
    return _instance


# ── Text cleaning ─────────────────────────────────────────────────────── #

def _clean(text: str) -> str:
    """Strip markdown / symbols that sound bad when spoken."""
    text = re.sub(r"#{1,6}\s+", "", text)
    text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)
    text = re.sub(r"```[\s\S]*?```", "code block", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"https?://\S+", "link", text)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ══════════════════════════════════════════════════════════════════════ #
#  TextToSpeech                                                           #
# ══════════════════════════════════════════════════════════════════════ #

class TextToSpeech:
    def __init__(self):
        global _instance
        _instance = self   # register singleton

        # ── Restore last used voice from memory ────────────────────────── #
        saved_name = None
        try:
            from memory import mem
            saved_name = mem.profile.get("preferred_voice")
        except Exception:
            pass

        self._set_voice_internal(saved_name or DEFAULT_VOICE_NAME)

        # ── Audio player ───────────────────────────────────────────────── #
        self._pygame = None
        try:
            import pygame
            pygame.mixer.init()
            self._pygame = pygame
        except Exception as e:
            print(f"[TTS] pygame init warning: {e}")

        # ── Offline engine (pyttsx3) ───────────────────────────────────── #
        self._pyttsx3_engine = None
        if config.USE_OFFLINE_TTS:
            self._pyttsx3_engine = self._make_pyttsx3()

        # Restore preferred language hint (used by auto-switch)
        try:
            from memory import mem
            lang = mem.profile.get("preferred_language", "auto")
            if lang and lang != "auto":
                print(f"[TTS] Preferred language: {lang}")
        except Exception:
            pass

        print(f"[TTS] Active voice: {self.voice_name}  ({self.voice_id})")

    # ── Internal helpers ───────────────────────────────────────────────── #

    def _set_voice_internal(self, name: str):
        """Update self._voice fields without persisting to memory."""
        name = name.lower().strip()
        if name in VOICE_CATALOG:
            self.voice_name = name
            self.voice_id   = VOICE_CATALOG[name]["id"]
        else:
            # try partial / keyword resolve
            found_name, found_info = resolve_voice(name)
            if found_name:
                self.voice_name = found_name
                self.voice_id   = found_info["id"]
            else:
                # fall back to default
                self.voice_name = DEFAULT_VOICE_NAME
                self.voice_id   = VOICE_CATALOG[DEFAULT_VOICE_NAME]["id"]

    @staticmethod
    def _make_pyttsx3():
        try:
            import pyttsx3
            eng = pyttsx3.init()
            eng.setProperty("rate", 175)
            for v in eng.getProperty("voices"):
                if "zira" in v.name.lower() or "female" in v.name.lower():
                    eng.setProperty("voice", v.id)
                    break
            return eng
        except Exception as e:
            print(f"[TTS] pyttsx3 init failed: {e}")
            return None

    # ── edge-tts (async) ───────────────────────────────────────────────── #

    async def _edge_speak_async(self, text: str, voice_id: str):
        import edge_tts

        communicate = edge_tts.Communicate(
            text,
            voice=voice_id,
            rate=config.TTS_RATE,
            pitch=config.TTS_PITCH,
        )

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            tmp = f.name

        try:
            await communicate.save(tmp)
            self._play_file(tmp)
        finally:
            try:
                os.unlink(tmp)
            except OSError:
                pass

    def _play_file(self, path: str):
        if self._pygame:
            pg = self._pygame
            pg.mixer.music.load(path)
            pg.mixer.music.play()
            while pg.mixer.music.get_busy():
                pg.time.Clock().tick(10)
            pg.mixer.music.unload()
        else:
            import time
            os.startfile(path)
            time.sleep(5)

    def _speak_edge(self, text: str, voice_id: str):
        """Blocking wrapper around the async edge-tts call."""
        asyncio.run(self._edge_speak_async(text, voice_id))

    def _speak_pyttsx3(self, text: str):
        if self._pyttsx3_engine:
            self._pyttsx3_engine.say(text)
            self._pyttsx3_engine.runAndWait()
        else:
            eng = self._make_pyttsx3()
            if eng:
                eng.say(text)
                eng.runAndWait()

    # ── Public API ─────────────────────────────────────────────────────── #

    def speak(self, text: str, voice_id: str | None = None):
        """
        Speak text.  Pass voice_id to use a specific voice for this
        utterance only (used by preview_voice).
        """
        if not text:
            return

        text = _clean(text)
        print(f"[Agent] {text}")

        vid = voice_id or self.voice_id

        if config.USE_OFFLINE_TTS:
            self._speak_pyttsx3(text)
            return

        try:
            self._speak_edge(text, vid)
        except Exception as e:
            print(f"[TTS] edge-tts failed ({e}), falling back to pyttsx3")
            self._speak_pyttsx3(text)

    def stop(self):
        """Interrupt playback immediately."""
        if self._pygame and self._pygame.mixer.music.get_busy():
            self._pygame.mixer.music.stop()

    def set_voice(self, query: str) -> str:
        """
        Switch to a new voice by name, partial name, ID, or
        descriptive keywords like 'british male'.

        Persists the choice to memory/user_profile.json.
        Returns a human-readable confirmation string.
        """
        found_name, found_info = resolve_voice(query)

        if not found_name:
            # List valid names in the error message
            options = ", ".join(VOICE_CATALOG)
            return f"Voice '{query}' not found. Available: {options}."

        self.voice_name = found_name
        self.voice_id   = found_info["id"]

        # Persist to memory profile
        try:
            from memory import mem
            mem.profile["preferred_voice"] = found_name
            mem._save_json(mem.PROFILE_PATH, mem.profile)
        except Exception:
            pass

        return (
            f"Voice changed to {found_name} — "
            f"{found_info['gender']} {found_info['accent']} voice. "
            f"{found_info['description']}."
        )

    def preview_voice(self, query: str) -> str:
        """
        Speak a short sample phrase in the requested voice WITHOUT
        changing the active voice.
        """
        found_name, found_info = resolve_voice(query)

        if not found_name:
            options = ", ".join(VOICE_CATALOG)
            return f"Voice '{query}' not found. Options: {options}."

        print(f"[TTS] Previewing '{found_name}' ({found_info['id']})")
        self.speak(
            f"Hi, I'm {found_name.title()}. {found_info['description']}.",
            voice_id=found_info["id"],
        )
        return f"That was the {found_name} voice."

    def list_voices(self, language: str | None = None) -> str:
        """Return a formatted table of available voices, grouped by language."""
        current_lang = VOICE_CATALOG.get(self.voice_name, {}).get("language", "en")
        filter_lang  = language or current_lang

        lines = [
            f"Voices for language: {LANGUAGE_NAMES.get(filter_lang, filter_lang)}",
            f"(Current voice: {self.voice_name})",
            "",
        ]
        lines.append(catalog_table(language_filter=filter_lang))
        lines += [
            "",
            f"  {len(LANGUAGE_NAMES)} languages available — say 'list languages' to see all.",
            "  Say 'change voice to ryan', 'preview sonia', or 'show arabic voices'.",
        ]
        return "\n".join(lines)

    def list_all_voices(self) -> str:
        """Return all voices across all languages."""
        lines = [f"All {len(VOICE_CATALOG)} voices  (current: {self.voice_name}):", ""]
        lines.append(catalog_table())
        return "\n".join(lines)

    def auto_switch_for_language(self, lang_code: str):
        """
        Called after each transcription with the detected language.
        Switches to the default voice for that language if AUTO_SWITCH_VOICE
        is enabled AND the current voice speaks a different language.
        """
        if not config.AUTO_SWITCH_VOICE:
            return

        current_lang = VOICE_CATALOG.get(self.voice_name, {}).get("language", "en")
        if lang_code == current_lang:
            return   # already the right language

        target_name = LANGUAGE_TO_VOICE.get(lang_code)
        if target_name and target_name != self.voice_name:
            print(f"[TTS] Auto-switching voice: {self.voice_name} → {target_name} "
                  f"(detected language: {lang_code})")
            self._set_voice_internal(target_name)
            # also persist so next session starts with the right voice
            try:
                from memory import mem
                mem.profile["preferred_voice"]    = self.voice_name
                mem.profile["preferred_language"] = lang_code
                mem._save_json(mem.PROFILE_PATH, mem.profile)
            except Exception:
                pass
