import discord
from config import COLOURS


def subject_embed() -> discord.Embed:
    return discord.Embed(
        title="📚 Select Your Subject",
        description="Choose which subject you need help with.",
        colour=COLOURS["primary"],
    )


class SubjectPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def _open_subject(self, interaction: discord.Interaction, subject: str):
        from bot.views.homework_panel import HomeworkPanel, homework_embed
        from database.database import get_or_create_user, save_session, get_session
        import json

        uid = str(interaction.user.id)
        await get_or_create_user(uid)
        session = await get_session(uid)
        history = json.loads(session["history"]) if session else []
        await save_session(uid, subject, json.dumps(history))
        embed = homework_embed(subject, interaction.user)
        await interaction.response.edit_message(embed=embed, view=HomeworkPanel(subject))

    @discord.ui.button(label="📐 Maths",   style=discord.ButtonStyle.primary,   custom_id="subject:maths")
    async def maths(self, interaction, button):
        await self._open_subject(interaction, "maths")

    @discord.ui.button(label="🧪 Science", style=discord.ButtonStyle.primary,   custom_id="subject:science")
    async def science(self, interaction, button):
        await self._open_subject(interaction, "science")

    @discord.ui.button(label="📖 Reading", style=discord.ButtonStyle.primary,   custom_id="subject:reading")
    async def reading(self, interaction, button):
        await self._open_subject(interaction, "reading")

    @discord.ui.button(label="⬅️ Back",    style=discord.ButtonStyle.secondary, custom_id="subject:back")
    async def back(self, interaction, button):
        from bot.views.main_panel import MainPanel, main_embed
        await interaction.response.edit_message(embed=main_embed(), view=MainPanel())
