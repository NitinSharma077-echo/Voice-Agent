# ─────────────────────────────────────────────
#  Voice Agent — Main Entry Point
#
#  Modes
#  ─────
#  Push-to-talk : hold F9 → speak → release F9
#  Text mode    : run with  --text  flag
# ─────────────────────────────────────────────
import argparse
import sys
import threading
import time

import keyboard   # pip install keyboard  (run as admin on Windows if needed)

import config
from agent  import OllamaAgent
from stt    import SpeechToText
from tts    import TextToSpeech
from voices import VOICE_CATALOG, catalog_table


# ══════════════════════════════════════════════════════════════════════ #
#  Banner                                                                #
# ══════════════════════════════════════════════════════════════════════ #

BANNER = r"""
  __   __    _              _                    _
  \ \ / /__ (_) ___ ___   /_\  __ _ ___ _ __   | |_
   \ V / _ \| |/ __/ _ \ / _ \/ _` / _ \ '_ \  | __|
    \_/\___/|_|\___\___//_/ \_\__, \___/ | | |  |__|
                               |___/     |_| |
       Powered by Ollama · Qwen · Whisper · edge-tts
"""


# ══════════════════════════════════════════════════════════════════════ #
#  Voice selection menu                                                   #
# ══════════════════════════════════════════════════════════════════════ #

def voice_selection_menu(tts: TextToSpeech):
    """
    Interactive terminal menu shown when --select-voice is passed.
    The user can type a number, a voice name, or 'p <name>' to hear a preview.
    """
    voice_list = list(VOICE_CATALOG.items())

    print("\n" + "═" * 66)
    print("  VOICE SELECTION")
    print("═" * 66)
    print(catalog_table())
    print()
    print(f"  Current voice: {tts.voice_name}")
    print()
    print("  Commands:")
    print("    <number>  or  <name>  — select voice")
    print("    p <number/name>       — preview voice (hear a sample)")
    print("    Enter                 — keep current voice")
    print("═" * 66)

    while True:
        try:
            raw = input("\n  Your choice > ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not raw:
            print(f"  Keeping current voice: {tts.voice_name}")
            break

        # Preview command: "p 3"  or  "p ryan"
        if raw.lower().startswith("p "):
            target = raw[2:].strip()
            try:
                idx = int(target) - 1
                if 0 <= idx < len(voice_list):
                    target = voice_list[idx][0]
            except ValueError:
                pass
            print(f"  Previewing '{target}' …")
            msg = tts.preview_voice(target)
            print(f"  {msg}")
            continue

        # Select by number
        try:
            idx = int(raw) - 1
            if 0 <= idx < len(voice_list):
                name = voice_list[idx][0]
                result = tts.set_voice(name)
                print(f"\n  {result}")
                break
            else:
                print(f"  Number out of range (1–{len(voice_list)}).")
                continue
        except ValueError:
            pass

        # Select by name / keyword
        result = tts.set_voice(raw)
        if "not found" in result.lower():
            print(f"  {result}")
        else:
            print(f"\n  {result}")
            break

    print()


# ══════════════════════════════════════════════════════════════════════ #
#  Push-to-talk voice loop                                               #
# ══════════════════════════════════════════════════════════════════════ #

def run_voice_mode(stt: SpeechToText, tts: TextToSpeech, agent: OllamaAgent):
    print(f"\n  Push-to-talk: hold  [{config.ACTIVATION_KEY.upper()}]  to speak, release to process.")
    print("  Say 'clear history' to reset memory.")
    print("  Press  Ctrl+C  to quit.\n")

    is_busy  = False
    stop_evt = threading.Event()

    def on_press(e):
        nonlocal is_busy
        if is_busy:
            return
        is_busy = True
        stop_evt.clear()
        threading.Thread(target=_record_and_respond, daemon=True).start()

    def on_release(e):
        stop_evt.set()   # signal recorder to stop

    def _record_and_respond():
        nonlocal is_busy
        try:
            tts.stop()
            text = stt.listen_and_transcribe(stop_event=stop_evt)

            if not text:
                print("[Main] No speech detected — try again.")
                return

            # Auto-switch TTS voice when a new language is detected
            tts.auto_switch_for_language(stt.last_language)

            print(f"\nYou  : {text}")

            # Built-in commands
            if any(kw in text.lower() for kw in ("clear history", "reset memory", "forget everything")):
                agent.clear_history()
                tts.speak("Memory cleared. Starting fresh.")
                return

            if any(kw in text.lower() for kw in ("goodbye", "quit", "exit", "shut down agent")):
                tts.speak("Goodbye! I'll remember our conversation.")
                agent.end_session()
                time.sleep(2)
                sys.exit(0)

            reply = agent.process(text)
            tts.speak(reply)

        except Exception as exc:
            print(f"[Main] Error: {exc}")
        finally:
            is_busy = False

    keyboard.on_press_key(config.ACTIVATION_KEY,   on_press)
    keyboard.on_release_key(config.ACTIVATION_KEY, on_release)

    try:
        while True:
            time.sleep(0.05)
    except KeyboardInterrupt:
        print("\n[Main] Shutting down …")
        tts.speak("Goodbye! I'll remember our conversation.")
        agent.end_session()
        sys.exit(0)


# ══════════════════════════════════════════════════════════════════════ #
#  Text-only loop (no microphone needed)                                 #
# ══════════════════════════════════════════════════════════════════════ #

def run_text_mode(tts: TextToSpeech, agent: OllamaAgent):
    print("\n  Text mode active.  Type your command, or 'exit' to quit.\n")
    while True:
        try:
            text = input("You  : ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not text:
            continue

        if text.lower() in ("exit", "quit", "bye", "goodbye"):
            tts.speak("Goodbye! I'll remember our conversation.")
            agent.end_session()
            break

        if any(kw in text.lower() for kw in ("clear history", "reset memory")):
            agent.clear_history()
            tts.speak("Memory cleared.")
            continue

        reply = agent.process(text)
        tts.speak(reply)


# ══════════════════════════════════════════════════════════════════════ #
#  Entry point                                                           #
# ══════════════════════════════════════════════════════════════════════ #

def main():
    parser = argparse.ArgumentParser(description="Voice Agent powered by Ollama Qwen")
    parser.add_argument("--text",         action="store_true", help="Run in text-input mode (no mic)")
    parser.add_argument("--select-voice", action="store_true", help="Show voice selection menu at startup")
    args = parser.parse_args()

    print(BANNER)

    print("Initialising …")
    tts   = TextToSpeech()        # init first (also registers the TTS singleton)
    agent = OllamaAgent()

    # ── Optional voice selection menu ──────────────────────────────────── #
    if args.select_voice:
        voice_selection_menu(tts)

    if args.text:
        tts.speak("Text mode ready. Type your command.")
        run_text_mode(tts, agent)
    else:
        stt = SpeechToText()      # load Whisper (slow first time)
        tts.speak(
            f"Hello! I'm your voice assistant. "
            f"Hold {config.ACTIVATION_KEY.upper()} to talk to me."
        )
        run_voice_mode(stt, tts, agent)


if __name__ == "__main__":
    main()
