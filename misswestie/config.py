"""Configuration values for Miss Westie bot."""
from pathlib import Path

# Discord token placeholder; replace in deployment
TOKEN = "YOUR_DISCORD_BOT_TOKEN"

# Core paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "miss_westie.db"
LOG_FILE = DATA_DIR / "miss_westie.log"

# Role IDs (replace with actual IDs in production)
ROLE_IDS = {
    "da_chef": 111111111111111111,
    "producer": 222222222222222222,
    "resident": 333333333333333333,
    "vip": 444444444444444444,
}

# Permission tier definitions
PERMISSION_TIERS = {
    "A": {
        "read_messages": True,
        "send_messages": True,
        "attach_files": True,
        "add_reactions": True,
        "view_channel": True,
    },
    "B": {
        "read_messages": True,
        "send_messages": False,
        "attach_files": False,
        "add_reactions": False,
        "view_channel": True,
    },
    "C": {
        "read_messages": True,
        "send_messages": True,
        "attach_files": False,
        "add_reactions": True,
        "view_channel": True,
    },
    "D": {
        "read_messages": True,
        "send_messages": True,
        "attach_files": True,
        "add_reactions": True,
        "manage_messages": False,
        "view_channel": True,
    },
}

# Channel mapping placeholders (update to real IDs if needed)
CHANNEL_MAP = {
    "welcome": 0,
    "updates": 0,
    "drops": 0,
}

# Aesthetic constants
EMBED_COLOR = 0xE91E63  # hot pink
EMBED_ACCENT = 0x111111  # black
EMBED_FOOTER = "Miss Westie • mwuah 💋"
EMOJI_HEART = "💖"
EMOJI_KISS = "💋"
EMOJI_STAR = "⭐"

# File validation
ALLOWED_FILE_TYPES = {
    "producers": {".mp3", ".wav", ".flac"},
    "releases": {".jpg", ".png", ".jpeg", ".mp3", ".wav"},
    "collabs": {".jpg", ".png", ".jpeg", ".mp3", ".wav", ".pdf", ".txt"},
    "feedback": {".jpg", ".png", ".mp3"},
    "events": {".jpg", ".png", ".jpeg"},
}

MAX_UPLOAD_SIZE_MB = 75

# Pagination defaults
PAGE_SIZE = 5
