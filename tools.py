# ─────────────────────────────────────────────
#  Voice Agent — System Tools
#  Each function is callable by the Qwen agent.
# ─────────────────────────────────────────────
import json
import os
import platform
import subprocess
import webbrowser
from datetime import datetime

import psutil
import pyautogui
import pyperclip

pyautogui.FAILSAFE = True   # move mouse to corner to abort automation


# ══════════════════════════════════════════════════════════════════════ #
#  Tool implementations                                                  #
# ══════════════════════════════════════════════════════════════════════ #

def get_current_time() -> str:
    """Return the current date and time as a human-readable string."""
    return datetime.now().strftime("%A, %B %d, %Y — %I:%M:%S %p")


def open_application(app_name: str) -> str:
    """Open a Windows application by common name."""
    mapping = {
        "notepad":               "notepad.exe",
        "calculator":            "calc.exe",
        "paint":                 "mspaint.exe",
        "file explorer":         "explorer.exe",
        "explorer":              "explorer.exe",
        "task manager":          "taskmgr.exe",
        "cmd":                   "cmd.exe",
        "command prompt":        "cmd.exe",
        "powershell":            "powershell.exe",
        "word":                  "WINWORD.EXE",
        "excel":                 "EXCEL.EXE",
        "powerpoint":            "POWERPNT.EXE",
        "chrome":                "chrome.exe",
        "firefox":               "firefox.exe",
        "edge":                  "msedge.exe",
        "spotify":               "spotify.exe",
        "discord":               "discord.exe",
        "vscode":                "code.exe",
        "vs code":               "code.exe",
        "visual studio code":    "code.exe",
        "snipping tool":         "SnippingTool.exe",
        "settings":              "ms-settings:",
        "control panel":         "control",
    }
    exe = mapping.get(app_name.lower().strip(), app_name)
    try:
        subprocess.Popen(exe, shell=True)
        return f"Opening {app_name}."
    except Exception as e:
        return f"Could not open {app_name}: {e}"


def search_web(query: str) -> str:
    """Open the default browser and search Google for the query."""
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching the web for: {query}"


def type_text(text: str) -> str:
    """Type text at the current cursor position."""
    pyautogui.write(text, interval=0.02)
    return f"Typed: {text}"


def press_key(key: str) -> str:
    """Press a key or key combination, e.g. 'enter', 'ctrl+c', 'alt+tab'."""
    parts = [k.strip() for k in key.split("+")]
    try:
        if len(parts) == 1:
            pyautogui.press(parts[0])
        else:
            pyautogui.hotkey(*parts)
        return f"Pressed: {key}"
    except Exception as e:
        return f"Key press failed: {e}"


def take_screenshot(filename: str = "") -> str:
    """Capture the screen and save the image to the Desktop."""
    if not filename:
        filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    path = os.path.join(desktop, filename)
    pyautogui.screenshot().save(path)
    return f"Screenshot saved to {path}"


def get_system_info() -> str:
    """Return CPU, RAM, and disk usage."""
    cpu  = psutil.cpu_percent(interval=1)
    ram  = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    info = {
        "CPU usage":  f"{cpu}%",
        "RAM":        f"{ram.percent}% ({ram.used/1e9:.1f} GB / {ram.total/1e9:.1f} GB)",
        "Disk (C:)":  f"{disk.percent}% ({disk.used/1e9:.1f} GB / {disk.total/1e9:.1f} GB)",
        "OS":         platform.system() + " " + platform.release(),
        "CPU cores":  psutil.cpu_count(logical=True),
    }
    return json.dumps(info, indent=2)


def list_directory(path: str = "") -> str:
    """List up to 25 items in a directory (default: home folder)."""
    target = path.strip() or os.path.expanduser("~")
    try:
        items = os.listdir(target)
        rows  = []
        for item in items[:25]:
            tag  = "[DIR] " if os.path.isdir(os.path.join(target, item)) else "[FILE]"
            rows.append(f"{tag} {item}")
        result = f"Contents of {target}:\n" + "\n".join(rows)
        if len(items) > 25:
            result += f"\n… and {len(items)-25} more"
        return result
    except Exception as e:
        return f"Error listing directory: {e}"


def read_file(path: str) -> str:
    """Read and return up to 4 000 characters of a text file."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read(4000)
        if os.path.getsize(path) > 4000:
            content += "\n… (truncated)"
        return content
    except Exception as e:
        return f"Error reading file: {e}"


def create_file(path: str, content: str = "") -> str:
    """Create a new file (and any missing parent directories) with optional content."""
    try:
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File created: {path}"
    except Exception as e:
        return f"Error creating file: {e}"


def run_command(command: str) -> str:
    """Execute a shell command and return its stdout/stderr (max 2 000 chars)."""
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        output = (result.stdout or "") + (result.stderr or "")
        return output[:2000].strip() or "Command ran with no output."
    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds."
    except Exception as e:
        return f"Error: {e}"


def set_volume(level: int) -> str:
    """Set Windows master volume (0–100)."""
    level = max(0, min(100, int(level)))
    try:
        from ctypes import POINTER, cast
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        dev = AudioUtilities.GetSpeakers()
        iface = dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        vol = cast(iface, POINTER(IAudioEndpointVolume))
        vol.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"Volume set to {level}%."
    except ImportError:
        # Fallback: PowerShell
        ps = (
            f"$obj = New-Object -ComObject WScript.Shell; "
            f"1..50 | % {{$obj.SendKeys([char]174)}}; "  # mute first
        )
        # simpler fallback via nircmd
        subprocess.run(f'nircmd.exe setsysvolume {int(level*655.35)}', shell=True)
        return f"Volume set to {level}% (via nircmd)."
    except Exception as e:
        return f"Volume error: {e}"


def get_clipboard() -> str:
    """Return the current clipboard text."""
    try:
        return pyperclip.paste() or "(clipboard is empty)"
    except Exception as e:
        return f"Clipboard error: {e}"


def set_clipboard(text: str) -> str:
    """Copy text to the clipboard."""
    try:
        pyperclip.copy(text)
        return "Text copied to clipboard."
    except Exception as e:
        return f"Clipboard error: {e}"


def open_file(path: str) -> str:
    """Open a file or folder with its default application."""
    try:
        os.startfile(path)
        return f"Opened: {path}"
    except Exception as e:
        return f"Error opening file: {e}"


def close_window() -> str:
    """Close the currently focused window (Alt+F4)."""
    pyautogui.hotkey("alt", "f4")
    return "Closed the active window."


def minimize_window() -> str:
    """Minimize the current window."""
    pyautogui.hotkey("win", "down")
    return "Window minimized."


def maximize_window() -> str:
    """Maximize / restore the current window."""
    pyautogui.hotkey("win", "up")
    return "Window maximized."


def get_running_processes() -> str:
    """List top processes sorted by CPU usage."""
    procs = []
    for p in psutil.process_iter(["name", "pid", "cpu_percent", "memory_percent"]):
        try:
            if p.info["cpu_percent"] > 0.1:
                procs.append(
                    f"{p.info['name']} (PID {p.info['pid']}, "
                    f"CPU {p.info['cpu_percent']:.1f}%, "
                    f"MEM {p.info['memory_percent']:.1f}%)"
                )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs.sort(key=lambda s: float(s.split("CPU ")[1].split("%")[0]), reverse=True)
    return "Running processes:\n" + "\n".join(procs[:15])


def kill_process(process_name: str) -> str:
    """Kill all processes whose name contains the given string."""
    killed = []
    for p in psutil.process_iter(["name", "pid"]):
        try:
            if process_name.lower() in p.info["name"].lower():
                p.kill()
                killed.append(p.info["name"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return f"Killed: {', '.join(killed)}" if killed else f"No process found: {process_name}"


def shutdown_system(action: str = "shutdown") -> str:
    """
    Perform a power action.
    action: 'shutdown' | 'restart' | 'sleep' | 'lock'
    """
    cmds = {
        "shutdown": "shutdown /s /t 30",
        "restart":  "shutdown /r /t 30",
        "sleep":    "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
        "lock":     "rundll32.exe user32.dll,LockWorkStation",
    }
    cmd = cmds.get(action.lower(), "shutdown /s /t 30")
    subprocess.Popen(cmd, shell=True)
    suffix = " in 30 seconds. Run 'shutdown /a' in cmd to cancel." if action in ("shutdown","restart") else "."
    return f"System will {action}{suffix}"


def scroll_screen(direction: str, amount: int = 3) -> str:
    """Scroll the screen up or down by `amount` clicks."""
    delta = amount if direction.lower() == "up" else -amount
    pyautogui.scroll(delta)
    return f"Scrolled {direction}."


# ── Memory tools (use global `mem` singleton from memory.py) ─────────── #

def remember_fact(fact: str) -> str:
    """
    Store a fact about the user in long-term memory so it persists
    across sessions. E.g. 'user is a software developer'.
    """
    from memory import mem   # import here to avoid circular import at module level
    return mem.add_fact(fact, source="user")


def list_memories() -> str:
    """Return all facts the agent has stored about the user."""
    from memory import mem
    facts = mem.list_facts()
    profile = mem.profile

    lines = [f"Name: {profile.get('name') or 'unknown'}",
             f"Style: {profile.get('style', 'neutral')}",
             f"Sessions: {profile.get('total_sessions', 0)}",
             f"Total interactions: {profile.get('total_interactions', 0)}",
             ""]
    if facts:
        lines.append("Stored memories:")
        lines.extend(f"  • {f}" for f in facts)
    else:
        lines.append("No specific memories stored yet.")
    if profile.get("preferences"):
        lines.append("\nPreferences: " + "; ".join(profile["preferences"]))
    return "\n".join(lines)


def forget_memory(keyword: str) -> str:
    """
    Remove stored memories that match a keyword.
    E.g. 'forget_memory(\"developer\")' removes any fact containing 'developer'.
    """
    from memory import mem
    return mem.remove_fact(keyword)


# ── Voice tools (use global TTS singleton from tts.py) ───────────────── #

def list_voices() -> str:
    """Return a formatted table of all available voices."""
    from tts import get_tts
    t = get_tts()
    if t is None:
        return "TTS not initialized."
    return t.list_voices()


def set_voice(voice_name: str) -> str:
    """
    Switch the agent's speaking voice.
    Accepts a friendly name (e.g. 'ryan'), partial name, edge-tts voice ID,
    or descriptive keywords like 'british female' or 'australian male'.
    The choice is saved and restored on the next session.
    """
    from tts import get_tts
    t = get_tts()
    if t is None:
        return "TTS not initialized."
    result = t.set_voice(voice_name)
    return result


def preview_voice(voice_name: str) -> str:
    """
    Speak a short sample phrase in the requested voice WITHOUT
    changing the current active voice, so the user can compare.
    """
    from tts import get_tts
    t = get_tts()
    if t is None:
        return "TTS not initialized."
    return t.preview_voice(voice_name)


# ── Language tools ────────────────────────────────────────────────────── #

def list_languages() -> str:
    """Show all supported languages and their default voices."""
    from voices import list_languages_table, LANGUAGE_NAMES, VOICE_CATALOG
    from tts import get_tts
    t   = get_tts()
    cur = "en"
    if t:
        cur = VOICE_CATALOG.get(t.voice_name, {}).get("language", "en")
    return "\n".join([
        f"Supported languages ({len(LANGUAGE_NAMES)})  — current: {LANGUAGE_NAMES.get(cur, cur)}",
        "",
        list_languages_table(),
        "",
        "Say 'speak in French', 'switch to Arabic', or 'show French voices'.",
    ])


def set_language(language: str) -> str:
    """
    Set the preferred spoken/output language.
    Accepts language name ('French', 'Arabic') or ISO 639-1 code ('fr', 'ar').
    Automatically switches to the default voice for that language and persists across sessions.
    """
    from voices import LANGUAGE_TO_VOICE, LANGUAGE_NAMES
    from memory import mem
    from tts import get_tts

    _lang_map = {
        "english": "en", "arabic": "ar", "french": "fr", "spanish": "es",
        "german": "de",  "hindi": "hi",  "chinese": "zh", "mandarin": "zh",
        "japanese": "ja","portuguese": "pt","italian": "it","russian": "ru",
        "korean": "ko",  "turkish": "tr", "urdu": "ur",    "dutch": "nl",
        "auto": "auto",
    }
    q    = language.lower().strip()
    code = _lang_map.get(q, q)

    if code != "auto" and code not in LANGUAGE_TO_VOICE:
        return (f"Language '{language}' not recognized. "
                f"Say 'list languages' to see options.")

    mem.profile["preferred_language"] = code
    mem._save_json(mem.PROFILE_PATH, mem.profile)

    t = get_tts()
    voice_msg = ""
    if t and code != "auto":
        target = LANGUAGE_TO_VOICE.get(code)
        if target:
            voice_msg = " " + t.set_voice(target)

    label = LANGUAGE_NAMES.get(code, code) if code != "auto" else "auto-detect"
    return f"Language set to {label}.{voice_msg}"


def show_voices_for_language(language: str) -> str:
    """Show all available voices for a specific language."""
    from voices import LANGUAGE_NAMES, catalog_table
    _lang_map = {
        "english": "en", "arabic": "ar", "french": "fr", "spanish": "es",
        "german": "de",  "hindi": "hi",  "chinese": "zh", "mandarin": "zh",
        "japanese": "ja","portuguese": "pt","italian": "it","russian": "ru",
        "korean": "ko",  "turkish": "tr", "urdu": "ur",    "dutch": "nl",
    }
    q    = language.lower().strip()
    code = _lang_map.get(q, q)
    label = LANGUAGE_NAMES.get(code, language)
    table = catalog_table(language_filter=code)
    return f"Voices for {label}:\n\n{table}"


# ══════════════════════════════════════════════════════════════════════ #
#  Ollama tool schema + dispatch table                                   #
# ══════════════════════════════════════════════════════════════════════ #

TOOLS = [
    {"type": "function", "function": {
        "name": "get_current_time",
        "description": "Get the current date and time.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "open_application",
        "description": "Open a Windows application by name.",
        "parameters": {"type": "object", "required": ["app_name"], "properties": {
            "app_name": {"type": "string", "description": "e.g. 'chrome', 'notepad', 'calculator'"},
        }},
    }},
    {"type": "function", "function": {
        "name": "search_web",
        "description": "Open the browser and search Google.",
        "parameters": {"type": "object", "required": ["query"], "properties": {
            "query": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "type_text",
        "description": "Type text at the current cursor position.",
        "parameters": {"type": "object", "required": ["text"], "properties": {
            "text": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "press_key",
        "description": "Press a key or shortcut, e.g. 'enter', 'ctrl+c', 'alt+tab'.",
        "parameters": {"type": "object", "required": ["key"], "properties": {
            "key": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "take_screenshot",
        "description": "Take a screenshot and save it to the Desktop.",
        "parameters": {"type": "object", "properties": {
            "filename": {"type": "string", "description": "Optional filename (PNG)"},
        }, "required": []},
    }},
    {"type": "function", "function": {
        "name": "get_system_info",
        "description": "Get CPU, RAM, disk usage and OS info.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "list_directory",
        "description": "List files and folders in a directory.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Directory path (default: home folder)"},
        }, "required": []},
    }},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read the text content of a file.",
        "parameters": {"type": "object", "required": ["path"], "properties": {
            "path": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "create_file",
        "description": "Create a new file with optional text content.",
        "parameters": {"type": "object", "required": ["path"], "properties": {
            "path":    {"type": "string"},
            "content": {"type": "string", "description": "File contents (default: empty)"},
        }},
    }},
    {"type": "function", "function": {
        "name": "run_command",
        "description": "Run a Windows shell command and return the output.",
        "parameters": {"type": "object", "required": ["command"], "properties": {
            "command": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "set_volume",
        "description": "Set the Windows master volume (0–100).",
        "parameters": {"type": "object", "required": ["level"], "properties": {
            "level": {"type": "integer"},
        }},
    }},
    {"type": "function", "function": {
        "name": "get_clipboard",
        "description": "Get the current clipboard text.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "set_clipboard",
        "description": "Copy text to the clipboard.",
        "parameters": {"type": "object", "required": ["text"], "properties": {
            "text": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "open_file",
        "description": "Open a file or folder with its default application.",
        "parameters": {"type": "object", "required": ["path"], "properties": {
            "path": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "close_window",
        "description": "Close the currently active window.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "minimize_window",
        "description": "Minimize the current window.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "maximize_window",
        "description": "Maximize the current window.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "get_running_processes",
        "description": "List the top running processes with CPU and memory usage.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "kill_process",
        "description": "Terminate a running process by name.",
        "parameters": {"type": "object", "required": ["process_name"], "properties": {
            "process_name": {"type": "string"},
        }},
    }},
    {"type": "function", "function": {
        "name": "shutdown_system",
        "description": "Shut down, restart, sleep, or lock the computer.",
        "parameters": {"type": "object", "required": ["action"], "properties": {
            "action": {"type": "string", "enum": ["shutdown", "restart", "sleep", "lock"]},
        }},
    }},
    {"type": "function", "function": {
        "name": "scroll_screen",
        "description": "Scroll the screen up or down.",
        "parameters": {"type": "object", "required": ["direction"], "properties": {
            "direction": {"type": "string", "enum": ["up", "down"]},
            "amount":    {"type": "integer", "description": "Scroll clicks (default 3)"},
        }},
    }},
    # ── Memory tools ───────────────────────────────────────────────────── #
    {"type": "function", "function": {
        "name": "remember_fact",
        "description": (
            "Store a fact about the user in long-term memory so it persists across sessions. "
            "Use this when the user tells you something about themselves or says 'remember that…'."
        ),
        "parameters": {"type": "object", "required": ["fact"], "properties": {
            "fact": {"type": "string", "description": "The fact to remember, e.g. 'user is a software developer'"},
        }},
    }},
    {"type": "function", "function": {
        "name": "list_memories",
        "description": "List everything the agent has learned and stored about the user.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "forget_memory",
        "description": "Remove a stored memory that matches a keyword.",
        "parameters": {"type": "object", "required": ["keyword"], "properties": {
            "keyword": {"type": "string", "description": "Word or phrase to search for and remove"},
        }},
    }},
    # ── Voice tools ─────────────────────────────────────────────────────── #
    {"type": "function", "function": {
        "name": "list_voices",
        "description": (
            "Show all available speaking voices. Use when the user asks "
            "what voices are available or wants to see their options."
        ),
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "set_voice",
        "description": (
            "Switch to a different speaking voice. Accepts a voice name (e.g. 'ryan', 'sonia'), "
            "descriptive keywords (e.g. 'british male', 'australian female'), "
            "or a full edge-tts voice ID. The choice is saved permanently."
        ),
        "parameters": {"type": "object", "required": ["voice_name"], "properties": {
            "voice_name": {
                "type": "string",
                "description": "Voice name, keyword, or ID — e.g. 'ryan', 'british male', 'en-GB-RyanNeural'",
            },
        }},
    }},
    {"type": "function", "function": {
        "name": "preview_voice",
        "description": (
            "Play a short sample of a voice WITHOUT switching to it, "
            "so the user can hear how it sounds before deciding."
        ),
        "parameters": {"type": "object", "required": ["voice_name"], "properties": {
            "voice_name": {"type": "string", "description": "Voice name or keyword to preview"},
        }},
    }},
    # ── Language tools ───────────────────────────────────────────────────── #
    {"type": "function", "function": {
        "name": "list_languages",
        "description": "Show all supported languages and their default voices.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "set_language",
        "description": (
            "Switch the agent to a different spoken language for both listening (STT) and speaking (TTS). "
            "Use when the user says 'speak in French', 'switch to Arabic', 'set language to Hindi', etc. "
            "Accepts full names ('French') or ISO codes ('fr'). Persists across sessions."
        ),
        "parameters": {"type": "object", "required": ["language"], "properties": {
            "language": {
                "type": "string",
                "description": "Language name (e.g. 'French', 'Arabic') or ISO 639-1 code (e.g. 'fr', 'ar')",
            },
        }},
    }},
    {"type": "function", "function": {
        "name": "show_voices_for_language",
        "description": "Show all available voices for a specific language.",
        "parameters": {"type": "object", "required": ["language"], "properties": {
            "language": {"type": "string", "description": "Language name or ISO code"},
        }},
    }},
]

TOOL_FUNCTIONS: dict = {
    "get_current_time":    get_current_time,
    "open_application":    open_application,
    "search_web":          search_web,
    "type_text":           type_text,
    "press_key":           press_key,
    "take_screenshot":     take_screenshot,
    "get_system_info":     get_system_info,
    "list_directory":      list_directory,
    "read_file":           read_file,
    "create_file":         create_file,
    "run_command":         run_command,
    "set_volume":          set_volume,
    "get_clipboard":       get_clipboard,
    "set_clipboard":       set_clipboard,
    "open_file":           open_file,
    "close_window":        close_window,
    "minimize_window":     minimize_window,
    "maximize_window":     maximize_window,
    "get_running_processes": get_running_processes,
    "kill_process":        kill_process,
    "shutdown_system":     shutdown_system,
    "scroll_screen":       scroll_screen,
    # memory
    "remember_fact":       remember_fact,
    "list_memories":       list_memories,
    "forget_memory":       forget_memory,
    # voice
    "list_voices":              list_voices,
    "set_voice":                set_voice,
    "preview_voice":            preview_voice,
    # language
    "list_languages":           list_languages,
    "set_language":             set_language,
    "show_voices_for_language": show_voices_for_language,
}
