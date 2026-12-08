import discord
from config import COLOURS


def main_embed() -> discord.Embed:
    embed = discord.Embed(
        title="🌊 WavePlus Solvers",
        description=(
            "Finish your schoolwork with one simple panel. "
            "Press **Homework** to choose a subject.\n\n"
            "**Features**\n"
            "• All-in-one AI assistant for Maths, Science and Reading\n"
            "• Intelligent question recognition\n"
            "• AI-powered explanations and solutions\n"
            "• Image and text question support\n"
            "• Personalised homework assistance\n"
            "• Fast AI responses"
        ),
        colour=COLOURS["primary"],
    )
    embed.set_footer(text="WavePlus Solvers • Powered by AI")
    return embed


class MainPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="📚 Homework",
        style=discord.ButtonStyle.success,
        custom_id="main:homework",
    )
    async def homework(self, interaction: discord.Interaction, button: discord.ui.Button):
        from bot.views.subject_panel import SubjectPanel, subject_embed
        await interaction.response.edit_message(
            embed=subject_embed(), view=SubjectPanel()
        )

    @discord.ui.button(
        label="⚙️ Settings",
        style=discord.ButtonStyle.primary,
        custom_id="main:settings",
    )
    async def settings(self, interaction: discord.Interaction, button: discord.ui.Button):
        from bot.views.settings_panel import SettingsPanel, settings_embed
        embed = await settings_embed(str(interaction.user.id))
        await interaction.response.edit_message(embed=embed, view=SettingsPanel())

    @discord.ui.button(
        label="❓ Help",
        style=discord.ButtonStyle.secondary,
        custom_id="main:help",
    )
    async def help_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        from bot.views.help_panel import HelpPanel, help_embed
        await interaction.response.edit_message(embed=help_embed(), view=HelpPanel())

    @discord.ui.button(
        label="🎁 Free Trial",
        style=discord.ButtonStyle.secondary,
        custom_id="main:trial",
    )
    async def trial(self, interaction: discord.Interaction, button: discord.ui.Button):
        from database.database import trial_status
        from ai.response_formatter import info_embed
        status = await trial_status(str(interaction.user.id))
        embed  = info_embed(
            "🎁 Free Trial",
            (
                f"**Remaining questions:** {status['remaining']}\n"
                f"**Used:** {status['used']}\n\n"
                f"{'✅ Your trial is active!' if status['active'] else '❌ Trial exhausted. Contact the server admin for access.'}"
            ),
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
