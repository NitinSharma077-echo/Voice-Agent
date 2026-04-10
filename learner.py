# ─────────────────────────────────────────────
#  Voice Agent — Behavioral Learning Engine
#
#  Two learning modes:
#
#  1. Rule-based  (every turn, zero latency)
#     Regex patterns detect: name, style, preferences, corrections.
#
#  2. LLM-based   (every LEARN_EVERY_N user turns, runs in background)
#     Qwen reads a conversation snippet and returns structured JSON with
#     deeper insights — facts, habits, style — merged into the profile.
# ─────────────────────────────────────────────
import json
import re
import threading

import ollama

import config
from memory import mem

# ══════════════════════════════════════════════════════════════════════ #
#  Regex patterns for real-time extraction                                #
# ══════════════════════════════════════════════════════════════════════ #

_NAME_RE = re.compile(
    r"(?:my name is|i'm|i am|call me|they call me)\s+([A-Z][a-z]{1,20})",
    re.IGNORECASE,
)
_PREF_RE = re.compile(
    r"(?:i prefer|i always want|always use|please always|i like it when)\s+(.{5,80})",
    re.IGNORECASE,
)
_CORRECTION_RE = re.compile(
    r"(?:no[,.]?\s*i meant|that's wrong|not that|actually i wanted|i said)\s*[,:]?\s*(.{5,80})",
    re.IGNORECASE,
)
_CASUAL_RE = re.compile(
    r"\b(gonna|wanna|gotta|ya|lol|nah|yep|nope|kinda|dunno|y'all|omg|btw)\b",
    re.IGNORECASE,
)
_FORMAL_RE = re.compile(
    r"\b(could you please|i would like to|i request that|kindly|furthermore|nevertheless)\b",
    re.IGNORECASE,
)

# ══════════════════════════════════════════════════════════════════════ #
#  LLM analysis prompt                                                    #
# ══════════════════════════════════════════════════════════════════════ #

_LLM_PROMPT = """\
You are analyzing a voice assistant conversation to build a model of the user.
Return ONLY valid JSON — no markdown fences, no explanation, nothing else.

Schema:
{
  "name":        "string or null",
  "style":       "casual | formal | neutral",
  "facts":       ["short fact about the user", ...],
  "preferences": ["explicit preference the user stated", ...],
  "corrections": ["thing the agent did wrong that should be avoided", ...]
}

Rules:
- facts: concrete things like "works as a developer", "has a dog named Max", "likes dark mode"
- preferences: things the user explicitly said they want differently
- corrections: actual mistakes the agent made that the user pointed out
- If nothing was found for a field, return [] or null.

Conversation:
"""

# ══════════════════════════════════════════════════════════════════════ #
#  Learner class                                                          #
# ══════════════════════════════════════════════════════════════════════ #

class Learner:
    """
    Attached to the agent — fed every turn, runs learning periodically.
    """

    def __init__(self, client: ollama.Client):
        self._client = client
        self._turns_since_analysis = 0

    # ── Rule-based extraction (synchronous, every turn) ─────────────── #

    def process_turn(self, role: str, text: str):
        """Extract signals from a single user turn."""
        if role != "user":
            return

        self._turns_since_analysis += 1

        # Name
        m = _NAME_RE.search(text)
        if m:
            mem.update_name(m.group(1))

        # Preference
        m = _PREF_RE.search(text)
        if m:
            mem.add_preference(m.group(1).strip(" .,"))

        # Correction
        m = _CORRECTION_RE.search(text)
        if m:
            mem.add_correction(m.group(1).strip(" .,"))

        # Style
        if _CASUAL_RE.search(text):
            mem.update_style("casual")
        elif _FORMAL_RE.search(text):
            mem.update_style("formal")

    # ── LLM analysis (async, every N turns) ──────────────────────────── #

    def maybe_run_llm_analysis(self, history: list[dict]):
        """
        Non-blocking: if enough turns have passed, spawn a background thread
        that asks Qwen to analyze the conversation and update the profile.
        """
        if self._turns_since_analysis < config.LEARN_EVERY_N:
            return
        self._turns_since_analysis = 0
        t = threading.Thread(
            target=self._run_llm_analysis,
            args=(list(history),),   # pass a copy so history can keep growing
            daemon=True,
        )
        t.start()

    def run_final_analysis(self, history: list[dict]):
        """Blocking end-of-session analysis — called just before shutdown."""
        if len(history) >= 4:
            print("[Learner] Running end-of-session analysis …")
            self._run_llm_analysis(history)

    def _run_llm_analysis(self, history: list[dict]):
        """Send recent conversation to Qwen and extract structured insights."""
        # Format last 20 turns for the prompt
        snippet = "\n".join(
            f"{m['role'].upper()}: {m['content']}"
            for m in history[-20:]
        )
        if not snippet.strip():
            return

        try:
            resp = self._client.chat(
                model=config.OLLAMA_MODEL,
                messages=[{"role": "user", "content": _LLM_PROMPT + snippet}],
            )
            raw = resp.message.content.strip()

            # Strip accidental markdown fences
            raw = re.sub(r"^```[a-z]*\n?", "", raw)
            raw = re.sub(r"\n?```$", "", raw.strip())

            data: dict = json.loads(raw)
        except json.JSONDecodeError as e:
            print(f"[Learner] JSON parse error: {e}")
            return
        except Exception as e:
            print(f"[Learner] LLM analysis error: {e}")
            return

        # Merge into persistent profile
        if data.get("name"):
            mem.update_name(data["name"])
        if data.get("style"):
            mem.update_style(data["style"])
        for item in data.get("facts", []):
            if item and len(item) > 3:
                mem.add_fact(item.strip(" .,"), source="llm")
        for item in data.get("preferences", []):
            if item:
                mem.add_preference(item.strip(" .,"))
        for item in data.get("corrections", []):
            if item:
                mem.add_correction(item.strip(" .,"))

        print("[Learner] Profile updated from LLM analysis.")

    # ── Personalized system prompt ────────────────────────────────────── #

    @staticmethod
    def build_system_prompt() -> str:
        """
        Combines the base config prompt with the live personalized context
        built from everything the agent has learned about this user.
        """
        context = mem.build_context()
        if not context:
            return config.SYSTEM_PROMPT
        return (
            config.SYSTEM_PROMPT
            + "\n\n[What you know about this user — use naturally, don't recite it]\n"
            + context
        )
