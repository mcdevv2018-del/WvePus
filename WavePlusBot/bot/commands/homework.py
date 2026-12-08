import discord
from discord import app_commands
from discord.ext import commands

from bot.views.main_panel    import MainPanel, main_embed
from bot.views.subject_panel import SubjectPanel, subject_embed
from bot.views.homework_panel import HomeworkPanel, homework_embed
from bot.views.settings_panel import SettingsPanel, settings_embed
from bot.views.help_panel    import HelpPanel, help_embed
from database.database       import (
    get_or_create_user, trial_status, clear_session, get_session
)
from ai.response_formatter   import info_embed, error_embed


class HomeworkCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="homework", description="Open the WavePlus Solvers panel")
    async def homework(self, interaction: discord.Interaction):
        await get_or_create_user(str(interaction.user.id))
        await interaction.response.send_message(
            embed=main_embed(), view=MainPanel(), ephemeral=False
        )

    @app_commands.command(name="maths", description="Open the Maths assistant")
    async def maths(self, interaction: discord.Interaction):
        await get_or_create_user(str(interaction.user.id))
        await interaction.response.send_message(
            embed=homework_embed("maths", interaction.user),
            view=HomeworkPanel("maths"),
        )

    @app_commands.command(name="science", description="Open the Science assistant")
    async def science(self, interaction: discord.Interaction):
        await get_or_create_user(str(interaction.user.id))
        await interaction.response.send_message(
            embed=homework_embed("science", interaction.user),
            view=HomeworkPanel("science"),
        )

    @app_commands.command(name="reading", description="Open the Reading assistant")
    async def reading(self, interaction: discord.Interaction):
        await get_or_create_user(str(interaction.user.id))
        await interaction.response.send_message(
            embed=homework_embed("reading", interaction.user),
            view=HomeworkPanel("reading"),
        )

    @app_commands.command(name="settings", description="Open your settings")
    async def settings(self, interaction: discord.Interaction):
        embed = await settings_embed(str(interaction.user.id))
        await interaction.response.send_message(embed=embed, view=SettingsPanel(), ephemeral=True)

    @app_commands.command(name="help", description="Get help")
    async def help(self, interaction: discord.Interaction):
        await interaction.response.send_message(embed=help_embed(), view=HelpPanel(), ephemeral=True)

    @app_commands.command(name="clear", description="Clear your conversation history")
    async def clear(self, interaction: discord.Interaction):
        await clear_session(str(interaction.user.id))
        await interaction.response.send_message("✅ History cleared.", ephemeral=True)

    @app_commands.command(name="status", description="View your session and trial status")
    async def status(self, interaction: discord.Interaction):
        uid     = str(interaction.user.id)
        user    = await get_or_create_user(uid)
        trial   = await trial_status(uid)
        session = await get_session(uid)
        embed   = info_embed(
            "📊 Your Status",
            (
                f"**Subject:** {(session['subject'].title() if session else 'None')}\n"
                f"**Trial questions remaining:** {trial['remaining']}\n"
                f"**Trial questions used:** {trial['used']}\n"
                f"**Detail level:** {user['detail']}\n"
                f"**Explanation level:** {user['level']}\n"
            ),
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="newquestion", description="Start a new question")
    async def newquestion(self, interaction: discord.Interaction):
        uid     = str(interaction.user.id)
        session = await get_session(uid)
        subject = session["subject"] if session else "maths"
        await clear_session(uid)
        await interaction.response.send_message(
            embed=homework_embed(subject, interaction.user),
            view=HomeworkPanel(subject),
        )


async def setup(bot):
    await bot.add_cog(HomeworkCommands(bot))
