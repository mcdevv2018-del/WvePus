import discord
from config import COLOURS

SUBJECT_ICONS = {
    "maths":   "📐",
    "science": "🧪",
    "reading": "📖",
}

def format_response(
    subject: str,
    question: str,
    answer: str,
    user: discord.User | discord.Member,
) -> list[discord.Embed]:
    icon   = SUBJECT_ICONS.get(subject, "📚")
    colour = COLOURS["success"]
    embeds = []

    # question embed
    q_embed = discord.Embed(
        title=f"{icon} {subject.title()} Question",
        description=f"```{question[:1000]}```" if len(question) < 1000 else f"{question[:997]}…",
        colour=colour,
    )
    q_embed.set_footer(text=f"WavePlus Solvers • {user.display_name}")
    embeds.append(q_embed)

    # answer — split if over 4000 chars
    chunks = [answer[i:i+3900] for i in range(0, len(answer), 3900)]
    for idx, chunk in enumerate(chunks):
        a_embed = discord.Embed(
            title=f"💡 Answer{f' (part {idx+1})' if len(chunks) > 1 else ''}",
            description=chunk,
            colour=COLOURS["primary"],
        )
        embeds.append(a_embed)

    return embeds

def error_embed(message: str) -> discord.Embed:
    return discord.Embed(
        title="❌ Error",
        description=message,
        colour=COLOURS["error"],
    )

def info_embed(title: str, description: str) -> discord.Embed:
    return discord.Embed(
        title=title,
        description=description,
        colour=COLOURS["info"],
    )
