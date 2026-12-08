# WavePlus Solvers — Discord AI Homework Bot

## Setup

### 1 — Install Python
Download Python 3.11+ from https://python.org. Tick "Add to PATH".

### 2 — Install dependencies
```
pip install -r requirements.txt
```

### 3 — Create .env
Copy `.env.example` to `.env` and fill in:
```
DISCORD_TOKEN=your_bot_token
GEMINI_API_KEY=your_gemini_key
TRIAL_QUESTIONS=10
SESSION_TIMEOUT_MINUTES=30
```

Get your Gemini key free at https://aistudio.google.com/app/apikey

### 4 — Discord bot setup
1. Go to https://discord.com/developers/applications
2. Create application → Bot → Reset Token → copy it
3. Enable: Message Content Intent, Server Members Intent
4. OAuth2 → URL Generator → scopes: bot, applications.commands
5. Permissions: Send Messages, Embed Links, Read Message History, Use Slash Commands
6. Invite bot to your server

### 5 — Run
```
python main.py
```

## Commands
| Command       | Description                        |
|---------------|------------------------------------|
| /homework     | Open the main WavePlus panel       |
| /maths        | Open Maths assistant               |
| /science      | Open Science assistant             |
| /reading      | Open Reading assistant             |
| /settings     | Open your settings                 |
| /help         | Get help                           |
| /status       | View session and trial status      |
| /clear        | Clear conversation history         |
| /newquestion  | Start a fresh question             |

## Hosting (free options)
- **Railway.app** — free tier, runs Python bots, easy deploy
- **Render.com** — free background worker
- **fly.io** — free tier
- **Your own PC** — just leave `python main.py` running

## Note on BotGhost
BotGhost cannot run custom Python bots. Use Railway or Render instead.
Both are free, take 5 minutes to set up, and need no coding.
