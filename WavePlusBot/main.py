import asyncio
import logging
import discord
from discord.ext import commands

from config import DISCORD_TOKEN
from database.database import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("waveplus")


class WavePlusBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.messages        = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await init_db()
        logger.info("Database initialised")

        await self.load_extension("bot.commands.homework")
        await self.load_extension("bot.events.interactions")
        logger.info("Extensions loaded")

        await self.tree.sync()
        logger.info("Slash commands synced")

    async def on_ready(self):
        activity = discord.Activity(
            type=discord.ActivityType.watching,
            name="📚 WavePlus Solvers",
        )
        await self.change_presence(activity=activity)
        logger.info("WavePlus online as %s", self.user)
        print(f"\n✅ WavePlus Solvers is online — {self.user}\n")

    async def on_interaction_error(
        self,
        interaction: discord.Interaction,
        error: Exception,
    ):
        logger.error("Interaction error: %s", error)
        try:
            await interaction.response.send_message(
                "❌ Something went wrong. Please try again.", ephemeral=True
            )
        except Exception:
            pass


if not DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN is not set in .env")

bot = WavePlusBot()
bot.run(DISCORD_TOKEN)
