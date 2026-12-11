# MWS Ultron: step-by-step tutorial

This guide takes you from download to your first spoken market answer. It takes about 10 minutes.

▶ Prefer to watch first? **[Demo video (2 min)](video/MWS-Ultron-demo.mp4)**

---

## 1. What you need

- A Mac with **Apple Silicon** (M1, M2, M3, M4 or newer). Speech recognition runs on the Mac's own chip.
- **macOS 14** or later.
- **Python 3.12**. Check it in Terminal:
  ```bash
  python3 --version
  ```
  If it is missing, install it from [python.org](https://www.python.org/downloads/macos/).
- An internet connection for market data and voices.

## 2. Download

**Option A, with git:**
```bash
git clone https://github.com/<your-username>/MWS-Ultron.git
cd MWS-Ultron
```

**Option B, without git:** on the GitHub page click **Code → Download ZIP**, unzip it, then open Terminal in that folder:
```bash
cd ~/Downloads/MWS-Ultron-main
```

## 3. First start

```bash
zsh start.sh
```

The first run takes a few minutes. It:
1. creates a private Python environment in `.venv/`,
2. installs the packages from `requirements.txt`,
3. starts ULTRON.

The first time you speak, ULTRON also downloads its Hinglish Whisper speech model, once.

When ULTRON is running, an **U** appears in the menu bar. Nothing shows at the top of the screen yet; that is normal.

## 4. Open it: tap ⌥ Option

Tap the **left ⌥ Option key** once, without holding it. The panel drops down from the top of the screen:

![Ready](screenshots/01-notch-ready.png)

- **Tap ⌥ Option again** (or tap the orb) and speak your question.
- Or **type** into the box at the bottom.
- Or click one of the quick buttons: *Market update*, *Mera chart padho*, *Top gainers*, *Sona kitna hai?*, *Global market*.

## 5. Allow permissions

Open the **⋯ menu → shield icon** to see what ULTRON is allowed to do:

![Permissions](screenshots/05-permissions.png)

| Permission | Why it is needed |
|---|---|
| **Microphone** | To hear you when you tap ⌥ Option, the mic button or the orb. |
| **Screen Recording** | So you can say "mera chart padho" and it reads the chart on your screen. |
| **Accessibility** | So the ⌥ Option tap works in every app. |

Click **Open Settings** next to a permission, switch it on in System Settings, then come back. ULTRON notices the change by itself and shows "permission granted ✓". If macOS asks, restart ULTRON once.

## 6. Ask your first question

Try any of these, by voice or typed:

- "Nifty ka market update do"
- "Sona kitna hai?"
- "Top gainers batao"
- "Reliance ka view kya hai?"
- "Bank Nifty support resistance"
- "Global market kaisa hai?"

ULTRON speaks the answer and shows a card with the price, trend, RSI and key levels:

![Answer](screenshots/02-answer-card.png)

## 7. Choose a voice (ULTRON or FRIDAY)

**⋯ menu → sound-bars icon** opens the voice library: 40 voices.

![Voices](screenshots/03-voice-library.png)

- **MALE · ULTRON**: 20 deep voices (Ultron Prime, Abyss, Titan, Monolith, …). The assistant is called **ULTRON**.
- **FEMALE · FRIDAY**: 20 voices. The assistant is called **FRIDAY** everywhere: panel, menu bar and Trade Room.
- **Click any voice** to hear a demo line. Your choice is saved.

![FRIDAY mode](screenshots/08-friday-female-voice.png)

## 8. Pick a language

The **EN / HI** button in the ⋯ menu sets the reply language. With **English** picked, ULTRON always replies in English, even if you ask in Hindi.

## 9. Change the orb's look

**⋯ menu → looks icon**: over 50 orb styles (Atom, Galaxy, Nebula, Particle Sphere, Liquid Metal, …).

![Looks](screenshots/04-orb-looks.png)

## 10. Trade Room (full screen)

Say **"Trade Room kholo"**, or click the full-screen icon in the ⋯ menu.

![Trade Room](screenshots/06-trade-room.png)

- **Left:** market mood, and indices (Nifty, Bank Nifty, Sensex, VIX, Gift Nifty, gold, crude, USD/INR, S&P 500).
- **Top tape:** PCR, max pain, OI walls, ATM IV.
- **Right:** live charts.
- **Centre:** the orb. Just talk while **LIVE** is on.
- **Layouts:** use the ‹ › arrows next to the layout name, or **Customise** to build your own. Star a layout as your favourite, and "Trade Room kholo" opens it directly.
- **Themes:** the palette icon opens 77 backgrounds, ring styles and colours.

![Themes](screenshots/07-trade-room-themes.png)

- **Esc** closes the Trade Room.

## 11. More than one monitor

ULTRON opens on **the screen your mouse is on**. Move the mouse to another monitor and tap ⌥ Option: the panel and the Trade Room open there, sized to that screen.

## 12. Optional: smarter open questions

The market answers are built in. For open questions ("explain options Greeks", "what is a QIP?") ULTRON can use an AI engine. You need **no API key** for this:

- **Claude Code login (recommended):** if the `claude` command is installed and signed in on your Mac, ULTRON uses it.
- **Your own API key:** put it in `~/Library/Application Support/Friday/.env`:
  ```
  ANTHROPIC_API_KEY=your-key-here
  ```
  This file is outside the project folder, so it is never uploaded to GitHub.

## 13. Optional: build a real Mac app

To get a `ULTRON.app` you can keep in the Dock:
```bash
.venv/bin/pip install py2app
.venv/bin/python setup.py py2app -A
cp -R dist/ULTRON.app ~/Desktop/
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Nothing happens when I tap ⌥ Option | Allow **Accessibility** (step 5), then restart ULTRON. Or click the **U** in the menu bar → Open. |
| It can't hear me | Allow **Microphone**. Check your input device in System Settings → Sound. |
| "Mera chart padho" doesn't work | Allow **Screen Recording**, then restart ULTRON. |
| The voice sounds plain or robotic | The neural voice needs internet. Without it, ULTRON uses the macOS voice. |
| It says "already running" | Quit the other copy from the menu bar (**U → Quit ULTRON**). |
| Logs | `~/Library/Application Support/Friday/app.log` |

---

*ULTRON is an information tool, not investment advice.*
