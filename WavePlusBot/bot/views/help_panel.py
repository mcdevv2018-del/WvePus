import discord
from config import COLOURS


def help_embed() -> discord.Embed:
    return discord.Embed(
        title="❓ Help — WavePlus Solvers",
        description=(
            "**Getting Started**\n"
            "1. Use `/homework` to open the main panel\n"
            "2. Press **📚 Homework** to choose a subject\n"
            "3. Select Maths, Science or Reading\n\n"
            "**Submitting a Question**\n"
            "• Press **✏️ Ask Question** and type your question\n"
            "• For image questions, press **🖼️ Image Question** then send your image\n\n"
            "**Follow-up Questions**\n"
            "• After an answer, press **💬 Follow-up** to continue\n"
            "• The AI remembers your conversation\n\n"
            "**Starting Fresh**\n"
            "• Press **🔄 New Question** to clear and start again\n"
            "• Use `/clear` to wipe your history\n\n"
            "**Commands**\n"
            "`/homework` `/maths` `/science` `/reading`\n"
            "`/settings` `/help` `/status` `/clear`\n\n"
            "**Support**\n"
            "Contact a server admin if you have issues."
        ),
        colour=COLOURS["info"],
    )


class HelpPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🏠 Main Menu", style=discord.ButtonStyle.secondary, custom_id="help:menu")
    async def menu(self, interaction, button):
        from bot.views.main_panel import MainPanel, main_embed
        await interaction.response.edit_message(embed=main_embed(), view=MainPanel())
