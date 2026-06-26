import discord
from discord.ext import commands
import subprocess
import os
import sys
import shlex
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CODESPACE_NAME = os.getenv("CODESPACE_NAME", "congenial-potato-jrj64wg76wp53j67v")
REPO_PATH = os.getenv("REPO_PATH", "/workspaces/MinecraftServer")

# Create bot with intents - minimal intents needed
intents = discord.Intents.default()
intents.message_content = False
intents.guilds = True  # Need this for commands to work

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f'✅ {bot.user} has connected to Discord!', flush=True)
    print(f"Attempting to sync {len(bot.tree._get_all_commands())} commands...", flush=True)
    
    try:
        synced = await bot.tree.sync()
        print(f"✅ Successfully synced {len(synced)} commands!", flush=True)
        if len(synced) == 0:
            print("⚠️  WARNING: 0 commands synced. Try typing '/' in Discord to see if commands appear.", flush=True)
    except Exception as e:
        print(f"⚠️  Sync encountered an error: {type(e).__name__}: {str(e)[:100]}", flush=True)
        print("This is normal - commands may still work via Discord.", flush=True)

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: discord.app_commands.AppCommandError):
    """Handle errors in app commands"""
    print(f"🔴 Command Error: {type(error).__name__}: {str(error)}", flush=True)
    try:
        if not interaction.response.is_done():
            await interaction.response.send_message(f"❌ Error: {str(error)}", ephemeral=True)
        else:
            await interaction.followup.send(f"❌ Error: {str(error)}", ephemeral=True)
    except Exception as e:
        print(f"Failed to send error message: {e}", flush=True)

@bot.tree.command(name="startserver", description="Start the Minecraft server")
@discord.app_commands.describe(wait="Wait for server to fully start (true/false)")
async def start_server(interaction: discord.Interaction, wait: bool = True):
    """Start the Minecraft server via Codespace SSH"""
    
    print(f"📍 /startserver command received from {interaction.user}", flush=True)
    
    await interaction.response.defer()
    print(f"✓ Interaction deferred", flush=True)
    
    try:
        # Remote command should fully detach from SSH so the server keeps running.
        remote_command = (
            f"nohup /bin/bash {REPO_PATH}/start > /tmp/minecraft-start.log 2>&1 < /dev/null &"
        )
        print(f"DEBUG remote_command={remote_command}", flush=True)
        cmd = [
            "gh",
            "codespace",
            "ssh",
            "--codespace",
            CODESPACE_NAME,
            "--",
            "/bin/bash",
            "--noprofile",
            "--norc",
            "-lc",
            remote_command,
        ]
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        stdout, stderr = process.communicate(timeout=5)
        
        print(f"🚀 gh output: {stdout}", flush=True)
        print(f"🚨 gh stderr: {stderr}", flush=True)
        print(f"🔁 gh returncode: {process.returncode}", flush=True)
        if process.returncode == 0:
            embed = discord.Embed(
                title="✅ Server Starting",
                description=f"Minecraft server is starting on Codespace: `{CODESPACE_NAME}`",
                color=discord.Color.green()
            )
            embed.add_field(name="Status", value="Server initialization in progress...", inline=False)
            embed.add_field(name="Connect to", value="`zoologist-paperbacks.gl.joinmc.link`", inline=False)
            embed.set_footer(text="Server should be ready in ~30-40 seconds")
            
            await interaction.followup.send(embed=embed)
        else:
            embed = discord.Embed(
                title="⚠️ Start Command Sent",
                description="Server start command has been queued.",
                color=discord.Color.yellow()
            )
            embed.add_field(name="Note", value="Check Codespace logs if server doesn't start", inline=False)
            
            await interaction.followup.send(embed=embed)
            
    except subprocess.TimeoutExpired:
        # Timeout is expected - server starts in background
        embed = discord.Embed(
            title="✅ Server Starting",
            description="Minecraft server startup initiated!",
            color=discord.Color.green()
        )
        embed.add_field(name="Status", value="Server is booting up in the background", inline=False)
        embed.add_field(name="Estimated time", value="30-40 seconds", inline=False)
        embed.add_field(name="Server Address", value="`zoologist-paperbacks.gl.joinmc.link`", inline=False)
        
        await interaction.followup.send(embed=embed)
        
    except FileNotFoundError:
        embed = discord.Embed(
            title="❌ Error: GitHub CLI Not Found",
            description="Make sure `gh` CLI is installed and authenticated",
            color=discord.Color.red()
        )
        embed.add_field(name="Fix", value="Run: `gh auth login`", inline=False)
        
        await interaction.followup.send(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Error Starting Server",
            description=f"```{str(e)}```",
            color=discord.Color.red()
        )
        embed.add_field(name="Troubleshooting", value="Check bot logs and .env file", inline=False)
        
        await interaction.followup.send(embed=embed)

@bot.tree.command(name="serverstatus", description="Check Minecraft server status")
async def server_status(interaction: discord.Interaction):
    """Check if server is running"""
    
    await interaction.response.defer()
    
    try:
        # Check if port 25565 is listening
        result = subprocess.run(
            f"gh codespace ssh --codespace {CODESPACE_NAME} 'netstat -tlnp 2>/dev/null | grep 25565 || echo OFFLINE'",
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10
        )
        
        if "25565" in result.stdout:
            embed = discord.Embed(
                title="✅ Server Online",
                description="Minecraft server is running",
                color=discord.Color.green()
            )
            embed.add_field(name="Address", value="`zoologist-paperbacks.gl.joinmc.link`", inline=False)
        else:
            embed = discord.Embed(
                title="⚫ Server Offline",
                description="Server is not currently running",
                color=discord.Color.red()
            )
            embed.add_field(name="Start it", value="Use `/startserver` command", inline=False)
        
        await interaction.followup.send(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="⚠️ Unable to Check Status",
            description="Could not connect to Codespace",
            color=discord.Color.yellow()
        )
        
        await interaction.followup.send(embed=embed)

@bot.tree.command(name="serverlogs", description="View last 10 lines of server logs")
async def server_logs(interaction: discord.Interaction):
    """Get recent server logs"""
    
    await interaction.response.defer()
    
    try:
        result = subprocess.run(
            f"gh codespace ssh --codespace {CODESPACE_NAME} 'tail -n 10 {REPO_PATH}/logs/latest.log 2>/dev/null || echo NO_LOGS'",
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10
        )
        
        logs = result.stdout.strip()
        
        if logs and logs != "NO_LOGS":
            # Truncate if too long
            if len(logs) > 1900:
                logs = logs[-1900:]
            
            embed = discord.Embed(
                title="📋 Recent Server Logs",
                description=f"```\n{logs}\n```",
                color=discord.Color.blue()
            )
        else:
            embed = discord.Embed(
                title="📋 No Logs Available",
                description="Server hasn't been started yet or logs are empty",
                color=discord.Color.orange()
            )
        
        await interaction.followup.send(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Error Reading Logs",
            description="Could not fetch logs",
            color=discord.Color.red()
        )
        
        await interaction.followup.send(embed=embed)

# Run the bot
if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("ERROR: DISCORD_TOKEN not found in .env file")
        exit(1)
    
    bot.run(DISCORD_TOKEN)
