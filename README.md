# MWS Ultron

**A voice market assistant that lives at the top of your Mac.** Tap **⌥ Option**, ask about the Indian market in Hindi, Hinglish or English, and ULTRON answers out loud with live numbers, a chart card and the levels that matter. Say **"Trade Room kholo"** and the whole screen turns into a live market dashboard.

Built for **Markets with Sanjeevv (MWS)**.

[![Watch the demo](docs/screenshots/00-video-poster.png)](docs/video/MWS-Ultron-demo.mp4)

▶ **[Watch the 2-minute screen recording](docs/video/MWS-Ultron-demo.mp4)** (notch, answers, voice library, looks, permissions, Trade Room, themes and FRIDAY mode)

---

## What it does

| | |
|---|---|
| 🎙️ **Talk to it** | Tap ⌥ Option (or the orb) and speak. Speech is turned into text **on your Mac** with Whisper (MLX), so your audio never leaves it. |
| 📈 **Market answers** | Nifty, Bank Nifty, Sensex, stocks, gold, crude, USD/INR, global markets, top gainers and losers, with trend, RSI, support and resistance on a chart card. |
| 🗣️ **40 voices** | 20 male voices (the name becomes **ULTRON**) and 20 female voices (the name becomes **FRIDAY**). Click a voice to hear a demo line. |
| 🌐 **Language lock** | Pick English or Hindi in the panel. With English picked, it replies in English even when you speak Hindi. |
| 🖥️ **Trade Room** | A full-screen live dashboard: indices, market mood, breadth, FII/DII, option-chain stats, charts, and 77 animated backgrounds. Press **Esc** to leave. |
| 🧭 **Any monitor** | The notch and the Trade Room open on whichever screen your mouse is on, sized to that screen. |
| 🙈 **Stays out of the way** | Nothing at the top of the screen until you tap ⌥ Option. |

## Screenshots

| Ready | Answer with chart card |
|---|---|
| ![Ready](docs/screenshots/01-notch-ready.png) | ![Answer](docs/screenshots/02-answer-card.png) |

| Voice library (40 voices) | Orb looks |
|---|---|
| ![Voices](docs/screenshots/03-voice-library.png) | ![Looks](docs/screenshots/04-orb-looks.png) |

**Trade Room (full screen)**
![Trade Room](docs/screenshots/06-trade-room.png)

**Trade Room themes: 77 backgrounds, ring styles, colours**
![Themes](docs/screenshots/07-trade-room-themes.png)

**Female voice selected: the name changes to FRIDAY everywhere**
![FRIDAY Trade Room](docs/screenshots/09-friday-trade-room.png)

## Quick start

You need: a Mac with Apple Silicon (M1 or newer), macOS 14 or later, and Python 3.12.

```bash
git clone https://github.com/<your-username>/MWS-Ultron.git
cd MWS-Ultron
zsh start.sh
```

On the first run, `start.sh` creates a virtual environment, installs everything from `requirements.txt` and then starts ULTRON. After that, the same command starts it straight away.

👉 **Full step-by-step guide with pictures: [docs/TUTORIAL.md](docs/TUTORIAL.md)**

## No API key needed

This repo contains **no API keys, passwords or tokens**. Everything that needs one is optional and stays on your own Mac:

- **Market data** comes from free public sources. No key is needed.
- **Voice** uses free Microsoft Edge neural voices, with the built-in macOS voices as a fallback. No key is needed.
- **Open questions** (anything outside the built-in market answers) can use one of these:
  - your own **Claude Code** login (`claude` command), which needs no API key,
  - **or** your own key, saved in `~/Library/Application Support/Friday/.env`, a file that is outside this folder and never uploaded.
- **Broker (Angel One)** is optional. The login details you type into the app are saved only on your Mac.

## Run the tests

```bash
.venv/bin/python -m pytest -q tests
```

## Project layout

```
friday/        the app: notch UI, Trade Room, brain, voice, voices, market data
marketnotch/   market engines: charts, indicators, market strength, alerts
tests/         test suite
tools/         helper scripts (app icon, looks renderer)
assets/        app icon
docs/          tutorial, screenshots and the demo video
setup.py       builds ULTRON.app with py2app
start.sh       one command to set up and start
```

> The Python package is still named `friday`, its original name. The app shows **ULTRON** or **FRIDAY** depending on the voice you pick.

## Disclaimer

ULTRON is an information tool, not investment advice. Market data can be delayed or wrong. Do your own research before you trade.
