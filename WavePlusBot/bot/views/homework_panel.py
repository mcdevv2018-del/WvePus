import discord
import json
import logging

from config import COLOURS
from database.database import (
    get_or_create_user,
    get_session,
    save_session,
    trial_status,
    consume_trial,
    clear_session,
)
from ai.ai_client import ask_ai, download_image
from ai.response_formatter import format_response, error_embed

logger = logging.getLogger(__name__)

ICONS = {"maths": "📐", "science": "🧪", "reading": "📖"}


def homework_embed(subject: str, user: discord.User | discord.Member) -> discord.Embed:
    icon = ICONS.get(subject, "📚")
    embed = discord.Embed(
        title=f"{icon} {subject.title()} Assistant",
        description=(
            f"Hi **{user.display_name}**! I'm ready to help with your {subject} homework.\n\n"
            "**How to use:**\n"
            "• Click **Ask Question** and type your question\n"
            "• Or attach an image of your question\n"
            "• Use **Follow-up** to continue the conversation\n\n"
            "Click a button below to get started."
        ),
        colour=COLOURS["success"],
    )
    embed.set_footer(text=f"WavePlus Solvers • {subject.title()} Mode")
    return embed


class QuestionModal(discord.ui.Modal, title="Ask a Question"):
    question = discord.ui.TextInput(
        label="Your question",
        style=discord.TextStyle.paragraph,
        placeholder="Type your homework question here…",
        max_length=2000,
    )

    def __init__(self, subject: str):
        super().__init__()
        self.subject = subject

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(thinking=True)
        uid     = str(interaction.user.id)
        user    = await get_or_create_user(uid)
        trial   = await trial_status(uid)

        if not trial["active"]:
            await interaction.followup.send(
                embed=error_embed(
                    "❌ Your free trial has run out.\n"
                    "Contact a server admin for continued access."
                ),
                ephemeral=True,
            )
            return

        session = await get_session(uid)
        history = json.loads(session["history"]) if session else []

        # check for image attachment in the original message — handled via HomeworkPanel
        try:
            answer = await ask_ai(
                subject=self.subject,
                question=self.question.value,
                history=history,
                detail=user.get("detail", "Normal"),
                level=user.get("level", "GCSE"),
            )
        except Exception as e:
            logger.error("AI error: %s", e)
            await interaction.followup.send(
                embed=error_embed(f"AI is temporarily unavailable: {e}"),
                ephemeral=True,
            )
            return

        history.append({"role": "user",  "content": self.question.value})
        history.append({"role": "model", "content": answer})
        await save_session(uid, self.subject, json.dumps(history[-20:]))
        await consume_trial(uid)

        embeds = format_response(self.subject, self.question.value, answer, interaction.user)
        await interaction.followup.send(
            embeds=embeds,
            view=FollowUpView(self.subject),
        )


class ImageQuestionView(discord.ui.View):
    """Sent after user uploads an image — processes it."""
    def __init__(self, subject: str, image_url: str):
        super().__init__(timeout=120)
        self.subject   = subject
        self.image_url = image_url

    @discord.ui.button(label="🔍 Solve this image", style=discord.ButtonStyle.success)
    async def solve(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(thinking=True)
        uid   = str(interaction.user.id)
        user  = await get_or_create_user(uid)
        trial = await trial_status(uid)

        if not trial["active"]:
            await interaction.followup.send(
                embed=error_embed("❌ Trial exhausted."), ephemeral=True
            )
            return

        try:
            img_bytes = await download_image(self.image_url)
        except Exception as e:
            await interaction.followup.send(
                embed=error_embed(f"Could not download image: {e}"), ephemeral=True
            )
            return

        session = await get_session(uid)
        history = json.loads(session["history"]) if session else []

        try:
            answer = await ask_ai(
                subject=self.subject,
                question="Please solve the question shown in this image.",
                history=history,
                image_bytes=img_bytes,
                detail=user.get("detail", "Normal"),
                level=user.get("level", "GCSE"),
            )
        except Exception as e:
            await interaction.followup.send(
                embed=error_embed(f"AI error: {e}"), ephemeral=True
            )
            return

        history.append({"role": "user",  "content": "[image question]"})
        history.append({"role": "model", "content": answer})
        await save_session(uid, self.subject, json.dumps(history[-20:]))
        await consume_trial(uid)

        embeds = format_response(self.subject, "Image question", answer, interaction.user)
        await interaction.followup.send(embeds=embeds, view=FollowUpView(self.subject))
        self.stop()


class FollowUpModal(discord.ui.Modal, title="Follow-up Question"):
    question = discord.ui.TextInput(
        label="Follow-up",
        style=discord.TextStyle.paragraph,
        placeholder="Ask a follow-up question…",
        max_length=2000,
    )

    def __init__(self, subject: str):
        super().__init__()
        self.subject = subject

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(thinking=True)
        uid   = str(interaction.user.id)
        user  = await get_or_create_user(uid)
        trial = await trial_status(uid)

        if not trial["active"]:
            await interaction.followup.send(
                embed=error_embed("❌ Trial exhausted."), ephemeral=True
            )
            return

        session = await get_session(uid)
        history = json.loads(session["history"]) if session else []

        try:
            answer = await ask_ai(
                subject=self.subject,
                question=self.question.value,
                history=history,
                detail=user.get("detail", "Normal"),
                level=user.get("level", "GCSE"),
            )
        except Exception as e:
            await interaction.followup.send(
                embed=error_embed(f"AI error: {e}"), ephemeral=True
            )
            return

        history.append({"role": "user",  "content": self.question.value})
        history.append({"role": "model", "content": answer})
        await save_session(uid, self.subject, json.dumps(history[-20:]))
        await consume_trial(uid)

        embeds = format_response(self.subject, self.question.value, answer, interaction.user)
        await interaction.followup.send(embeds=embeds, view=FollowUpView(self.subject))


class FollowUpView(discord.ui.View):
    def __init__(self, subject: str):
        super().__init__(timeout=None)
        self.subject = subject

    @discord.ui.button(label="💬 Follow-up",     style=discord.ButtonStyle.primary)
    async def followup(self, interaction, button):
        await interaction.response.send_modal(FollowUpModal(self.subject))

    @discord.ui.button(label="🔄 New Question",  style=discord.ButtonStyle.success)
    async def new_q(self, interaction, button):
        uid = str(interaction.user.id)
        await clear_session(uid)
        embed = homework_embed(self.subject, interaction.user)
        await interaction.response.send_message(embed=embed, view=HomeworkPanel(self.subject))

    @discord.ui.button(label="📚 Change Subject", style=discord.ButtonStyle.secondary)
    async def change(self, interaction, button):
        from bot.views.subject_panel import SubjectPanel, subject_embed
        await interaction.response.send_message(
            embed=subject_embed(), view=SubjectPanel()
        )

    @discord.ui.button(label="🏠 Main Menu",     style=discord.ButtonStyle.secondary)
    async def menu(self, interaction, button):
        from bot.views.main_panel import MainPanel, main_embed
        await interaction.response.send_message(embed=main_embed(), view=MainPanel())


class HomeworkPanel(discord.ui.View):
    def __init__(self, subject: str):
        super().__init__(timeout=None)
        self.subject = subject

    @discord.ui.button(label="✏️ Ask Question",  style=discord.ButtonStyle.success,   custom_id="hw:ask")
    async def ask(self, interaction, button):
        await interaction.response.send_modal(QuestionModal(self.subject))

    @discord.ui.button(label="🖼️ Image Question", style=discord.ButtonStyle.primary,  custom_id="hw:image")
    async def image_q(self, interaction, button):
        await interaction.response.send_message(
            "📎 Please upload your image in your **next message** in this channel. "
            "I'll detect it automatically.",
            ephemeral=True,
        )

    @discord.ui.button(label="📚 Change Subject", style=discord.ButtonStyle.secondary, custom_id="hw:subject")
    async def change(self, interaction, button):
        from bot.views.subject_panel import SubjectPanel, subject_embed
        await interaction.response.edit_message(embed=subject_embed(), view=SubjectPanel())

    @discord.ui.button(label="🏠 Main Menu",      style=discord.ButtonStyle.secondary, custom_id="hw:menu")
    async def menu(self, interaction, button):
        from bot.views.main_panel import MainPanel, main_embed
        await interaction.response.edit_message(embed=main_embed(), view=MainPanel())
