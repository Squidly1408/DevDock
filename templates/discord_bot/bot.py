"""Discord bot entry point."""

import os
import logging
import discord
from discord import app_commands

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("DISCORD_TOKEN", "")


class DevBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        logger.info("Slash commands synced")

    async def on_ready(self):
        logger.info("Logged in as %s (ID: %s)", self.user, self.user.id)


client = DevBot()


@client.tree.command(name="ping", description="Check the bot is alive")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"Pong! Latency: {round(client.latency * 1000)}ms", ephemeral=True
    )


@client.tree.command(name="hello", description="Get a personalised greeting")
@app_commands.describe(name="Your name")
async def hello(interaction: discord.Interaction, name: str = "there"):
    await interaction.response.send_message(f"Hello, {name}! 👋")


if __name__ == "__main__":
    if not TOKEN:
        logger.error("Set the DISCORD_TOKEN environment variable")
    else:
        client.run(TOKEN)
