# ─────────────────────────────────────────────
#  Voice Agent — Ollama Qwen Agentic Loop
#  Now with persistent memory + behavioral learning.
# ─────────────────────────────────────────────
import json

import ollama

import config
from learner import Learner
from memory  import mem
from tools   import TOOL_FUNCTIONS, TOOLS


class OllamaAgent:
    MAX_TOOL_ITERATIONS = 6

    def __init__(self):
        self.client  = ollama.Client(host=config.OLLAMA_HOST)
        self.model   = config.OLLAMA_MODEL
        self.history: list[dict] = []      # in-session rolling history
        self.learner = Learner(self.client)
        self._verify_model()

        # ── Start memory session ──────────────────────────────────────── #
        mem.start_session()

        # Seed current session with the tail of the previous one so the
        # agent remembers what you were talking about last time.
        past = mem.get_recent_turns(limit=config.MEMORY_SEED_TURNS)
        if past:
            self.history.extend(past)
            print(f"[Memory] Seeded {len(past)} turns from previous session.")

    # ── Startup check ─────────────────────────────────────────────────── #

    def _verify_model(self):
        try:
            available = [m.model for m in self.client.list().models]
            base = self.model.split(":")[0]
            if not any(base in m for m in available):
                print(f"\n[Agent] WARNING: '{self.model}' not found in Ollama.")
                print(f"        Run:  ollama pull {self.model}")
                print(f"        Available: {', '.join(available) or 'none'}\n")
            else:
                print(f"[Agent] Model '{self.model}' ready.")
        except Exception as e:
            print(f"[Agent] Could not reach Ollama at {config.OLLAMA_HOST}: {e}\n")

    # ── Core processing ────────────────────────────────────────────────── #

    def process(self, user_input: str) -> str:
        """Process one user utterance → return agent reply."""

        # 1. Persist + learn from user turn
        mem.log_turn("user", user_input)
        self.learner.process_turn("user", user_input)

        # 2. Add to session history
        self.history.append({"role": "user", "content": user_input})

        # 3. Build message list: personalized system prompt + history
        messages: list = [
            {"role": "system", "content": self.learner.build_system_prompt()}
        ] + list(self.history)

        # 4. Agentic tool-calling loop ─────────────────────────────────── #
        for _ in range(self.MAX_TOOL_ITERATIONS):
            try:
                response = self.client.chat(
                    model=self.model,
                    messages=messages,
                    tools=TOOLS,
                )
            except Exception as e:
                print(f"[Agent] Ollama error: {e}")
                return "Sorry, I had trouble reaching the language model. Is Ollama running?"

            msg = response.message

            # ── Final text response (no tool calls) ────────────────────── #
            if not msg.tool_calls:
                reply = msg.content or "Done."

                # Persist assistant reply + trigger periodic learning
                mem.log_turn("assistant", reply)
                self.history.append({"role": "assistant", "content": reply})
                self._trim_history()
                self.learner.maybe_run_llm_analysis(self.history)

                return reply

            # ── Execute tool calls ─────────────────────────────────────── #
            messages.append(msg)   # assistant turn with tool_calls

            for tc in msg.tool_calls:
                name = tc.function.name
                args = tc.function.arguments   # dict, already parsed by ollama lib

                print(f"[Tool] {name}({args})")

                if name in TOOL_FUNCTIONS:
                    try:
                        result = TOOL_FUNCTIONS[name](**args)
                        # Track for behavioral learning
                        app_hint = args.get("app_name", "") if name == "open_application" else ""
                        mem.log_tool(name, app_hint)
                    except Exception as e:
                        result = f"Tool error: {e}"
                else:
                    result = f"Unknown tool: {name}"

                print(f"[Tool] → {str(result)[:140]}")
                messages.append({"role": "tool", "content": str(result)})

        return "I've carried out the steps you asked for."

    # ── History management ─────────────────────────────────────────────── #

    def _trim_history(self, keep: int = 30):
        """Prevent the in-session history from growing unbounded."""
        if len(self.history) > keep:
            self.history = self.history[-keep:]

    def clear_history(self):
        """Clear in-session (not persistent) history."""
        self.history.clear()
        print("[Agent] Session history cleared.")

    def end_session(self):
        """
        Call on shutdown: runs a final LLM learning pass so insights
        from this session are captured before the process exits.
        """
        self.learner.run_final_analysis(self.history)
        print("[Memory] Session saved.")
