"""Flask app: Day Off Planner — mood + energy → day type, interpretation, plan."""

from flask import Flask, jsonify, render_template, request

from day_off_planner import generate_day_plan, get_weather_snapshot

app = Flask(__name__)

ALLOWED_MOODS = {"low", "neutral", "good", "stressed"}
ALLOWED_ENERGIES = {"low", "medium", "high"}


def _normalize(value: str, allowed: set[str], default: str) -> str:
    v = (value or "").strip().lower()
    return v if v in allowed else default


@app.route("/")
def hero():
    """Front door — sets the tone before the conversation starts."""
    return render_template("hero.html")


@app.route("/start")
def start():
    """The chat-style planner where mood + energy are gathered."""
    return render_template("index.html")


@app.route("/my-day")
def my_day():
    """Execution view of the latest plan; hydrates from sessionStorage on the client."""
    return render_template("my_day.html")


@app.route("/api/weather")
def weather():
    """Live weather snapshot used by the page header."""
    return jsonify(get_weather_snapshot())


@app.route("/api/plan", methods=["POST"])
def plan():
    """
    Pure mood × energy → {day_type, interpretation, plan, inputs}. Weather is
    intentionally not consulted here; the planner's contract is that the day
    type is chosen by emotional + physical state, not the sky.
    """
    data = request.get_json(silent=True) or {}
    mood = _normalize(str(data.get("mood", "")), ALLOWED_MOODS, "neutral")
    energy = _normalize(str(data.get("energy", "")), ALLOWED_ENERGIES, "medium")
    result = generate_day_plan(mood, energy)
    return jsonify(
        {
            "inputs": {"mood": mood, "energy": energy},
            "day_type": result["day_type"],
            "interpretation": result["interpretation"],
            "plan": result["plan"],
        }
    )


if __name__ == "__main__":
    # 5000 is often taken on macOS (e.g. AirPlay Receiver); 5050 is a safe default.
    app.run(debug=True, host="127.0.0.1", port=5050)
