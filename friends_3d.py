"""3D avatar model lookup and response-driven animation helpers for Twintone Friends."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

VALID_ANIMATIONS: Tuple[str, ...] = (
    "wave",
    "happy",
    "excited",
    "laugh",
    "think",
    "surprised",
    "proud",
    "nod",
    "sad",
    "angry",
    "dance",
    "bow",
)

ANIMATION_DEFAULTS: Dict[str, str] = {
    "wave": "Waves warmly",
    "happy": "Smiles brightly",
    "excited": "Lights up with excitement",
    "laugh": "Laughs out loud",
    "think": "Ponders deeply",
    "surprised": "Does a double take",
    "proud": "Strikes a confident pose",
    "nod": "Nods in agreement",
    "sad": "Sighs softly",
    "angry": "Bristles with intensity",
    "dance": "Breaks into a celebratory groove",
    "bow": "Offers a theatrical bow",
}


def _models_dir() -> Path:
    env_dir = os.environ.get("FRIENDS_3D_DIR", "").strip()
    if env_dir:
        return Path(env_dir)
    return Path(__file__).resolve().parent / "data" / "friends_3d"


def find_existing_glb(slug: str) -> Optional[Path]:
    safe = re.sub(r"[^a-z0-9-]+", "-", str(slug or "").strip().lower()).strip("-")
    if not safe:
        return None
    candidate = _models_dir() / f"{safe}.glb"
    if candidate.exists() and candidate.stat().st_size > 256:
        return candidate
    return None


def normalize_animation(raw_anim: Any) -> Optional[str]:
    val = str(raw_anim or "").strip().lower()
    if val in VALID_ANIMATIONS:
        return val
    aliases = {
        "smile": "happy",
        "joy": "happy",
        "cheer": "excited",
        "thrilled": "excited",
        "chuckle": "laugh",
        "giggle": "laugh",
        "ponder": "think",
        "curious": "think",
        "shock": "surprised",
        "amazed": "surprised",
        "confident": "proud",
        "heroic": "proud",
        "agree": "nod",
        "greeting": "wave",
        "hello": "wave",
        "mad": "angry",
        "furious": "angry",
        "celebrate": "dance",
        "salute": "bow",
    }
    return aliases.get(val)


def infer_animation_and_reaction(reply_text: str, character: Optional[Dict[str, Any]] = None) -> Tuple[str, str]:
    text = str(reply_text or "").lower()
    if any(w in text for w in ("haha", "hehe", "laugh", "hilarious", "joke")):
        return "laugh", ANIMATION_DEFAULTS["laugh"]
    if any(w in text for w in ("welcome", "hello", "hey ", "greetings", "good to see")):
        return "wave", ANIMATION_DEFAULTS["wave"]
    if any(w in text for w in ("!", "amazing", "incredible", "brilliant", "extraordinary", "eureka")):
        return "excited", ANIMATION_DEFAULTS["excited"]
    if any(w in text for w in ("think", "ponder", "wonder", "consider", "question", "why ", "how ")):
        return "think", ANIMATION_DEFAULTS["think"]
    if any(w in text for w in ("?", "wait", "really", "surpris", "whoa")):
        return "surprised", ANIMATION_DEFAULTS["surprised"]
    if any(w in text for w in ("sorry", "alas", "miss ", "melancholy", "grief")):
        return "sad", ANIMATION_DEFAULTS["sad"]
    if any(w in text for w in ("honor", "victory", "courage", "greatness", "masterpiece")):
        return "proud", ANIMATION_DEFAULTS["proud"]
    if any(w in text for w in ("music", "dance", "rhythm", "groove", "song")):
        return "dance", ANIMATION_DEFAULTS["dance"]
    return "happy", ANIMATION_DEFAULTS["happy"]
