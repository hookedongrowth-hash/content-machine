# Content machine

One place that builds and uploads SeasonCurve, Simply Explained and Viral Lab. DTA is refused on purpose: it uses James's voice and club material, stays unlisted, and needs his approval.

**How it runs.** Claude writes an episode and pushes it here. GitHub draws it, voices it, checks it and uploads it as private. Nothing runs on the Mac.

| Folder | What is in it |
|---|---|
| `episodes/<channel>/<name>/` | `episode.json` (script, sources) and `scenes.py` (the drawing) |
| `state/` | What happened to each video. `"stop": true` keeps one private, `"go": true` schedules one |
| `stats/` | Weekly numbers and breakout videos |
| `channels.json` | Voice, limits and publishing mode per channel |
| `PLAYBOOK.md` | How Claude makes an episode |

## Publishing mode
`"publish": "private"` uploads and waits for a go. `"publish": "veto"` goes public at 17:31 Brussels, at least 24 hours later, one a day per channel, unless stopped. All channels start on private.

## Setup, once
1. Google Cloud: new project, switch on **YouTube Data API v3**, set up the consent screen, then create a **Desktop app** sign-in client and download its file. Move the app from Testing to **In production**, or the keys die after 7 days.
2. On your own computer, once per channel: `python3 tools/get_key.py client_secret.json`. It prints the channel ID and a secret key.
3. GitHub > Settings > Secrets and variables > Actions. Add `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_SEASONCURVE`, `YT_REFRESH_SIMPLY`, `YT_REFRESH_VIRAL`. Never paste these into a chat.
4. Put the channel IDs (not secret) in `channels.json`.

This repository is public, so scripts are visible. Never commit club files, player names or keys.

## Try it locally
`pip install -r requirements.txt`, install FFmpeg, then `python3 -m engine.build viral-lab/packing-light`.

Voice: Kokoro (Apache 2.0). Fonts: Fredoka and Patrick Hand (SIL Open Font License). Drawings and sound effects are made in code.
