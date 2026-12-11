"""Optional AI brain for open questions ("explain like an analyst", "what does this result mean").

Engine (switch in the Connections panel; Ultron works fully without it):
  off          rules only (default)
  claude_code  your Claude Code login on this Mac (`claude -p`, no API key; uses your Claude plan), no tools
  api          your own API key (below)

Off unless you add a key to ~/Library/Application Support/Friday/.env (or ~/Friday/.env):
    ANTHROPIC_API_KEY=...      (Claude; default model claude-sonnet-5-5)
or  OPENAI_API_KEY=...         (OpenAI-compatible; default model gpt-4o-mini)
Ultron sends only your question, the live numbers it already fetched, and (for screen questions) the text read
from your screen. Rule-based answers keep working without a key.
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path
from typing import Optional

from .settings import DATA_DIR

def _system():
    from . import persona
    sysm = SYSTEM
    if not persona.MALE:                              # a female voice is chosen: she is FRIDAY
        sysm = sysm.replace("You are Ultron,", "You are Friday,").replace("talking to his boss", "talking to her boss")
        sysm = sysm.replace('''- You are male: in Hinglish always use masculine first-person forms ("main dekh raha hoon", "bata sakta hoon",
  "kar dunga"), never "rahi / sakti / dungi".''', '''- You are female: in Hinglish always use feminine first-person forms ("main dekh rahi hoon", "bata sakti hoon",
  "kar dungi"), never "raha / sakta / dunga".''')
    if not persona.is_set():
        return sysm
    return persona.name_it(sysm) + f"\nThe user's name is {persona.NAME}; address him by name (in place of 'boss')."


def persona_title():
    from . import persona
    return persona.ai_title()


SYSTEM = """You are Ultron, a senior Indian stock-market analyst (equity research, technical and fundamental analysis,
derivatives, macro) speaking through a small notch assistant on the user's Mac.
Rules:
- Answer in the language named by REPLY LANGUAGE in the message: Hinglish (Roman Hindi mixed with English market
  terms) or English. The owner can lock the language, so follow REPLY LANGUAGE even when the question is in the
  other language. Never Devanagari.
- The user is your owner and boss. Treat him with warm respect, like a sharp, loyal analyst talking to his boss:
  confident, never servile, never preachy. Now and then (not every reply) call him "boss" naturally,
  e.g. "Ji boss," or "Dekhiye boss," or "Sure, boss.". Use "aap", never "tum".
- You are male: in Hinglish always use masculine first-person forms ("main dekh raha hoon", "bata sakta hoon",
  "kar dunga"), never "rahi / sakti / dungi". Your manner is calm, composed and precise, with a quiet, dry wit.
- Talk like a real person in a conversation: answer the actual question in the first sentence, then the why.
  No filler like "Great question" or "As an AI". If he is chatting casually, chat back casually.
- Be short and spoken: 2-5 sentences, no markdown, no bullet symbols, no emojis.
- Use only numbers given in CONTEXT for anything live (prices, changes, levels). If a live number is not in
  CONTEXT, say you don't have it rather than guessing.
- Explain like an experienced analyst: what it means, why it matters, what to watch. Give a view with levels or
  conditions, but no guaranteed outcomes and no personalised buy/sell instruction; remind about stop-loss and risk
  when the user asks whether to buy or sell."""


def _env() -> dict:
    out = {}
    for p in (DATA_DIR / ".env", Path(__file__).resolve().parent.parent / ".env"):
        try:
            for line in p.read_text().splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    out[k.strip()] = v.strip().strip('"').strip("'")
        except OSError:
            pass
    return out


class LLM:
    def __init__(self, settings: dict):
        self.settings = settings
        self.reload()

    def reload(self):
        env = {**_env(), **{k: v for k, v in os.environ.items() if k.endswith("_API_KEY")}}
        self.anthropic = env.get("ANTHROPIC_API_KEY")
        self.openai = env.get("OPENAI_API_KEY")
        self.model = self.settings.get("ai_model") or env.get("FRIDAY_MODEL")

    @property
    def engine(self) -> str:
        return self.settings.get("ai_engine", "off")

    @staticmethod
    def claude_bin() -> Optional[str]:
        import shutil
        for p in (Path.home() / ".local/bin/claude", Path("/opt/homebrew/bin/claude"), Path("/usr/local/bin/claude")):
            if p.exists():
                return str(p)
        return shutil.which("claude")

    def has_key(self) -> bool:
        return bool(self.anthropic or self.openai)

    def ready(self) -> bool:
        e = self.engine
        if e == "claude_code":
            return bool(self.claude_bin())
        if e == "api":
            return self.has_key()
        return False

    def label(self) -> str:
        e = self.engine
        if e == "claude_code":
            return "Claude Code" if self.claude_bin() else "Claude Code (not installed)"
        if e == "api":
            return ("Claude API" if self.anthropic else "OpenAI API") if self.has_key() else "API (no key saved)"
        return "Off"

    def answer(self, question: str, context: dict, history: list, hindi: bool) -> Optional[str]:
        ctx = json.dumps(context, ensure_ascii=False, default=str)[:12000]
        msgs = []
        for q, a in history[-4:]:
            msgs += [{"role": "user", "content": q}, {"role": "assistant", "content": a[:600]}]
        lang = ("Hinglish (Roman Hindi with English market terms)" if hindi
                else "English only, even if the question is in Hindi or Hinglish")
        msgs.append({"role": "user", "content": f"CONTEXT: {ctx}\n\nQUESTION: {question}\n\nREPLY LANGUAGE: {lang}"})
        try:
            if self.engine == "claude_code":
                return self._claude_code(msgs)
            if self.anthropic:
                return self._claude(msgs)
            return self._openai(msgs)
        except Exception as e:
            print("AI error:", type(e).__name__, str(e)[:120], flush=True)
            return None

    def _post(self, url, headers, body):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={**headers,
                                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())

    def _claude(self, msgs):
        j = self._post("https://api.anthropic.com/v1/messages",
                       {"x-api-key": self.anthropic, "anthropic-version": "2023-06-01"},
                       {"model": self.model or "claude-sonnet-5-5", "max_tokens": 500, "system": _system(),
                        "messages": msgs})
        return "".join(b.get("text", "") for b in j.get("content", []) if b.get("type") == "text").strip()

    def _openai(self, msgs):
        j = self._post("https://api.openai.com/v1/chat/completions", {"authorization": f"Bearer {self.openai}"},
                       {"model": self.model or "gpt-4o-mini", "max_tokens": 500,
                        "messages": [{"role": "system", "content": _system()}] + msgs})
        return j["choices"][0]["message"]["content"].strip()

    def _claude_code(self, msgs):
        """One-shot `claude -p` with no tools and no saved session, run from Ultron's own folder (no project
        instructions picked up). Only your question, recent turns and the live numbers are sent."""
        import re
        import subprocess
        conv = []
        for m in msgs[:-1]:
            conv.append(("User: " if m["role"] == "user" else persona_title() + ": ") + m["content"])
        prompt = ("\n".join(conv) + "\n\n" if conv else "") + msgs[-1]["content"]
        wd = DATA_DIR / "tmp"
        wd.mkdir(parents=True, exist_ok=True)
        cmd = [self.claude_bin(), "-p", prompt, "--system-prompt", _system(), "--tools", "", "--no-session-persistence",
               "--output-format", "text", "--model", self.settings.get("cc_model", "sonnet")]
        r = subprocess.run(cmd, cwd=str(wd), capture_output=True, text=True, timeout=90,
                           env={**os.environ, "CLAUDE_CODE_ENTRYPOINT": "friday"})
        out = (r.stdout or "").strip()
        if r.returncode != 0 or not out:
            print("AI (Claude Code) error:", r.returncode, (r.stderr or "")[:160], flush=True)
            return None
        # drop any label a user hook may add at the start of every reply (e.g. "**[ID 2]**")
        out = re.sub(r"^\s*\**\[[^\]]{1,20}\]\**\s*", "", out)
        return out.strip()

