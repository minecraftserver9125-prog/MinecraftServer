# Discord Bot Setup Guide

## Step 1: Create Discord Application

1. Go to https://discord.com/developers/applications
2. Click "New Application"
3. Name it "Minecraft Server Bot"
4. Go to "Bot" tab → Click "Add Bot"
5. Under TOKEN, click "Copy" → Save somewhere safe

## Step 2: Configure Bot Permissions

1. Go to "OAuth2" → "URL Generator"
2. Select scopes:
   - ☑️ `bot`
   - ☑️ `applications.commands`

3. Select permissions:
   - ☑️ Send Messages
   - ☑️ Embed Links
   - ☑️ Read Message History

4. Copy generated URL → Open in browser
5. Select your Discord server → Authorize

## Step 3: Setup Environment

```bash
cd discord-bot
cp .env.example .env
```

Edit `.env` with your Discord token:
```
DISCORD_TOKEN="YOUR_BOT_TOKEN_HERE"
CODESPACE_NAME="congenial-potato-jrj64wg76wp53j67v"
REPO_PATH="/workspaces/MinecraftServer"
```

## Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 5: Run the Bot

**Option A: Local Terminal**
```bash
python bot.py
```

**Option B: Background (Keep Running)**
```bash
nohup python bot.py > bot.log 2>&1 &
```

**Option C: In Codespace**
```bash
# In a separate Codespace terminal
cd /workspaces/MinecraftServer/discord-bot
python bot.py
```

## Step 6: Test Commands

In your Discord server, try:
- `/startserver` - Start the Minecraft server
- `/serverstatus` - Check if server is running
- `/serverlogs` - View recent server logs

## Troubleshooting

**Bot not responding:**
- Check bot is online in Discord (green dot)
- Run `/` to see if bot commands appear
- Check bot permissions in server

**`gh` command not found:**
- Requires GitHub CLI (`gh`) installed
- In Codespace, it's already available
- On local machine: https://cli.github.com/

**Cannot SSH to Codespace:**
- Run: `gh auth login`
- Verify Codespace name: `gh codespace list`
- Check GitHub token has `codespace` scope

## Keep Bot Running 24/7

Use a process manager like `screen` or `tmux`:

```bash
# Using screen
screen -S minecraft-bot
cd discord-bot && python bot.py

# Detach: Ctrl+A then D
# Reattach: screen -r minecraft-bot
```

Or deploy to a free service:
- Railway.app (free tier)
- Replit.com (free Python hosting)
- Heroku (limited free tier)

## Commands Reference

| Command | Description |
|---------|-------------|
| `/startserver` | Start the Minecraft server |
| `/serverstatus` | Check if server is online |
| `/serverlogs` | View last 10 log lines |

Enjoy! 🎮
