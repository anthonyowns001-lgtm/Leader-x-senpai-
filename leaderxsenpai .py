"""LEADER GOD multi-bot Telegram group manager (Upgraded Parallel + Auto-Turbo + Auto-Promote).
Configure BOT_TOKENS as a comma-separated environment variable or paste below.
Install: pip install -U python-telegram-bot
"""

import asyncio
import json
import logging
import os
import random
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from telegram import Update
from telegram.constants import ChatMemberStatus, ChatType
from telegram.error import NetworkError, RetryAfter, TimedOut
from telegram.ext import (
    Application,
    ApplicationHandlerStop,
    ChatMemberHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("gc-control-panel")

# Paste up to 10 NEW tokens here (one token per line). Do not share this file.
BOT_TOKENS = [
    "8840812192:AAFA3gd9xhAjDZp9m9R8PUgKgHzrWbwKYjs",

"8728506504:AAFLqUWEns_uZrSBi8OB5gYpKt9RPSrQ7Qo",

"8429240583:AAF7qUSw8aHh1SBsUnmPLAJNtsaKAZtrhoA",

"8916318634:AAE5Xw1JGCi5bxvsKHut1YynohkSgsqv2_g",

"8992880640:AAGZXcFpiSuaA2pDGviezuwDfkUDFj2_-8k",

"8790579394:AAFaGo226saL9dOs4fLodoXhlmQU_MnC5ic",

"8988569895:AAE8dpar3wm2l8MsWCyoTUydMlm3VNErB6Y",

"8635033129:AAEwZYart2xtpwWLU89r8IJL0QLsSaqpwoo",

"8913004813:AAGGdgKsLLxHiF9wCQbOGurzXyHSh-wEl1k",

"8888665092:AAEsN_maMRcKbrtcUCFq69sL5TD17JVBKzI"
]
BOT_TOKENS = [t.strip() for t in BOT_TOKENS if t.strip() and not t.startswith("PASTE_NEW_")]
# Alternatively, set BOT_TOKENS as a comma-separated environment variable.
if not BOT_TOKENS:
    BOT_TOKENS = [t.strip() for t in os.getenv("BOT_TOKENS", "").split(",") if t.strip()]
    if not BOT_TOKENS and os.getenv("BOT_TOKEN", "").strip():
        BOT_TOKENS = [os.getenv("BOT_TOKEN", "").strip()]


def extract_token_bot_ids(tokens: list[str]) -> list[int]:
    """Extract numeric Telegram bot IDs from API tokens (prefix before ':')."""
    ids: list[int] = []
    for token in tokens:
        prefix = token.split(":", 1)[0].strip()
        if prefix.isdigit():
            bot_id = int(prefix)
            if bot_id not in ids:
                ids.append(bot_id)
    return ids


TOKEN_BOT_IDS: list[int] = extract_token_bot_ids(BOT_TOKENS)

OWNER_ID = int(os.getenv("OWNER_ID", "7315714860"))
DATA_FILE = Path(os.getenv("BOT_DATA_FILE", "gc_control_data.json"))
BOT_START_TIME: float = time.time()

# =====================================================================
# TOP BANNER & MENU CONFIGURATION
# =====================================================================
DEFAULT_BANNER = os.getenv("BANNER_URL", "").strip() or None

MENU_TEXT = """
𓆩 𝐋𝐄𝐀𝐃𝐄𝐑 𝐆𝐎𝐃 𓆪
ᴘʀᴇᴍɪᴜᴍ ᴄᴏɴᴛʀᴏʟ ⚡
━━━━━━━━━━━━━━━━━━

01 ─ 𝐍𝐀𝐌𝐄 𝐂𝐎𝐍𝐓𝐑𝐎𝐋

› /Nᴄ1 <ɴᴀᴍᴇ>
› /Nᴄ2 <ɴᴀᴍᴇ>
› /Nᴄ3 <ɴᴀᴍᴇ>
› /Nᴄ4 <ɴᴀᴍᴇ>
› /Sᴛᴏᴘɴᴄ
› /Sᴛᴏᴘᴀʟʟ
› /Sᴇᴛsᴘᴇᴇᴅ <sᴇᴄ>
› /Sᴛᴀᴛᴜs

02 ─ 𝐒𝐏𝐀𝐌 𝐂𝐎𝐍𝐓𝐑𝐎𝐋

› /Sᴘᴀᴍ1 <ɴᴀᴍᴇ>
› /Sᴘᴀᴍ2 <ɴᴀᴍᴇ>
› /Sᴛᴏᴘsᴘᴀᴍ

03 ─ 𝐁𝐎𝐓 𝐀𝐃𝐌𝐈𝐍

› /Aᴅᴅʙᴏᴛ <ʙᴏᴛ_ᴜsᴇʀ_ɪᴅ>
› /Gɪᴠᴇᴀᴅᴍɪɴᴀʟʟ
└ ᴀᴜᴛᴏ-ᴘʀᴏᴍᴏᴛᴇ ᴏɴ ᴀᴅᴍɪɴ

04 ─ 𝐀𝐂𝐂𝐄𝐒𝐒 & 𝐓𝐎𝐎𝐋𝐒

› /Aᴅᴅsᴜᴅᴏ <ᴜsᴇʀ_ɪᴅ>
› /Dᴇʟsᴜᴅᴏ <ᴜsᴇʀ_ɪᴅ>
› /Sᴇᴛʙᴀɴɴᴇʀ
└ ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴘʜᴏᴛᴏ
› /Pɪɴɢ

━━━━━━━━━━━━━━━━━━
◈ ᴛᴜʀʙᴏ ᴇɴɢɪɴᴇ • ᴀᴄᴛɪᴠᴇ
𖤐 𝐏𝐎𝐖𝐄𝐑𝐄𝐃 𝐁𝐘 𝐋𝐄𝐀𝐃𝐄𝐑"""

# EDIT THESE TEXTS DIRECTLY IN THIS FILE.
BOT_NAME = "LEADER"

NC1_TEXT = [
    "{target} ᴄHᴜᴘ RɴᴅCɪ 𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️𒈙❤️",
    "{target} ᴄHᴜᴘ RɴᴅCɪ 𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙𒈙💙",
    "{target} ᴄHᴜᴘ RɴᴅCɪ 𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍𒈙🤍",
    "{target} ᴄHᴜᴘ RɴᴅCɪ 𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤𒈙🖤",
    " {target} ᴄHᴜᴘ RɴᴅCɪ 𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖𒈙💖",
    "{target} ᴄHᴜᴘ RɴᴅCɪ 𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥𒈙❤️‍🔥",
]
NC2_TEXT = [
    "{target} Tꪑ𝐑 𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜𒐫💜",
    "{target} Tꪑ𝐑 𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷𒐫🩷",
    "{target} Tꪑ𝐑 𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵𒐫🩵",
    "{target} Tꪑ𝐑 𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤𒐫🖤",
    "{target} Tꪑ𝐑 𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍𒐫🤍",
]
NC3_TEXT = [
    "{target} ᒪᑌᒪᒪᗩ ᗴᗩTᗴᖇ  😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂😂 ",
    "{target} ᒪᑌᒪᒪᗩ ᗴᗩTᗴᖇ 😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭",
    "{target} ᒪᑌᒪᒪᗩ ᗴᗩTᗴᖇ 😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹",
    "{target} ᒪᑌᒪᒪᗩ ᗴᗩTᗴᖇ 😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎😎",
    "{target} ᒪᑌᒪᒪᗩ ᗴᗩTᗴᖇ 🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣",
    "{target} ᒪᑌᒪᒪᗩ ᗴᗩTᗴᖇ 😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨😮‍💨",
]
NC4_TEXT = [
    "[{target}] Rᴜɴ Dᴏɢɢʏ Rᴜɴ ᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋᳄💋",
    "[{target}] Rᴜɴ Dᴏɢɢʏ Rᴜɴ ᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨᳄🧨",
    "[{target}] Rᴜɴ Dᴏɢɢʏ Rᴜɴ ᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸᳄🛸",
    "[{target}] Rᴜɴ Dᴏɢɢʏ Rᴜɴ ᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸᳄💸",
    "[{target}] Rᴜɴ Dᴏɢɢʏ Rᴜɴ ᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️᳄✴️",
    "[{target}] Rᴜɴ Dᴏɢɢʏ Rᴜɴ ᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️᳄✈️",
]

SPAM1_TEXT = [
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 499 Mᴜᴋᴋᴇ Mʀᴜ « 🥷🏻 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 500 Mᴜᴋᴋᴇ Mʀᴜ « 😝 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 501 Mᴜᴋᴋᴇ Mʀᴜ « 👽 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 502 Mᴜᴋᴋᴇ Mʀᴜ « 🪂 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 503 Mᴜᴋᴋᴇ Mʀᴜ « 🌀 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 504 Mᴜᴋᴋᴇ Mʀᴜ « ❄️ »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 505 Mᴜᴋᴋᴇ Mʀᴜ « 🦀 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 506 Mᴜᴋᴋᴇ Mʀᴜ « ⛩️ »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 507 Mᴜᴋᴋᴇ Mʀᴜ « 🗽 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 508 Mᴜᴋᴋᴇ Mʀᴜ « 🌐 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 509 Mᴜᴋᴋᴇ Mʀᴜ « 👑 »\n\n" * 40,
    "{target} Tᴇʀɪ Mᴀᴋɪ Cʜᴜᴛ Pᴇ 510 Mᴜᴋᴋᴇ Mʀᴜ « ☂️ »\n\n" * 40,
]

SPAM2_TEXT = [
    "{target} 𝗧𝗠𝗞𝗕 👾\n\n" * 50,
    "{target} 𝗧𝗠𝗞𝗖 🌈\n\n" * 50,
    "{target} 𝗧𝗕𝗞𝗕 ✍🏻\n\n" * 50,
    "{target} 𝗧𝗕𝗞𝗖 🗣️\n\n" * 50,
    "{target} 𝗥𝗡𝗗𝗬𝗖𝗜 🦞\n\n" * 50,
    "{target} 𝗝𝗔𝗠𝗔 𝗗𝗔𝗥 🏍️\n\n" * 50,
    "{target} 𝗟𝗨𝗟𝗟𝗔 𝗞𝗛𝗔 ⛱️\n\n" * 50,
    "{target} 𝗠𝗔𝗔 𝗖𝗛𝗨𝗗𝗔 🕯️\n\n" * 50,
    "{target} 𝗖𝗛𝗨𝗣 𝗥𝗡𝗗𝗬𝗞𝗘 🔮\n\n" * 50,
    "{target} 1 2 3 𝗧𝗠𝗥 💠\n\n" * 50,
    "{target} 𝗟𝗨𝗡 𝗧𝗘 𝗩𝗔𝗝 🪝\n\n" * 50,
]

# =====================================================================
# AUTO-SPEED & TURBO CONFIGURATION
# =====================================================================
NORMAL_DELAY = 0.08      # Fast base speed
BOOST_DELAY = 0.02       # Turbo speed when interference is detected
BOOST_DURATION = 40      # Iterations to stay in turbo mode
CHECK_INTERVAL = 4       # Check current title every N iterations
MIN_NC_INTERVAL_SECONDS = 0.02

# =====================================================================
# SPAM RELAY LOOP CONFIGURATION
# =====================================================================
SPAM_TURN_SECONDS = 5.0  # Each bot spams continuously for 5 seconds per turn
SPAM_SEND_DELAY = 0.15   # Small pause between messages within a bot's 5s turn

DEFAULT_DATA: dict[str, Any] = {
    "sudo": [],
    "bot_ids": [],
    "banner_file_id": DEFAULT_BANNER,
    "nc_interval_seconds": NORMAL_DELAY,
}

data: dict[str, Any] = {}

# Per-chat parallel bot tasks: {chat_id: {"bot_0": Task, "bot_1": Task, ...}}
active_nc_tasks: dict[int, dict[str, asyncio.Task]] = {}
active_nc_meta: dict[int, dict[str, Any]] = {}

# Per-chat rotating spam loop task: {chat_id: Task}
active_spam_tasks: dict[int, asyncio.Task] = {}
active_spam_meta: dict[int, dict[str, Any]] = {}

running_bots: list[Any] = []
running_bot_info: list[dict[str, Any]] = []

_boost_state: dict[int, int] = {}
_last_set_title: dict[int, str] = {}
_promote_locks: dict[int, asyncio.Lock] = {}


def format_duration(seconds: float) -> str:
    total = max(0, int(seconds))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    mins, secs = divmod(rem, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    if mins:
        parts.append(f"{mins}m")
    parts.append(f"{secs}s")
    return " ".join(parts)


def get_all_bot_ids() -> list[int]:
    """Return unique bot IDs from BOT_TOKENS + any extra IDs saved via /addbot."""
    merged: list[int] = list(TOKEN_BOT_IDS)
    for bid in data.get("bot_ids", []):
        if bid not in merged:
            merged.append(bid)
    return merged


def load_data() -> dict[str, Any]:
    try:
        saved = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        merged = DEFAULT_DATA.copy()
        merged.update(saved)
        if not merged.get("banner_file_id") and DEFAULT_BANNER:
            merged["banner_file_id"] = DEFAULT_BANNER
        return merged
    except (OSError, json.JSONDecodeError):
        return DEFAULT_DATA.copy()


def save_data() -> None:
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def is_owner(user_id: int) -> bool:
    return user_id == OWNER_ID


def is_sudo(user_id: int) -> bool:
    return is_owner(user_id) or user_id in data["sudo"]


async def require_sudo(update: Update) -> bool:
    user = update.effective_user
    if not user or not is_sudo(user.id):
        if update.effective_message:
            await update.effective_message.reply_text(
                " 𝐋ᴇᴀᴅᴇʀ 𝐗 𝐒ᴇɴᴘᴀɪ 𝙺𝙾 𝙱𝙰𝙰𝙿 𝙱𝙰𝙽𝙰 𝙿𝙴𝙷𝙻𝙴😮‍💨."
            )
        return False
    return True


async def require_group(update: Update) -> bool:
    chat = update.effective_chat
    if not chat or chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        await update.effective_message.reply_text(
            "⚠️ Use this command inside the target group."
        )
        return False
    return True


# =====================================================================
# AUTO-PROMOTE & ADMIN HELPER
# =====================================================================
async def _promote_all_other_bots(promoter_bot: Any, chat_id: int) -> list[str]:
    """Promote all other bots from BOT_TOKENS (and saved bot_ids) in the given chat."""
    lock = _promote_locks.setdefault(chat_id, asyncio.Lock())
    results: list[str] = []
    async with lock:
        promoter_id = promoter_bot.id
        target_ids = [bid for bid in get_all_bot_ids() if bid != promoter_id]
        for bot_id in target_ids:
            try:
                await promoter_bot.promote_chat_member(
                    chat_id=chat_id,
                    user_id=bot_id,
                    can_manage_chat=True,
                    can_delete_messages=False,
                    can_manage_video_chats=False,
                    can_restrict_members=False,
                    can_promote_members=False,
                    can_change_info=True,
                    can_invite_users=True,
                    can_pin_messages=False,
                    can_manage_topics=False,
                )
                results.append(f"✅ {bot_id}")
            except Exception as exc:
                results.append(f"❌ {bot_id}: {str(exc)[:80]}")
    return results


async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Automatically promote all other script bots when this bot is made admin in a group."""
    mcm = update.my_chat_member
    if not mcm:
        return
    chat = mcm.chat
    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return

    old_m = mcm.old_chat_member
    new_m = mcm.new_chat_member

    is_now_admin = new_m.status == ChatMemberStatus.ADMINISTRATOR
    can_promote_now = bool(getattr(new_m, "can_promote_members", False))
    was_admin_with_promote = (
        old_m.status == ChatMemberStatus.ADMINISTRATOR
        and bool(getattr(old_m, "can_promote_members", False))
    )

    if is_now_admin and can_promote_now and not was_admin_with_promote:
        log.info(
            "Bot %s promoted with can_promote_members in %s — auto-promoting other bots.",
            context.bot.id,
            chat.id,
        )
        results = await _promote_all_other_bots(context.bot, chat.id)
        if results:
            try:
                await context.bot.send_message(
                    chat_id=chat.id,
                    text="⚡ 『 AUTO-PROMOTE RESULTS 』\n" + "\n".join(results),
                )
            except Exception as exc:
                log.warning("Could not send auto-promote summary in %s: %s", chat.id, exc)


# =====================================================================
# PARALLEL AUTO-TURBO NC ENGINE
# =====================================================================
def _current_delay(chat_id: int) -> float:
    if _boost_state.get(chat_id, 0) > 0:
        return BOOST_DELAY
    return max(
        MIN_NC_INTERVAL_SECONDS,
        float(data.get("nc_interval_seconds", NORMAL_DELAY)),
    )


def _trigger_boost(chat_id: int) -> None:
    if _boost_state.get(chat_id, 0) == 0:
        log.info("[BOOST] Interference detected in %s — switching to TURBO (%ss)", chat_id, BOOST_DELAY)
    _boost_state[chat_id] = BOOST_DURATION


def _tick_boost(chat_id: int) -> None:
    if _boost_state.get(chat_id, 0) > 0:
        _boost_state[chat_id] -= 1
        if _boost_state[chat_id] == 0:
            log.info("[BOOST] Chat %s — returning to normal speed.", chat_id)


async def safe_set_title(bot: Any, chat_id: int, title: str) -> bool:
    try:
        await asyncio.wait_for(bot.set_chat_title(chat_id=chat_id, title=title), timeout=6)
        return True
    except RetryAfter as exc:
        wait = min(exc.retry_after, 15) + random.uniform(0.1, 0.5)
        await asyncio.sleep(wait)
        return False
    except (TimedOut, NetworkError):
        await asyncio.sleep(0.5)
        return False
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        err = str(exc).lower()
        if "flood" in err or "too many" in err:
            await asyncio.sleep(2.0)
        elif "rights" in err or "not enough" in err or "forbidden" in err:
            await asyncio.sleep(3.0)
        else:
            await asyncio.sleep(0.3)
        return False


async def _bot_nc_worker(
    bot: Any,
    chat_id: int,
    templates: list[str],
    target: str,
    bot_index: int,
) -> None:
    """Dedicated high-speed worker for a single bot in a chat."""
    await asyncio.sleep(bot_index * 0.05)
    idx = bot_index
    check_counter = 0

    try:
        while True:
            template = templates[idx % len(templates)]
            title = template.replace("{target}", target)[:128]

            check_counter += 1
            if check_counter >= CHECK_INTERVAL:
                check_counter = 0
                try:
                    chat_info = await asyncio.wait_for(bot.get_chat(chat_id), timeout=6)
                    actual_title = chat_info.title or ""
                    expected = _last_set_title.get(chat_id, "")
                    if expected and actual_title != expected:
                        _trigger_boost(chat_id)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    pass

            success = await safe_set_title(bot, chat_id, title)
            if success:
                _last_set_title[chat_id] = title
                _tick_boost(chat_id)
                idx += 1

            await asyncio.sleep(_current_delay(chat_id))
    except asyncio.CancelledError:
        raise


def _cancel_chat_nc(chat_id: int) -> bool:
    tasks = active_nc_tasks.pop(chat_id, None)
    active_nc_meta.pop(chat_id, None)
    _boost_state.pop(chat_id, None)
    _last_set_title.pop(chat_id, None)
    if tasks:
        for task in tasks.values():
            if not task.done():
                task.cancel()
        return True
    return False


# =====================================================================
# ROTATING 5s-PER-BOT SPAM RELAY ENGINE
# =====================================================================
async def _safe_send_spam(bot: Any, chat_id: int, text: str) -> None:
    try:
        await asyncio.wait_for(
            bot.send_message(chat_id=chat_id, text=text),
            timeout=6,
        )
    except RetryAfter as exc:
        await asyncio.sleep(min(exc.retry_after, 5))
    except (TimedOut, NetworkError):
        await asyncio.sleep(0.2)
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        log.warning("Spam send failed in %s: %s", chat_id, str(exc)[:120])
        await asyncio.sleep(0.2)


async def _spam_relay_loop(
    chat_id: int,
    bots: list[Any],
    templates: list[str],
    target: str,
    mode_name: str,
) -> None:
    """Run spam continuously for SPAM_TURN_SECONDS per bot, cycling 1..N then back to 1."""
    msg_idx = 0
    total_bots = len(bots)
    started_at = time.time()

    try:
        while True:
            for bot_idx, bot in enumerate(bots, start=1):
                active_spam_meta[chat_id] = {
                    "mode": mode_name,
                    "target": target,
                    "active_bot": bot_idx,
                    "total_bots": total_bots,
                    "started_at": started_at,
                }
                turn_deadline = time.monotonic() + SPAM_TURN_SECONDS

                while time.monotonic() < turn_deadline:
                    raw = templates[msg_idx % len(templates)]
                    msg_idx += 1
                    text = raw.replace("{target}", target)[:4096]
                    await _safe_send_spam(bot, chat_id, text)

                    remaining = turn_deadline - time.monotonic()
                    if remaining <= 0:
                        break
                    await asyncio.sleep(min(SPAM_SEND_DELAY, remaining))
    except asyncio.CancelledError:
        raise


def _cancel_chat_spam(chat_id: int) -> bool:
    task = active_spam_tasks.pop(chat_id, None)
    active_spam_meta.pop(chat_id, None)
    if task and not task.done():
        task.cancel()
        return True
    return False


# =====================================================================
# COMMAND HANDLERS
# =====================================================================
async def send_menu(update: Update) -> None:
    banner = data.get("banner_file_id")
    if banner:
        try:
            if len(MENU_TEXT) <= 1024:
                await update.effective_message.reply_photo(
                    photo=banner, caption=MENU_TEXT
                )
            else:
                await update.effective_message.reply_photo(photo=banner)
                await update.effective_message.reply_text(MENU_TEXT)
            return
        except Exception:
            log.exception("Saved menu banner could not be sent")
    await update.effective_message.reply_text(MENU_TEXT)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await send_menu(update)


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await send_menu(update)


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    start_time = time.perf_counter()
    msg = await update.effective_message.reply_text("🏓 Checking...")
    ms = (time.perf_counter() - start_time) * 1000
    await msg.edit_text(f"🏓 𝐏𝐎𝐍𝐆\n⚡ Response: {ms:.0f} ms")


async def set_banner(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await require_sudo(update):
        return
    reply = update.effective_message.reply_to_message
    if not reply or not reply.photo:
        await update.effective_message.reply_text(
            "Reply directly to a photo with /setbanner to use it as the menu banner."
        )
        return
    data["banner_file_id"] = reply.photo[-1].file_id
    save_data()
    await update.effective_message.reply_text(
        "✅ Menu banner saved. Send /menu or /start to preview it."
    )


async def add_sudo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_owner(update.effective_user.id):
        await update.effective_message.reply_text("𝐋ᴇᴀᴅᴇʀ 𝐗 𝐒ᴇɴᴘᴀɪ 𝙺𝙾 𝙱𝙰𝙰𝙿 𝙱𝙰𝙽𝙰 𝙿𝙴𝙷𝙻𝙴.")
        return
    if not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_text("Usage: /addsudo <user_id>")
        return
    uid = int(context.args[0])
    if uid not in data["sudo"]:
        data["sudo"].append(uid)
        save_data()
    await update.effective_message.reply_text(f"𝐋ᴇᴀᴅᴇʀ 𝐗 𝐒ᴇɴᴘᴀɪ ᴋᴏ ᴛᴜɴᴇ ʙᴀᴀᴘ ʙᴀɴᴀ ʟɪʏᴀ🤣: {uid}")


async def del_sudo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_owner(update.effective_user.id):
        await update.effective_message.reply_text("𝐋ᴇᴀᴅᴇʀ 𝐗 𝐒ᴇɴᴘᴀɪ Only.")
        return
    if not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_text("Usage: /delsudo <user_id>")
        return
    uid = int(context.args[0])
    data["sudo"] = [x for x in data["sudo"] if x != uid]
    save_data()
    await update.effective_message.reply_text(f"ᴄʜᴀʟ hᴀᴀᴛ ʀɴᴅʏ ᴋᴇ 🤣: {uid}")


async def set_bot_ids(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await require_sudo(update):
        return
    if not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_text("Usage: /addbot <bot_user_id>")
        return
    bot_id = int(context.args[0])
    if bot_id not in data["bot_ids"]:
        data["bot_ids"].append(bot_id)
        save_data()
    await update.effective_message.reply_text(
        f"✅ Bot ID {bot_id} added to the promotion list."
    )


async def give_admin_all(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await require_sudo(update) or not await require_group(update):
        return

    chat_id = update.effective_chat.id
    all_ids = get_all_bot_ids()
    if not all_ids:
        await update.effective_message.reply_text("No bot IDs found in BOT_TOKENS.")
        return

    # Find a running bot in this chat that has can_promote_members
    promoter_bot = context.bot
    for bot in running_bots:
        try:
            member = await bot.get_chat_member(chat_id, bot.id)
            if member.status == ChatMemberStatus.ADMINISTRATOR and getattr(
                member, "can_promote_members", False
            ):
                promoter_bot = bot
                break
        except Exception:
            continue

    results = await _promote_all_other_bots(promoter_bot, chat_id)
    if not results:
        await update.effective_message.reply_text("ℹ️ 𝐍𝐨 𝐨𝐭𝐡𝐞𝐫 𝐛𝐨𝐭𝐬 𝐭𝐨 𝐩𝐫𝐨𝐦𝐨𝐭𝐞.")
        return

    await update.effective_message.reply_text(
        "『 ADMIN PROMOTION RESULTS 』\n" + "\n".join(results)
    )


async def apply_nc(update: Update, context: ContextTypes.DEFAULT_TYPE, index: int):
    """Start parallel per-bot continuous rename loops for /nc1–/nc4."""
    if not await require_sudo(update) or not await require_group(update):
        return
    if not context.args:
        await update.effective_message.reply_text(f"Usage: /nc{index + 1} <target name>")
        return

    chat_id = update.effective_chat.id
    target = " ".join(context.args).strip()
    all_templates = [NC1_TEXT, NC2_TEXT, NC3_TEXT, NC4_TEXT]
    selected = all_templates[index]
    templates = selected if isinstance(selected, list) else [selected]

    _cancel_chat_nc(chat_id)

    bots_to_use = running_bots if running_bots else [context.bot]
    tasks: dict[str, asyncio.Task] = {}
    for bot_idx, bot in enumerate(bots_to_use):
        tasks[f"bot_{bot_idx}"] = asyncio.create_task(
            _bot_nc_worker(bot, chat_id, templates, target, bot_idx)
        )

    active_nc_tasks[chat_id] = tasks
    active_nc_meta[chat_id] = {
        "mode": f"nc{index + 1}",
        "target": target,
        "started_at": time.time(),
    }
    await update.effective_message.reply_text(
        f"⚡ Started /nc{index + 1} parallel loop for {target} with {len(tasks)} bot(s).\n"
        f"Auto-Turbo: ON | Use /stopnc to stop."
    )


async def stop_nc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_sudo(update) or not await require_group(update):
        return
    chat_id = update.effective_chat.id
    if _cancel_chat_nc(chat_id):
        await update.effective_message.reply_text("💎𝐍𝐂 𝐈𝐒 𝐒𝐓𝐎𝐏𝐏𝐄𝐃.")
    else:
        await update.effective_message.reply_text("Nc is not running in this gc 💎.")


async def stop_spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_sudo(update) or not await require_group(update):
        return
    chat_id = update.effective_chat.id
    if _cancel_chat_spam(chat_id):
        await update.effective_message.reply_text("🛑 Spam relay loop stopped in this group.")
    else:
        await update.effective_message.reply_text("ℹ️ No active spam loop in this group.")


async def stop_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_sudo(update):
        return
    nc_count = len(active_nc_tasks)
    spam_count = len(active_spam_tasks)
    for chat_id in list(active_nc_tasks.keys()):
        _cancel_chat_nc(chat_id)
    for chat_id in list(active_spam_tasks.keys()):
        _cancel_chat_spam(chat_id)
    await update.effective_message.reply_text(
        f"🛑 𝔸𝕝𝕝 𝕝𝕠𝕠𝕡 𝕚𝕤 𝕤𝕥𝕠𝕡𝕡𝕖𝕕 ({nc_count} NC group(s), {spam_count} spam group(s))."
    )


async def set_speed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_sudo(update):
        return
    if not context.args:
        current = data.get("nc_interval_seconds", NORMAL_DELAY)
        await update.effective_message.reply_text(
            f"⏱ Base speed: {current}s | Turbo speed: {BOOST_DELAY}s\nUsage: /setspeed <seconds>"
        )
        return
    try:
        speed = max(MIN_NC_INTERVAL_SECONDS, float(context.args[0]))
        data["nc_interval_seconds"] = speed
        save_data()
        await update.effective_message.reply_text(f"✅ Base NC loop speed set to {speed}s.")
    except ValueError:
        await update.effective_message.reply_text("Usage: /setspeed <number>, e.g. /setspeed 0.05")


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_sudo(update):
        return

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    uptime_str = format_duration(time.time() - BOT_START_TIME)

    lines = [
        "📊 𝐋𝐄𝐀𝐃𝐄𝐑 𝐆𝐎𝐃 • 𝐒𝐘𝐒𝐓𝐄𝐌 𝐒𝐓𝐀𝐓𝐔𝐒",
        "━━━━━━━━━━━━━━━━━━",
        f"🕒 Time: {now_str}",
        f"⏱ Uptime: {uptime_str}",
        "",
        f"🤖 Active Bots ({len(running_bot_info)}/{len(BOT_TOKENS)}):",
    ]

    if running_bot_info:
        for idx, info in enumerate(running_bot_info, start=1):
            uname = f"@{info['username']}" if info.get("username") else "NoUsername"
            lines.append(f"  {idx}. 🟢 {uname} ({info['id']})")
    else:
        lines.append("  • None")

    nc_state = f"🟢 RUNNING ({len(active_nc_tasks)} group)" if active_nc_tasks else "⚪ IDLE"
    spam_state = f"🟢 RUNNING ({len(active_spam_tasks)} group)" if active_spam_tasks else "⚪ IDLE"

    lines.extend(
        [
            "",
            "⚙️ Systems:",
            f"  • NC Engine: {nc_state}",
            f"  • Spam Relay: {spam_state}",
            f"  • Auto-Promote: 🟢 ACTIVE ({len(TOKEN_BOT_IDS)} token IDs)",
        ]
    )

    if active_nc_tasks or active_spam_tasks:
        lines.append("")
        lines.append("🔥 Running Loops:")
        for chat_id, tasks in active_nc_tasks.items():
            meta = active_nc_meta.get(chat_id, {})
            boost = _boost_state.get(chat_id, 0)
            speed_label = (
                f"⚡ TURBO ({boost} left)"
                if boost > 0
                else f"🟢 Normal ({_current_delay(chat_id)}s)"
            )
            elapsed = format_duration(time.time() - meta.get("started_at", time.time()))
            lines.append(
                f"  • [NC] Chat {chat_id} | /{meta.get('mode', '?')} ({meta.get('target', '')})\n"
                f"    Bots: {len(tasks)} | {speed_label} | ⏱ {elapsed}"
            )

        for chat_id in active_spam_tasks:
            meta = active_spam_meta.get(chat_id, {})
            elapsed = format_duration(time.time() - meta.get("started_at", time.time()))
            lines.append(
                f"  • [SPAM] Chat {chat_id} | /{meta.get('mode', '?')} ({meta.get('target', '')})\n"
                f"    Turn: Bot {meta.get('active_bot', '?')}/{meta.get('total_bots', '?')} "
                f"({SPAM_TURN_SECONDS:.0f}s) | ⏱ {elapsed}"
            )

    await update.effective_message.reply_text("\n".join(lines))


async def send_announcement(
    update: Update, context: ContextTypes.DEFAULT_TYPE, index: int
):
    if not await require_sudo(update) or not await require_group(update):
        return
    if not context.args:
        await update.effective_message.reply_text(
            f"Usage: /spam{index + 1} <target name>"
        )
        return

    chat_id = update.effective_chat.id
    target = " ".join(context.args).strip()
    spam_lists = [SPAM1_TEXT, SPAM2_TEXT]
    templates = spam_lists[index]
    bots_to_use = running_bots if running_bots else [context.bot]

    _cancel_chat_spam(chat_id)
    mode_name = f"spam{index + 1}"
    active_spam_meta[chat_id] = {
        "mode": mode_name,
        "target": target,
        "active_bot": 1,
        "total_bots": len(bots_to_use),
        "started_at": time.time(),
    }
    active_spam_tasks[chat_id] = asyncio.create_task(
        _spam_relay_loop(
            chat_id=chat_id,
            bots=bots_to_use,
            templates=templates,
            target=target,
            mode_name=mode_name,
        )
    )
    await update.effective_message.reply_text(
        f"🔥 Started /{mode_name} relay loop for {target}\n"
        f"• Bots in rotation: {len(bots_to_use)} (1 → {len(bots_to_use)} → 1)\n"
        f"• Turn duration: {SPAM_TURN_SECONDS:.0f}s per bot\n"
        f"• Stop with /stopspam or /stopall"
    )


def bind_indexed(app: Application, command: str, fn, index: int) -> None:
    async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await fn(update, context, index)

    app.add_handler(CommandHandler(command, callback))


# Shared dedupe cache so a command posted once in a group is processed by only one bot.
_seen_updates: set[tuple[int, int, str]] = set()
_seen_lock = asyncio.Lock()


async def dedupe_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    chat = update.effective_chat
    if not msg or not chat or not msg.text:
        return
    command = msg.text.split()[0].split("@")[0].lower()
    key = (chat.id, msg.message_id, command)
    async with _seen_lock:
        if key in _seen_updates:
            raise ApplicationHandlerStop
        _seen_updates.add(key)
        if len(_seen_updates) > 5000:
            _seen_updates.clear()
            _seen_updates.add(key)


async def run_all_bots() -> None:
    global data, BOT_START_TIME
    if not BOT_TOKENS or OWNER_ID <= 0:
        raise SystemExit(
            "Set BOT_TOKENS (comma-separated) and OWNER_ID environment variables."
        )
    if len(BOT_TOKENS) > 10:
        raise SystemExit("A maximum of 10 bot tokens is supported.")

    BOT_START_TIME = time.time()
    data = load_data()
    apps: list[Application] = []
    running_bots.clear()
    running_bot_info.clear()
    try:
        for number, token in enumerate(BOT_TOKENS, start=1):
            app = Application.builder().token(token).build()
            app.add_handler(MessageHandler(filters.COMMAND, dedupe_command), group=-1)
            app.add_handler(ChatMemberHandler(on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
            app.add_handler(CommandHandler("start", start))
            app.add_handler(CommandHandler("menu", menu))
            app.add_handler(CommandHandler("help", menu))
            app.add_handler(CommandHandler("ping", ping))
            app.add_handler(CommandHandler("stopnc", stop_nc))
            app.add_handler(CommandHandler("stopspam", stop_spam))
            app.add_handler(CommandHandler("stopall", stop_all))
            app.add_handler(CommandHandler("setspeed", set_speed))
            app.add_handler(CommandHandler("status", status_cmd))
            app.add_handler(CommandHandler("setbanner", set_banner))
            app.add_handler(CommandHandler("addsudo", add_sudo))
            app.add_handler(CommandHandler("delsudo", del_sudo))
            app.add_handler(CommandHandler("addbot", set_bot_ids))
            app.add_handler(CommandHandler("giveadminall", give_admin_all))
            for i in range(4):
                bind_indexed(app, f"nc{i + 1}", apply_nc, i)
            for i in range(2):
                bind_indexed(app, f"spam{i + 1}", send_announcement, i)

            apps.append(app)
            running_bots.append(app.bot)
            log.info("Bot %d/%d configured", number, len(BOT_TOKENS))

        # Concurrent boot for all bots
        await asyncio.gather(*[app.initialize() for app in apps])

        for app in apps:
            me = app.bot
            running_bot_info.append(
                {
                    "id": me.id,
                    "username": me.username,
                    "first_name": me.first_name,
                }
            )

        await asyncio.gather(*[app.start() for app in apps])
        await asyncio.gather(
            *[
                app.updater.start_polling(
                    allowed_updates=Update.ALL_TYPES, drop_pending_updates=True
                )
                for app in apps
                if app.updater is not None
            ]
        )

        log.info(
            "LEADER GOD running with %d bot(s) | Base: %ss | Turbo: %ss",
            len(apps),
            data.get("nc_interval_seconds", NORMAL_DELAY),
            BOOST_DELAY,
        )
        await asyncio.Event().wait()
    finally:
        for chat_id in list(active_nc_tasks.keys()):
            _cancel_chat_nc(chat_id)
        for chat_id in list(active_spam_tasks.keys()):
            _cancel_chat_spam(chat_id)
        for app in reversed(apps):
            try:
                if app.updater and app.updater.running:
                    await app.updater.stop()
                if app.running:
                    await app.stop()
                await app.shutdown()
            except Exception:
                log.exception("Error while shutting down a bot")


def main() -> None:
    asyncio.run(run_all_bots())


if __name__ == "__main__":
    main()