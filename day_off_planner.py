"""
Day Off Planner — weather helpers and a simple rule-based day planner.
The earlier suggestion / habit-nudge engine has been removed; this module now
fetches a live weather snapshot and produces a structured morning/afternoon/
evening plan from mood + energy + weather.
"""

from __future__ import annotations

import sys
from typing import Any

import requests


_DAY_MATRIX: dict[tuple[str, str], dict[str, Any]] = {
    ("low", "low"): {
        "day_type": "Reset Day",
        "interpretation": "You need restoration, not pressure — give today permission to be small.",
        "plan": {
            "morning": [
                "Stay in bed a little longer — no alarm shame",
                "Warm drink first, screens after",
            ],
            "afternoon": [
                "Move one thing from floor to where it belongs, then stop",
                "Wrap up in something soft and do nothing on purpose",
            ],
            "evening": [
                "Pick comfort food over impressive food",
                "Lights low, bed early — tomorrow doesn't need a plan",
            ],
        },
    },
    ("low", "medium"): {
        "day_type": "Gentle Restart",
        "interpretation": "You're tender but not depleted — soft motion will lift you, not hard tasks.",
        "plan": {
            "morning": [
                "Slow shower, fresh clothes, quiet music",
                "Make yourself something hot to eat",
            ],
            "afternoon": [
                "Step outside for 10 minutes — no destination required",
                "One small thing that's been on your mind, then put it down",
            ],
            "evening": [
                "Re-watch something you already love",
                "Write one line about anything that felt okay today",
            ],
        },
    },
    ("low", "high"): {
        "day_type": "Redirect the Energy",
        "interpretation": "You have fuel but a heavy heart — let the body move so the mind can settle.",
        "plan": {
            "morning": [
                "Walk, stretch, or dance for 15 minutes before screens",
                "Eat a real breakfast — no skipping",
            ],
            "afternoon": [
                "Pick a physical task: clean a room, cook, garden — let the body lead",
                "Save messages and decisions for tomorrow",
            ],
            "evening": [
                "Be around water — bath, shower, river, ocean — whatever's near",
                "Get to bed earlier than usual",
            ],
        },
    },
    ("neutral", "low"): {
        "day_type": "Slow Stability",
        "interpretation": "You're not low, just unhurried — keep today gentle and undramatic.",
        "plan": {
            "morning": [
                "Easy breakfast at an easy pace",
                "One quiet ritual: tea, a chapter, a stretch",
            ],
            "afternoon": [
                "Run one errand or do one tidy task — just to feel functional",
                "Sit somewhere you don't usually sit for 20 minutes",
            ],
            "evening": [
                "A simple meal, made or ordered with intention",
                "Put the day down at a reasonable hour",
            ],
        },
    },
    ("neutral", "medium"): {
        "day_type": "Balanced Day",
        "interpretation": "You have steady ground today — a little structure will go a long way.",
        "plan": {
            "morning": [
                "Get outside before 11 AM, even briefly",
                "Knock out one small thing that's been waiting",
            ],
            "afternoon": [
                "Pick the next most useful task — 45-minute timer, then real break",
                "After: walk, snack, or sit with no input",
            ],
            "evening": [
                "Cook or share a meal — in person or by phone",
                "20 minutes of something that's just yours",
            ],
        },
    },
    ("neutral", "high"): {
        "day_type": "Productive Momentum",
        "interpretation": "You have energy and clarity — pick the right thing and ride the wave.",
        "plan": {
            "morning": [
                "Move first — workout, walk, or a brisk start",
                "Pick the day's main project, set a 90-minute focused block",
            ],
            "afternoon": [
                "Close one thing fully — don't leave it half-done",
                "Switch modes: errand, social call, or something hands-on",
            ],
            "evening": [
                "Something restorative even though you have energy left",
                "Note one thing from today you're quietly proud of",
            ],
        },
    },
    ("good", "low"): {
        "day_type": "Easy Enjoyment",
        "interpretation": "You feel good and you don't have to chase more — enjoy what's already here.",
        "plan": {
            "morning": [
                "Linger over coffee or breakfast — savor instead of rush",
                "Pick music or light that makes the room feel good",
            ],
            "afternoon": [
                "One small thing you've been looking forward to — book, bath, snack run",
                "Slow walk somewhere pretty if it's available",
            ],
            "evening": [
                "A favorite meal with no productivity attached",
                "Early wind-down with something that makes you smile",
            ],
        },
    },
    ("good", "medium"): {
        "day_type": "Feel-Good Flow",
        "interpretation": "You're in a generous mood — share a little of it with future-you and the people who matter.",
        "plan": {
            "morning": [
                "Get outside — coffee walk, market run, or a real breakfast",
                "30 minutes on something creative or playful",
            ],
            "afternoon": [
                "Reach out to one person you actually want to talk to",
                "Do one thing that makes your future self thank you",
            ],
            "evening": [
                "Cook a little nicer than usual, or try somewhere new",
                "End the day on the same feeling you started with",
            ],
        },
    },
    ("good", "high"): {
        "day_type": "Maximize Day",
        "interpretation": "Everything's lined up — go after the day instead of waiting on it.",
        "plan": {
            "morning": [
                "Workout or long walk — use the energy first",
                "Commit to one ambitious thing for today (project, outing, trip)",
            ],
            "afternoon": [
                "Go big on the main thing — keep momentum, batch related tasks",
                "Set up something social or experiential for tonight",
            ],
            "evening": [
                "Do the social or active plan, fully present",
                "Lay out tomorrow lightly so this energy compounds",
            ],
        },
    },
    ("stressed", "low"): {
        "day_type": "Decompression Day",
        "interpretation": "Your system is overworked and undercharged — today is for shrinking the demand on yourself.",
        "plan": {
            "morning": [
                "Stay off email and news for the first hour",
                "Slow breathing, warm shower, eat something simple",
            ],
            "afternoon": [
                "ONE thing only — set a 20-minute timer, stop after",
                "Lie down or sit somewhere green for 15 minutes, no phone",
            ],
            "evening": [
                "Comfort food and a low-stimulation show",
                "Aim for sleep an hour earlier than normal",
            ],
        },
    },
    ("stressed", "medium"): {
        "day_type": "Controlled Reset",
        "interpretation": "You have enough to function but not enough to push — move one piece, then breathe.",
        "plan": {
            "morning": [
                "Write down what's actually weighing on you — one page, then close it",
                "Real breakfast, water before caffeine",
            ],
            "afternoon": [
                "Pick the ONE thing that would lower stress most if it was done — do that, nothing else",
                "Long walk after, even just around the block",
            ],
            "evening": [
                "Hot shower or bath, no decisions after 8 PM",
                "Sleep prep: phone in another room",
            ],
        },
    },
    ("stressed", "high"): {
        "day_type": "Controlled Release",
        "interpretation": "You have energy, but it's pacing back and forth — give it a finish line so it doesn't burn you.",
        "plan": {
            "morning": [
                "Hard physical movement — run, gym, or a fast walk",
                "Cold water on the face, or a cold finish to your shower",
            ],
            "afternoon": [
                "Do the thing you've been avoiding — set a finish line, then close it",
                "20-minute walk after to come down",
            ],
            "evening": [
                "Quiet dinner, no screens for the last hour",
                "Slow stretch or breathing before bed",
            ],
        },
    },
}


def generate_day_plan(mood: str, energy: str) -> dict[str, Any]:
    """
    Map (mood, energy) → a hand-written day type, an interpretation sentence,
    and a 3-section plan with at most 2 bullets per section. Falls back to
    Balanced Day if the pair is unrecognized; the api layer normalizes inputs
    so this branch is a safety net, not a routine code path.
    """
    entry = _DAY_MATRIX.get((mood, energy)) or _DAY_MATRIX[("neutral", "medium")]
    return {
        "day_type": entry["day_type"],
        "interpretation": entry["interpretation"],
        "plan": entry["plan"],
    }


def _fahrenheit_from_celsius_str(c_str: str) -> str | None:
    """Whole °F for display when wttr omits temp_F / FeelsLikeF."""
    if not c_str or not str(c_str).strip():
        return None
    try:
        c = float(str(c_str).strip())
        return str(round(c * 9.0 / 5.0 + 32.0))
    except ValueError:
        return None


def get_weather_snapshot() -> dict[str, Any]:
    """
    Live wttr.in snapshot used by /api/weather and the page header.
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

        temp_f = str(cc.get("temp_F") or cc.get("TempF") or "").strip() or None
        if not temp_f:
            temp_f = _fahrenheit_from_celsius_str(temp_c)

        feels_f = str(cc.get("FeelsLikeF") or "").strip() or None
        if not feels_f:
            feels_f = _fahrenheit_from_celsius_str(feels)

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
            "temp_c": temp_c or None,
            "feels_like_c": feels or None,
            "temp_f": temp_f,
            "feels_like_f": feels_f,
            "location": location,
        }
    except Exception:
        return {
            "ok": False,
            "code": "unknown",
            "summary": "Could not load weather",
            "temp_c": None,
            "feels_like_c": None,
            "temp_f": None,
            "feels_like_f": None,
            "location": None,
        }


def run_cli() -> None:
    snap = get_weather_snapshot()
    print("\nDay Off Planner — weather snapshot\n")
    if not snap.get("ok"):
        print("Could not load weather right now.")
        return
    parts = [str(snap.get("summary") or "Weather")]
    if snap.get("temp_f"):
        parts.append(f"{snap['temp_f']}°F")
    if snap.get("location"):
        parts.append(str(snap["location"]))
    print(" · ".join(parts))


if __name__ == "__main__":
    run_cli()
    sys.exit(0)
