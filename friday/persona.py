"""Who Ultron is talking to. Every "boss" she writes or says becomes the user's own name once they set it.

The name lives in settings ("user_name"); until it is set she keeps saying "boss". Say "mera naam Rahul hai" /
"call me Rahul", or use the menu bar item "Your name…", to change it."""
from __future__ import annotations

import re

NAME = "boss"
_dev_cache: dict = {}
MALE = True                        # owner, 10 Dec: a male voice makes her ULTRON, a female voice makes her FRIDAY


def set_gender(male: bool) -> None:
    global MALE
    MALE = bool(male)


def ai() -> str:
    """The assistant's name as written on screen."""
    return "ULTRON" if MALE else "FRIDAY"


def ai_title() -> str:
    """The assistant's name in a sentence."""
    return "Ultron" if MALE else "Friday"


_FEM = [  # the code is written as ULTRON (male); FRIDAY's text is made from it
    (re.compile(r"\bULTRON\b"), "FRIDAY"), (re.compile(r"\bUltron\b"), "Friday"), (re.compile(r"\bultron\b"), "friday"),
    (re.compile("अल्ट्रॉन"), "फ्राइडे"),
    (re.compile(r"\b(\w+) raha (hoon|hun|hu)\b"), r"\1 rahi \2"),
    (re.compile(r"\b(\w+)ta (hoon|hun|hu)\b"), r"\1ti \2"),
    (re.compile(r"\b(\w+)unga\b"), r"\1ungi"),
    (re.compile(r"\b(gaya|chuka) (hoon|hun)\b"), lambda m: {"gaya": "gayi", "chuka": "chuki"}[m[1]] + " " + m[2]),
    (re.compile(r"\bnahi karta\."), "nahi karti."), (re.compile(r"\bpa raha\."), "pa rahi."),
    (re.compile(r"\b(nahi (?:le|kar)) sakta\b"), r"\1 sakti"), (re.compile(r"\baapka market assistant\b"), "aapki market assistant"),
    (re.compile(r"\b(Friday|FRIDAY) chal raha hai\b"), r"\1 chal rahi hai"),
    (re.compile("रहा हूँ"), "रही हूँ"), (re.compile("रहा हूं"), "रही हूं"), (re.compile("ता हूँ"), "ती हूँ"),
    (re.compile("ता हूं"), "ती हूं"), (re.compile("ूँगा"), "ूँगी"), (re.compile("ूंगा"), "ूंगी"),
]


def identity(text: str) -> str:
    """ULTRON's words as FRIDAY's when a female voice is chosen (name + feminine first-person Hindi)."""
    if MALE or not text or not isinstance(text, str):
        return text
    for rx, rep in _FEM:
        text = rx.sub(rep, text)
    return text


def identity_deep(obj):
    """identity() over every string inside a card (dicts / lists / tuples)."""
    if MALE:
        return obj
    if isinstance(obj, str):
        return identity(obj)
    if isinstance(obj, dict):
        return {k: identity_deep(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return type(obj)(identity_deep(v) for v in obj)
    return obj


def set_name(name: str | None) -> None:
    global NAME
    n = re.sub(r"\s+", " ", (name or "").strip())[:30]
    NAME = n.title() if n and n.islower() else (n or "boss")


def is_set() -> bool:
    return NAME.lower() != "boss"


def _dev(name: str) -> str:
    if name not in _dev_cache:
        if re.search(r"[ऀ-ॿ]", name):
            _dev_cache[name] = name
        else:
            from .lang import for_speech
            d = for_speech(name, True).strip(" .")
            _dev_cache[name] = d if re.search(r"[ऀ-ॿ]", d) else name
    return _dev_cache[name]


def name_it(text: str) -> str:
    """Replace boss / Boss / बॉस with the user's name (no-op until a name is set); FRIDAY's words if female."""
    text = identity(text)
    if not text or not is_set():
        return text
    out = re.sub(r"\b[Bb]oss\b", NAME, text)
    return out.replace("बॉस", _dev(NAME))


_ASK = re.compile(r"(?:mera naam|mera name|my name is|call me|mujhe .{0,12}?(?:bulao|bulaiye|bulaya karo|kaho|kahiye|bolo|boliye))\s*",
                  re.I)


def parse_name(text: str) -> str | None:
    """'mera naam Rahul hai' / 'my name is Rahul' / 'call me Rahul' / 'mujhe Rahul bulao' -> 'Rahul'."""
    t = text.strip()
    m = re.search(r"(?:mera naam|mera name|my name is|call me)\s+([A-Za-zऀ-ॿ][\wऀ-ॿ .'-]{0,28}?)"
                  r"(?:\s+(?:hai|he|h|hain|please|plz))?[.!?]*$", t, re.I)
    if not m:
        m = re.search(r"mujhe\s+([A-Za-zऀ-ॿ][\wऀ-ॿ .'-]{0,28}?)\s+(?:bulao|bulaiye|bulaya karo|kaho|kahiye|bolo|boliye)",
                      t, re.I)
    if not m:
        return None
    n = m.group(1).strip(" .'-")
    if not n or n.lower() in ("kya", "what", "kuch", "nahi"):
        return None
    return n.title() if n.islower() else n
