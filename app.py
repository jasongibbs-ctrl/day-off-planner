"""Flask app: chat UI for Day Off Planner (uses day_off_planner + requests weather)."""

from flask import Flask, jsonify, render_template, request

from day_off_planner import generate_suggestions, get_weather, get_weather_snapshot

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/weather")
def weather():
    """Live weather for the header (same source as suggestions — no user pick)."""
    return jsonify(get_weather_snapshot())


@app.route("/api/plan", methods=["POST"])
def plan():
    data = request.get_json(silent=True) or {}
    energy = data.get("energy", "medium")
    mood = data.get("mood", "calm")
    weather = get_weather()
    result = generate_suggestions(energy, mood, weather)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
