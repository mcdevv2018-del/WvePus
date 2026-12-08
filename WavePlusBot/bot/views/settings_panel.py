import discord
from config import COLOURS
from database.database import get_or_create_user, update_user, clear_session


async def settings_embed(user_id: str) -> discord.Embed:
    user = await get_or_create_user(user_id)
    embed = discord.Embed(
        title="⚙️ Settings",
        description=(
            f"**Response Detail:** {user['detail']}\n"
            f"**Explanation Level:** {user['level']}\n"
            f"**Follow-up Context:** {'✅ On' if user['followup'] else '❌ Off'}\n"
            f"**Preferred Subject:** {user['subject'].title()}\n\n"
            "Use the buttons below to change your settings."
        ),
        colour=COLOURS["info"],
    )
    return embed


class DetailSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Response Detail…",
            options=[
                discord.SelectOption(label="Short",    value="Short"),
                discord.SelectOption(label="Normal",   value="Normal"),
                discord.SelectOption(label="Detailed", value="Detailed"),
            ],
            custom_id="settings:detail",
        )

    async def callback(self, interaction: discord.Interaction):
        await update_user(str(interaction.user.id), detail=self.values[0])
        embed = await settings_embed(str(interaction.user.id))
        await interaction.response.edit_message(embed=embed)


class LevelSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Explanation Level…",
            options=[
                discord.SelectOption(label="Basic",        value="Basic"),
                discord.SelectOption(label="Intermediate",  value="Intermediate"),
                discord.SelectOption(label="GCSE",          value="GCSE"),
            ],
            custom_id="settings:level",
        )

    async def callback(self, interaction: discord.Interaction):
        await update_user(str(interaction.user.id), level=self.values[0])
        embed = await settings_embed(str(interaction.user.id))
        await interaction.response.edit_message(embed=embed)


class SettingsPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(DetailSelect())
        self.add_item(LevelSelect())

    @discord.ui.button(label="🔄 Toggle Follow-up", style=discord.ButtonStyle.primary, custom_id="settings:followup")
    async def toggle_followup(self, interaction, button):
        user = await get_or_create_user(str(interaction.user.id))
        new  = 0 if user["followup"] else 1
        await update_user(str(interaction.user.id), followup=new)
        embed = await settings_embed(str(interaction.user.id))
        await interaction.response.edit_message(embed=embed)

    @discord.ui.button(label="🗑️ Clear History", style=discord.ButtonStyle.danger, custom_id="settings:clear")
    async def clear_history(self, interaction, button):
        await clear_session(str(interaction.user.id))
        await interaction.response.send_message("✅ Conversation history cleared.", ephemeral=True)

    @discord.ui.button(label="🏠 Main Menu", style=discord.ButtonStyle.secondary, custom_id="settings:menu")
    async def menu(self, interaction, button):
        from bot.views.main_panel import MainPanel, main_embed
        await interaction.response.edit_message(embed=main_embed(), view=MainPanel())
