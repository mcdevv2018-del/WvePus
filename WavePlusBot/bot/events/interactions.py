import discord
from discord.ext import commands

from database.database import get_session
from bot.views.homework_panel import ImageQuestionView


class InteractionEvents(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return
        if not message.attachments:
            return

        # check if user has an active session
        uid     = str(message.author.id)
        session = await get_session(uid)
        if not session:
            return

        subject = session.get("subject", "maths")

        for attachment in message.attachments:
            if any(attachment.filename.lower().endswith(ext)
                   for ext in (".png", ".jpg", ".jpeg", ".gif", ".webp")):
                embed = discord.Embed(
                    title="🖼️ Image detected",
                    description=(
                        f"I see you uploaded an image for your **{subject.title()}** session.\n"
                        "Press the button below to solve it."
                    ),
                    colour=0x5865F2,
                )
                await message.reply(
                    embed=embed,
                    view=ImageQuestionView(subject, attachment.url),
                    mention_author=False,
                )
                break


async def setup(bot):
    await bot.add_cog(InteractionEvents(bot))
