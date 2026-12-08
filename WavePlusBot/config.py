import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN      = os.getenv("DISCORD_TOKEN", "")
GEMINI_API_KEY     = os.getenv("GEMINI_API_KEY", "")
TRIAL_QUESTIONS    = int(os.getenv("TRIAL_QUESTIONS", "10"))
SESSION_TIMEOUT    = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))

COLOURS = {
    "primary":  0x5865F2,
    "success":  0x57F287,
    "warning":  0xFEE75C,
    "error":    0xED4245,
    "info":     0x5DADE2,
    "dark":     0x2B2D31,
}

SUBJECT_PROMPTS = {
    "maths": (
        "You are an expert GCSE Maths tutor. "
        "When given a question, identify it, state the method, show full step-by-step working, "
        "give the final answer clearly, and add a short explanation. "
        "Format maths neatly using plain text — use ** for bold headings, newlines for steps. "
        "Support arithmetic, fractions, percentages, algebra, equations, geometry, graphs, statistics."
    ),
    "science": (
        "You are an expert GCSE Science tutor covering Biology, Chemistry and Physics. "
        "Identify the topic and subject automatically. "
        "Provide: the question, relevant scientific information, a clear explanation, "
        "the final answer, and key terminology. "
        "Adapt to the question's difficulty level."
    ),
    "reading": (
        "You are an expert English and Reading comprehension tutor. "
        "Support reading comprehension, text analysis, vocabulary, themes, and passage questions. "
        "Always cite evidence from the supplied text. "
        "Explain clearly and adapt to the student's level."
    ),
}
