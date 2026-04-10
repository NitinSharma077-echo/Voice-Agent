# ─────────────────────────────────────────────
#  Voice Agent — Speech-to-Text (faster-whisper)
#
#  Language handling:
#  • config.LANGUAGE == "auto"  → Whisper detects language per utterance
#  • config.LANGUAGE == "en"    → force English (faster, more accurate for EN)
#  • any other ISO 639-1 code   → force that language
#
#  After transcription, self.last_language holds the ISO code Whisper used.
# ─────────────────────────────────────────────
import threading
import time

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

import config


class SpeechToText:
    def __init__(self):
        print("[STT] Loading Whisper model …", end=" ", flush=True)
        self.model = WhisperModel(
            config.WHISPER_MODEL,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE,
        )
        print("ready.")
        self._lock          = threading.Lock()
        self.last_language  = "en"   # updated after every transcription
        self.last_lang_prob = 1.0    # confidence of detected language

    # ── Recording ─────────────────────────────────────────────────────── #

    def record_audio(self, stop_event: threading.Event | None = None) -> np.ndarray | None:
        """
        Stream mic audio until:
          • stop_event is set (push-to-talk released), OR
          • silence detected for SILENCE_DURATION seconds after speech, OR
          • MAX_RECORD_SECONDS reached.
        """
        chunk_size   = int(config.SAMPLE_RATE * config.CHUNK_SECONDS)
        max_chunks   = int(config.MAX_RECORD_SECONDS / config.CHUNK_SECONDS)
        silence_need = int(config.SILENCE_DURATION  / config.CHUNK_SECONDS)

        frames: list[np.ndarray] = []
        silence_count  = 0
        speech_started = False

        def callback(indata, _frames, _time, _status):
            frames.append(indata.copy())

        with sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=config.CHANNELS,
            dtype="float32",
            blocksize=chunk_size,
            callback=callback,
        ):
            print("[STT] Recording …", flush=True)
            for _ in range(max_chunks):
                time.sleep(config.CHUNK_SECONDS)

                if stop_event and stop_event.is_set():
                    break

                if frames:
                    rms = float(np.sqrt(np.mean(frames[-1] ** 2)))
                    if rms > config.SILENCE_THRESHOLD:
                        speech_started = True
                        silence_count  = 0
                    elif speech_started:
                        silence_count += 1
                        if silence_count >= silence_need:
                            break

        if not frames:
            return None
        return np.concatenate(frames, axis=0).flatten()

    # ── Transcription ──────────────────────────────────────────────────── #

    def transcribe(self, audio: np.ndarray | None) -> str:
        """
        Transcribe audio → text.

        The language to use is resolved in priority order:
          1. mem.profile["preferred_language"] if set by user command
          2. config.LANGUAGE
          3. "auto" (Whisper detects per utterance)

        Sets self.last_language and self.last_lang_prob after each call.
        """
        if audio is None or len(audio) < config.SAMPLE_RATE * 0.3:
            return ""

        # ── Resolve language parameter ──────────────────────────────────
        lang_param: str | None = None   # None = auto-detect

        try:
            from memory import mem
            pref = mem.profile.get("preferred_language", "auto")
        except Exception:
            pref = config.LANGUAGE

        if pref and pref != "auto":
            lang_param = pref
        elif config.LANGUAGE != "auto":
            lang_param = config.LANGUAGE
        # else: lang_param stays None → Whisper auto-detects

        with self._lock:
            segments, info = self.model.transcribe(
                audio,
                language=lang_param,
                beam_size=5,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 500},
            )
            text = " ".join(seg.text for seg in segments).strip()

        # Store detected language (Whisper returns the code it used / detected)
        self.last_language  = info.language
        self.last_lang_prob = round(info.language_probability, 2)

        if lang_param is None:
            print(f"[STT] Detected language: {self.last_language} "
                  f"(confidence {self.last_lang_prob:.0%})")

        return text

    # ── Convenience ────────────────────────────────────────────────────── #

    def listen_and_transcribe(self, stop_event: threading.Event | None = None) -> str:
        audio = self.record_audio(stop_event=stop_event)
        return self.transcribe(audio)
