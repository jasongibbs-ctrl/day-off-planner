# day-off-planner

Day Off Planner — a small Flask app that turns a 2-question chat (mood +
energy) into a hand-written day type, an interpretation sentence, and a
3-section plan. The previous suggestions / habit-tracking systems have been
removed; live weather is still shown in the header for ambient context but
does not influence the plan.

## Run locally

```bash
python3 app.py
```

Then visit http://127.0.0.1:5050 (port set in `app.py`).

## Routes

The user flow is **hero → chat → my day**:

- `GET /` — hero / front door. Single CTA into the conversation.
- `GET /start` — chat-style planner (mood, energy, live weather header).
- `GET /my-day` — execution view of the latest plan; reads from `sessionStorage`.
- `GET /api/weather` — JSON snapshot from wttr.in.
- `POST /api/plan` — input `{mood, energy}` → `{inputs, day_type, interpretation, plan}`.

### `POST /api/plan` contract

- `mood`: one of `low | neutral | good | stressed` (anything else → `neutral`).
- `energy`: one of `low | medium | high` (anything else → `medium`).
- Response:

  ```json
  {
    "inputs":         { "mood": "...", "energy": "..." },
    "day_type":       "Reset Day",
    "interpretation": "One sentence about what you actually need today.",
    "plan": {
      "morning":   ["...", "..."],
      "afternoon": ["...", "..."],
      "evening":   ["...", "..."]
    }
  }
  ```

  Every section has at most 2 bullets. The 12 (mood × energy) cells are
  hand-written in `day_off_planner.py::_DAY_MATRIX`.

## Deploy on [Fly.io](https://fly.io)

1. Install the [Fly CLI](https://fly.io/docs/hands-on/install-flyctl/) and run `fly auth login`.
2. If the name `day-off-planner` is already taken on Fly, either edit `app` in `fly.toml` or run `fly apps create your-unique-name` and set `app` to match.
3. From this directory:

```bash
fly deploy
```

4. Open the URL Fly prints (HTTPS). The app needs outbound network access for wttr.in (enabled by default).

Optional: `fly scale memory 512` if you change VM size in the dashboard.
