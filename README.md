# day-off-planner

Chat-style day-off planner (Flask + live weather). Run locally with `python3 app.py` (see `app.py` for port).

## Deploy on [Fly.io](https://fly.io)

1. Install the [Fly CLI](https://fly.io/docs/hands-on/install-flyctl/) and run `fly auth login`.
2. If the name `day-off-planner` is already taken on Fly, either edit `app` in `fly.toml` or run `fly apps create your-unique-name` and set `app` to match.
3. From this directory:

```bash
fly deploy
```

4. Open the URL Fly prints (HTTPS). The app needs outbound network access for wttr.in (enabled by default).

Optional: `fly scale memory 512` if you change VM size in the dashboard.