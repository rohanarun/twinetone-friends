"""Twintone Friends — 100 Famous Real-People 3D Avatar Chat Server for Render."""

from __future__ import annotations

import gzip
import html
import json
import math
import os
import re
import threading
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from flask import Flask, Response, jsonify, redirect, request, send_file

from friends_3d import (
    ANIMATION_DEFAULTS,
    VALID_ANIMATIONS,
    find_existing_glb,
    infer_animation_and_reaction,
    normalize_animation,
)
from friends_ui import render_character_page, render_directory_page

PUBLIC_ORIGIN = os.environ.get("FRIENDS_PUBLIC_ORIGIN", "https://friends.twinetone.com").rstrip("/")
TWINTONE_APP_URL = os.environ.get("TWINTONE_APP_URL", "https://app.twinetone.com").rstrip("/")
CHAT_MODEL = os.environ.get("FRIENDS_CHAT_MODEL", "openai/gpt-oss-120b")
CHAT_FALLBACK_MODELS = [
    CHAT_MODEL,
    "openrouter/free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
]

_CATALOG_LOCK = threading.Lock()
_CATALOG_CACHE: Optional[Dict[str, Any]] = None


def _base_dir() -> Path:
    return Path(__file__).resolve().parent


def _catalog_path() -> Path:
    return _base_dir() / "data" / "friends_catalog.json.gz"


def _custom_characters_path() -> Path:
    env_path = os.environ.get("FRIENDS_CUSTOM_CHARACTERS_PATH", "").strip()
    if env_path:
        return Path(env_path)
    return _base_dir() / "data" / "friends_custom_characters.json"


def _load_custom_characters() -> List[Dict[str, Any]]:
    path = _custom_characters_path()
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except Exception:
        return []


def _save_custom_character(entry: Dict[str, Any]) -> None:
    global _CATALOG_CACHE
    path = _custom_characters_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    items = [c for c in _load_custom_characters() if str(c.get("slug") or "") != entry["slug"]]
    items.insert(0, entry)
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    with _CATALOG_LOCK:
        _CATALOG_CACHE = None


def _load_catalog() -> Dict[str, Any]:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    with _CATALOG_LOCK:
        if _CATALOG_CACHE is not None:
            return _CATALOG_CACHE
        chars: List[Dict[str, Any]] = []
        path = _catalog_path()
        if path.exists():
            with gzip.open(path, "rt", encoding="utf-8") as fh:
                raw = json.load(fh)
            chars = list(raw.get("characters") or [])
        custom_chars = _load_custom_characters()
        by_slug: Dict[str, Dict[str, Any]] = {}
        merged: List[Dict[str, Any]] = []
        for ch in custom_chars + chars:
            slug = str(ch.get("slug") or "").strip().lower()
            if not slug or slug in by_slug:
                continue
            by_slug[slug] = ch
            merged.append(ch)
        cat_counts: Dict[str, int] = {}
        by_category: Dict[str, List[Dict[str, Any]]] = {}
        for ch in merged:
            cat = str(ch.get("category") or "science").strip().lower()
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
            by_category.setdefault(cat, []).append(ch)
        categories = sorted(cat_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        _CATALOG_CACHE = {
            "characters": merged,
            "by_slug": by_slug,
            "by_category": by_category,
            "categories": categories,
            "total_unique": len(merged),
        }
        return _CATALOG_CACHE


def _safe_slug(raw_slug: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", str(raw_slug or "").strip().lower()).strip("-")


def _local_avatar_path(slug: str) -> Optional[Path]:
    base = _base_dir() / "data" / "friends_avatars"
    for ext in (".webp", ".png", ".jpg", ".jpeg"):
        p = base / f"{slug}{ext}"
        if p.exists():
            return p
    return None


def _enrich_character(ch: Dict[str, Any]) -> Dict[str, Any]:
    slug = str(ch.get("slug") or "")
    name = str(ch.get("name") or slug.replace("-", " ").title())
    series = str(ch.get("series") or "").strip()
    category = str(ch.get("category") or "science").strip()
    c1 = str(ch.get("c1") or "#4f6bff")
    c2 = str(ch.get("c2") or "#8b5cf6")
    tagline = str(ch.get("tagline") or f"Chat with {name} in 3D")
    greeting = str(ch.get("greeting") or f"Hello! I'm {name}. What shall we talk about?")
    replies = list(ch.get("replies") or [f"Tell me your story, {name}", "What drives your work?", "Give me your best advice"])
    image = f"/friends/{urllib.parse.quote(slug)}/avatar" if _local_avatar_path(slug) is not None else ""
    return {
        **ch,
        "slug": slug,
        "name": name,
        "series": series,
        "category": category,
        "c1": c1,
        "c2": c2,
        "tagline": tagline,
        "greeting": greeting,
        "replies": replies[:3],
        "image": image,
        "url": f"{PUBLIC_ORIGIN}/friends/{urllib.parse.quote(slug)}",
    }


def _related_characters(catalog: Dict[str, Any], raw_char: Dict[str, Any], limit: int = 6) -> List[Dict[str, Any]]:
    slug = str(raw_char.get("slug") or "").strip().lower()
    cat_key = str(raw_char.get("category") or "science").strip().lower()
    picked: List[Dict[str, Any]] = []
    seen = {slug}
    for pool in ((catalog.get("by_category") or {}).get(cat_key) or [], catalog.get("characters") or []):
        for cand in pool:
            cs = str(cand.get("slug") or "").strip().lower()
            if not cs or cs in seen:
                continue
            seen.add(cs)
            picked.append(_enrich_character(cand))
            if len(picked) >= limit:
                return picked
    return picked


def _parse_reply_json(
    raw_text: str, fallback_replies: List[str], character: Dict[str, Any]
) -> Tuple[str, List[str], str, str]:
    text = str(raw_text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE | re.DOTALL).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(text[start : end + 1])
            reply = str(obj.get("reply") or "").strip()
            sugg = [str(s).strip()[:55] for s in (obj.get("suggestions") or []) if str(s).strip()][:3]
            while len(sugg) < 3 and len(fallback_replies) > len(sugg):
                sugg.append(fallback_replies[len(sugg)])
            anim = normalize_animation(obj.get("animation"))
            reaction = str(obj.get("reaction") or "").strip()[:48]
            if not anim:
                anim, inferred_react = infer_animation_and_reaction(reply, character)
                reaction = reaction or inferred_react
            elif not reaction:
                reaction = ANIMATION_DEFAULTS.get(anim, "Reacts warmly")
            if reply:
                return reply, sugg, anim, reaction
        except Exception:
            pass
    anim, reaction = infer_animation_and_reaction(text, character)
    return text, list(fallback_replies), anim, reaction


def _generate_character_reply(
    character: Dict[str, Any], user_message: str, history: List[Dict[str, str]]
) -> Tuple[str, List[str], str, str, str]:
    anim_list = ", ".join(VALID_ANIMATIONS)
    system_prompt = (
        f"{character['systemPrompt']}\n\n"
        "Respond strictly as JSON with keys:\n"
        '  "reply": your in-character reply (2-4 vivid, authentic sentences),\n'
        '  "suggestions": an array of 3 short clickable user replies (under 55 chars each),\n'
        f'  "animation": one of [{anim_list}] that best fits your emotional reaction,\n'
        '  "reaction": a brief 2-5 word stage direction for your 3D avatar.'
    )
    messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for item in history[-12:]:
        role = str(item.get("role") or "").strip().lower()
        content = str(item.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content[:1000]})
    messages.append({"role": "user", "content": user_message[:1500]})

    api_key = str(os.environ.get("OPENROUTER_API_KEY") or "").strip()
    if api_key:
        for candidate_model in CHAT_FALLBACK_MODELS:
            try:
                body = json.dumps(
                    {
                        "model": candidate_model,
                        "messages": messages,
                        "temperature": 0.85,
                        "max_tokens": 500,
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    "https://openrouter.ai/api/v1/chat/completions",
                    data=body,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": PUBLIC_ORIGIN,
                        "X-Title": "Twintone Friends",
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=25) as resp_obj:
                    data = json.loads(resp_obj.read().decode("utf-8"))
                choices = data.get("choices") or []
                raw_text = str(((choices[0] or {}).get("message") or {}).get("content") or "").strip() if choices else ""
                model_used = str(data.get("model") or candidate_model)
                reply, sugg, anim, reaction = _parse_reply_json(raw_text, character["replies"], character)
                if reply:
                    return reply, sugg, model_used, anim, reaction
            except Exception as exc:
                print(f"[TwintoneChat] OpenRouter call failed model={candidate_model}: {str(exc)[:180]}")

    # Character-aware deterministic fallback when OPENROUTER_API_KEY is not set
    snippet = user_message.strip().rstrip(".!?")
    if len(snippet) > 70:
        snippet = snippet[:67] + "..."
    name = character["name"]
    series = character.get("series") or character.get("category") or "my work"
    fallback = (
        f"\"{snippet}\" — that's a question worth exploring! "
        f"In {series}, I've always believed that curiosity and bold action reveal the truth faster than hesitation. "
        f"Tell me more about what sparked that thought for you."
    )
    anim, reaction = infer_animation_and_reaction(f"{user_message} {fallback}", character)
    return fallback, list(character["replies"]), "twintone-local", anim, reaction


app = Flask(__name__)


@app.route("/healthz", methods=["GET"])
@app.route("/livez", methods=["GET"])
def healthz():
    return jsonify({"ok": True, "service": "twinetone-friends"})


@app.route("/friends/logo.svg", methods=["GET"])
def brand_logo_svg():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="16" fill="#000000"/>'
        '<circle cx="24" cy="32" r="10" fill="#ffffff"/>'
        '<circle cx="40" cy="32" r="10" fill="#ffffff" fill-opacity="0.6"/>'
        '</svg>'
    )
    resp = Response(svg, mimetype="image/svg+xml")
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return resp


@app.route("/", methods=["GET"])
@app.route("/friends", methods=["GET"])
@app.route("/friends/", methods=["GET"])
def friends_directory():
    catalog = _load_catalog()
    query = str(request.args.get("q") or "").strip()
    category = str(request.args.get("category") or "").strip().lower()
    try:
        page = max(1, int(request.args.get("page") or 1))
    except ValueError:
        page = 1
    per_page = 36

    items = catalog["characters"]
    if category and category != "all":
        items = [c for c in items if str(c.get("category") or "").lower() == category]
    if query:
        ql = query.lower()
        items = [
            c
            for c in items
            if ql in str(c.get("name") or "").lower()
            or ql in str(c.get("series") or "").lower()
            or ql in str(c.get("tagline") or "").lower()
            or ql in str(c.get("slug") or "").lower()
        ]

    total = len(items)
    total_pages = max(1, math.ceil(total / per_page))
    page = min(page, total_pages)
    start = (page - 1) * per_page
    page_items = [_enrich_character(c) for c in items[start : start + per_page]]

    html_body = render_directory_page(
        characters=page_items,
        categories=catalog["categories"],
        total_characters=catalog["total_unique"],
        filtered_total=total,
        query=query,
        selected_category=category,
        page=page,
        total_pages=total_pages,
        twintone_app_url=TWINTONE_APP_URL,
        public_origin=PUBLIC_ORIGIN,
    )
    resp = Response(html_body, mimetype="text/html")
    resp.headers["Cache-Control"] = "public, max-age=60"
    return resp


@app.route("/friends/<slug>/avatar", methods=["GET"])
def character_avatar(slug: str):
    safe = _safe_slug(slug)
    path = _local_avatar_path(safe)
    if not path:
        return Response("Avatar not found.", status=404, mimetype="text/plain")
    resp = send_file(path)
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return resp


@app.route("/friends/<slug>/model.glb", methods=["GET"])
def character_model_glb(slug: str):
    safe = _safe_slug(slug)
    catalog = _load_catalog()
    if safe not in catalog["by_slug"]:
        return Response("Character not found.", status=404, mimetype="text/plain")
    glb_path = find_existing_glb(safe)
    if not glb_path:
        return Response("Procedural 3D fallback active.", status=404, mimetype="text/plain")
    resp = send_file(glb_path, mimetype="model/gltf-binary")
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@app.route("/friends/<slug>", methods=["GET"])
@app.route("/friends/<slug>/", methods=["GET"])
@app.route("/<slug>", methods=["GET"])
def character_page(slug: str):
    safe = _safe_slug(slug)
    catalog = _load_catalog()
    raw = catalog["by_slug"].get(safe)
    if not raw:
        for k in catalog["by_slug"]:
            if k.startswith(safe + "-"):
                return redirect(f"/friends/{k}", code=302)
        return Response("Character not found.", status=404, mimetype="text/plain")
    character = _enrich_character(raw)
    related = _related_characters(catalog, raw, limit=6)
    html_body = render_character_page(
        character=character,
        related=related,
        total_characters=catalog["total_unique"],
        twintone_app_url=TWINTONE_APP_URL,
        public_origin=PUBLIC_ORIGIN,
    )
    resp = Response(html_body, mimetype="text/html")
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@app.route("/api/friends", methods=["GET"])
def api_friends_list():
    catalog = _load_catalog()
    query = str(request.args.get("q") or "").strip().lower()
    category = str(request.args.get("category") or "").strip().lower()
    try:
        page = max(1, int(request.args.get("page") or 1))
        per_page = min(100, max(1, int(request.args.get("per_page") or 36)))
    except ValueError:
        page, per_page = 1, 36

    items = catalog["characters"]
    if category and category != "all":
        items = [c for c in items if str(c.get("category") or "").lower() == category]
    if query:
        items = [
            c
            for c in items
            if query in str(c.get("name") or "").lower()
            or query in str(c.get("series") or "").lower()
            or query in str(c.get("slug") or "").lower()
        ]
    total = len(items)
    start = (page - 1) * per_page
    return jsonify(
        {
            "success": True,
            "total": total,
            "page": page,
            "per_page": per_page,
            "characters": [_enrich_character(c) for c in items[start : start + per_page]],
        }
    )


@app.route("/api/friends/<slug>/chat", methods=["POST"])
def api_friends_chat(slug: str):
    safe = _safe_slug(slug)
    catalog = _load_catalog()
    raw = catalog["by_slug"].get(safe)
    if not raw:
        return jsonify({"success": False, "error": "Character not found."}), 404
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message") or "").strip()
    if not message:
        return jsonify({"success": False, "error": "Message is required."}), 400
    history = payload.get("history") if isinstance(payload.get("history"), list) else []
    character = _enrich_character(raw)
    reply, suggestions, model_used, animation, reaction = _generate_character_reply(character, message, history)
    return jsonify(
        {
            "success": True,
            "reply": reply,
            "suggestions": suggestions,
            "animation": animation,
            "reaction": reaction,
            "model": model_used,
        }
    )


@app.route("/api/friends/create", methods=["POST"])
def api_friends_create():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip()
    details = str(payload.get("details") or "").strip()
    if len(name) < 2 or len(details) < 5:
        return jsonify({"success": False, "error": "Name and personality details are required."}), 400
    series = str(payload.get("series") or "").strip()
    category = str(payload.get("category") or "science").strip().lower()
    tagline = str(payload.get("tagline") or details[:100]).strip()
    greeting = str(payload.get("greeting") or f"Hello! I'm {name}. What's on your mind?").strip()
    base_slug = _safe_slug(name) or "avatar"
    catalog = _load_catalog()
    slug = base_slug
    idx = 2
    while slug in catalog["by_slug"]:
        slug = f"{base_slug}-{idx}"
        idx += 1
    entry = {
        "slug": slug,
        "name": name,
        "series": series,
        "category": category,
        "c1": "#4f6bff",
        "c2": "#06b6d4",
        "tagline": tagline,
        "greeting": greeting,
        "replies": [f"Tell me about your work, {name}", "What drives you?", "Give me your honest take"],
        "systemPrompt": f"You are {name}" + (f" ({series})" if series else "") + f". {details}",
        "traits": {"skin": "#f1c7a5", "hair_color": "#292524", "hair_style": "short_part"},
        "custom": True,
    }
    _save_custom_character(entry)
    return jsonify({"success": True, "character": _enrich_character(entry)})


@app.route("/sitemap.xml", methods=["GET"])
@app.route("/friends/sitemap.xml", methods=["GET"])
def sitemap_xml():
    catalog = _load_catalog()
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{html.escape(PUBLIC_ORIGIN + '/', quote=False)}</loc></url>",
    ]
    for ch in catalog["characters"]:
        loc = html.escape(f"{PUBLIC_ORIGIN}/friends/{urllib.parse.quote(ch['slug'])}", quote=False)
        parts.append(f"  <url><loc>{loc}</loc></url>")
    parts.append("</urlset>")
    return Response("\n".join(parts) + "\n", mimetype="application/xml")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port, debug=False)
