"""
Day Off Planner — core logic (CLI + importable for the web app).
Uses requests for live weather; suggestions are gentle ideas, not commands.
"""

from __future__ import annotations

import random
import re
import sys
from typing import Any

import requests

# --- Weather (original requests-based flow, shared with the web header) ---


def get_weather_snapshot() -> dict[str, Any]:
    """
    Live wttr.in snapshot for display (like the clock) and for suggestion logic.
    Returns ok=False when the request fails.
    """
    try:
        response = requests.get("https://wttr.in/?format=j1", timeout=15)
        response.raise_for_status()
        data = response.json()
        cc = data["current_condition"][0]
        condition = cc["weatherDesc"][0]["value"]
        lowered = condition.lower()
        if "rain" in lowered:
            code = "rainy"
        elif "sun" in lowered or "clear" in lowered:
            code = "sunny"
        else:
            code = "cloudy"

        temp_c = str(cc.get("temp_C") or cc.get("TempC") or "").strip()
        feels = str(cc.get("FeelsLikeC") or "").strip()

        location: str | None = None
        try:
            na = data["nearest_area"][0]
            parts: list[str] = []
            for key in ("areaName", "region", "country"):
                block = na.get(key)
                if (
                    block
                    and isinstance(block, list)
                    and len(block) > 0
                    and block[0].get("value")
                ):
                    parts.append(str(block[0]["value"]))
            location = ", ".join(parts) if parts else None
        except (KeyError, IndexError, TypeError):
            pass

        return {
            "ok": True,
            "code": code,
            "summary": condition,
            "temp_c": temp_c,
            "feels_like_c": feels or None,
            "location": location,
        }
    except Exception:
        return {
            "ok": False,
            "code": "unknown",
            "summary": "Could not load weather",
            "temp_c": None,
            "feels_like_c": None,
            "location": None,
        }


def get_weather() -> str:
    """Short code for suggestion logic: sunny | rainy | cloudy | unknown."""
    return str(get_weather_snapshot()["code"])


_SHOPPING_RE = re.compile(
    r"\b(shop|shopping|grocery|groceries|market|store|errands?|pick\s*up|buy)\b",
    re.I,
)


def _suggestion_mentions_shopping(text: str) -> bool:
    return bool(_SHOPPING_RE.search(text))


def _normalize(val: str, allowed: set[str], default: str) -> str:
    v = (val or "").strip().lower()
    return v if v in allowed else default


def generate_suggestions(energy: str, mood: str, weather: str) -> dict[str, Any]:
    """
    Build 3–6 gentle activity suggestions plus a mood-aware reflection.
    If any suggestion reads like shopping/errands, include an editable grocery seed list.
    """
    energy = _normalize(energy, {"low", "medium", "high"}, "medium")
    mood = _normalize(
        mood,
        {"tired", "focused", "unmotivated", "good", "calm"},
        "calm",
    )
    weather = _normalize(
        weather,
        {"sunny", "rainy", "cloudy", "unknown"},
        "unknown",
    )

    # Pools: phrased as invitations / possibilities, not orders
    low: list[str] = [
        "Resting in a cozy spot with no agenda for a little while",
        "A warm drink and something gentle to read or watch",
        "Tidying just one small surface if that feels kind today",
        "Writing down one thing that went okay recently",
        "Soft music or silence — whatever your nervous system prefers",
    ]
    medium: list[str] = [
        "A slow walk or light stretch, only if it sounds pleasant",
        "One load of laundry or dishes, at whatever pace feels right",
        "Replying to a message you've been putting off — no rush",
        "Organizing a drawer or shelf for ten minutes, then stopping",
        "A short outing for something simple you might enjoy",
    ]
    high: list[str] = [
        "Tackling a home project you've been curious about",
        "A longer walk or movement session if your body is up for it",
        "Batch cooking or prepping food for the next day or two",
        "Deep cleaning one room you use often",
        "Running a couple of errands you've been meaning to do",
    ]

    if energy == "low":
        pool = low.copy()
    elif energy == "medium":
        pool = medium.copy()
    else:
        pool = high.copy()

    # Weather flavor (optional nudges, not mandates)
    if weather == "rainy":
        pool.append(
            "Something cozy indoors — maybe a film or a craft you've missed"
        )
        pool.append("Listening to the rain while you rest or journal")
    elif weather == "sunny":
        pool.append(
            "Opening a window or sitting outside briefly if that feels nice"
        )
    else:
        pool.append("A change of room or light, just to reset your eyes")

    # Mood: swap in tone-appropriate extras (still suggestions)
    mood_extras: dict[str, list[str]] = {
        "tired": [
            "Closing your eyes for a bit without trying to sleep",
            "A very small task, then permission to stop",
        ],
        "focused": [
            "One meaningful task with your phone out of reach",
            "Reviewing your week in three bullet points — no pressure to act",
        ],
        "unmotivated": [
            "Lying down and naming three neutral facts about the room",
            "Putting on clothes you like, even if you stay in",
        ],
        "good": [
            "Sharing a kind message with someone you appreciate",
            "Doing something playful for a few minutes",
        ],
        "calm": [
            "Five minutes of slow breathing or stretching",
            "Noticing three sounds around you, without judging them",
        ],
    }
    pool.extend(mood_extras.get(mood, mood_extras["calm"]))

    random.shuffle(pool)
    # Unique while preserving order
    seen: set[str] = set()
    unique: list[str] = []
    for s in pool:
        if s not in seen:
            seen.add(s)
            unique.append(s)

    n = random.randint(3, 6)
    suggestions = unique[:n]
    if len(suggestions) < 3:
        filler = [
            "Drinking water and noticing how that feels",
            "Stepping outside or to a window for a breath of fresh air",
            "Writing one line about how today actually feels",
        ]
        for f in filler:
            if len(suggestions) >= 3:
                break
            if f not in suggestions:
                suggestions.append(f)

    reflections: dict[str, str] = {
        "tired": "🌙 However today lands, you're allowed to move slowly. Small counts.",
        "focused": "📌 Pick what matters to you — there's no scorecard on a day off.",
        "unmotivated": "💙 Low momentum is information, not failure. Gentle is still progress.",
        "good": "✨ Nice that you're feeling a bit lighter — savor it without chasing more.",
        "calm": "🌿 A soft day can still be full. There's nothing you have to prove.",
    }
    reflection = reflections.get(mood, reflections["calm"])

    grocery_list: list[str] | None = None
    if any(_suggestion_mentions_shopping(s) for s in suggestions):
        grocery_list = [
            "Something fresh you'd actually enjoy",
            "A pantry staple you're low on",
            "A small treat for later",
        ]

    return {
        "suggestions": suggestions,
        "reflection": reflection,
        "grocery_list": grocery_list,
        "meta": {"energy": energy, "mood": mood, "weather": weather},
    }


def run_cli() -> None:
    print("\n🌤️ Day Off Planner\n")
    energy = input("Energy level (low/medium/high): ").lower()
    mood = input(
        "Mood (tired/focused/unmotivated/good/calm): "
    ).lower()
    weather = get_weather()
    print(f"\nDetected weather: {weather}\n")
    data = generate_suggestions(energy, mood, weather)
    print("Ideas you might consider (pick what fits — skip the rest):\n")
    for t in data["suggestions"]:
        print(f"• {t}")
    print(f"\n{data['reflection']}\n")
    if data["grocery_list"]:
        print("If shopping is on your mind, maybe a short list:\n")
        for g in data["grocery_list"]:
            print(f"  – {g}")


if __name__ == "__main__":
    run_cli()
    sys.exit(0)
