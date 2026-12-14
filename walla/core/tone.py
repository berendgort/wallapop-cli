"""Chat text that reads like someone typing on a phone, not a letter.

Every outgoing chat passes through :func:`human` (``send_message`` applies it).
Rules come from the owner's voice guide: keyboard characters only, no em dash,
no semicolon, no letter phrases, no "X, not Y" sentences.
"""

from __future__ import annotations

import re
import unicodedata

from walla.core.exceptions import WallaToneError

__all__ = ("human", "voice_hits")

# Typographic characters a phone keyboard does not type, mapped to what a person types.
_PLAIN = {
    "\u2014": ", ",  # em dash
    "\u2013": "-",  # en dash
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2026": "...",
    "\u00a0": " ",
    ";": ",",
    "¡": "",
    "¿": "",
}
# ñ stays: it is on a Spanish keyboard, and "ano" for "año" changes the meaning.
_KEEP = set("ñÑ€")

# Phrases that read as a letter or as generated text. Checked after normalising.
_SLOP = re.compile(
    r", not |not only|not just|rather than|hope (this|you)|looking forward to hearing"
    r"|don.t hesitate|delve|leverage|seamless|robust|thrilled|excited to|genuinely"
    r"|passionate|moreover|furthermore|additionally|gracias de antemano|estimad[oa]"
    r"|quedo a la espera|un cordial saludo|atentamente|le saluda|no dude en",
    re.IGNORECASE,
)


def _keyboard(text: str) -> str:
    out = []
    for ch in text:
        ch = _PLAIN.get(ch, ch)
        if len(ch) == 1 and ord(ch) > 127 and ch not in _KEEP:
            ch = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode()
        out.append(ch)
    return "".join(out)


def voice_hits(text: str) -> list[str]:
    """Letter or generated-text phrases left in ``text`` (empty when clean)."""
    return sorted({m.group(0).lower() for m in _SLOP.finditer(text)})


def human(text: str) -> str:
    """One line, keyboard characters only, lowercase start, no closing period, 250€.

    Raises :class:`WallaToneError` when a letter phrase is left after the pass.
    """
    t = " ".join(_keyboard(text).split())
    t = re.sub(r"\s+,", ",", t)
    t = re.sub(r",{2,}", ",", t)
    t = re.sub(r"(\d)\s+€", r"\1€", t)
    t = re.sub(r"!{2,}", "!", t)
    first = t.split(" ", 1)[0]
    if first[:1].isupper() and first[1:].islower():  # keeps "S23", "OK", "iPhone"
        t = t[0].lower() + t[1:]
    t = t.rstrip(".")
    hits = voice_hits(t)
    if hits:
        raise WallaToneError(
            f"chat reads like a letter ({', '.join(hits)}). "
            "Rewrite it short, or pass --verbatim to send as typed."
        )
    return t
