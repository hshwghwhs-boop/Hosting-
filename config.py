
# -*- coding: utf-8 -*-
"""Settings, shared state (users/files/admins/lock), logging and keyboard layouts."""

import telebot
import subprocess
import os
import zipfile
import tempfile
import shutil
from telebot import types
import time
from datetime import datetime, timedelta
import psutil
import sqlite3
import json
import logging
import signal
import threading
import re
import sys
import atexit
import requests
import hashlib


# ==========================================
# BOT CONFIGURATION
# ==========================================

TOKEN = os.getenv("BOT_TOKEN")

OWNER_ID = int(os.getenv("OWNER_ID") or "0")

ADMIN_ID = int(os.getenv("ADMIN_ID") or str(OWNER_ID))

YOUR_USERNAME = '@SUPRME_DEFAULTERS'

UPDATE_CHANNEL = '@geto_bot_hub'


# ==========================================
# FORCE SUBSCRIBE SETTINGS
# ==========================================

FORCE_SUB_ENABLED = True

FORCE_SUB_CHANNELS = [
    {
        "name": "💬 𝐂ʜᴀᴛᴛɪɴɢ 𝐆ʀᴏᴜᴘ 🫶",
        "url": "https://t.me/+Myanhu4a7tllZGU1",
        "id": -1004350454285
    },
    {
        "name": "👑 𝐒ᴜᴅᴏ 𝐔ꜱᴇ ✨ +",
        "url": "https://t.me/GETO_SUDO_USE",
        "id": "@GETO_SUDO_USE"
    },
    {
        "name": "⚡ 𝐒ᴜᴅᴏ 🌸",
        "url": "https://t.me/ABOUT_GETO/50",
        "id": "@ABOUT_GETO"
    },
    {
        "name": "📢 𝐔ᴘᴅᴀᴛᴇ 𝐂ʜᴀɴɴᴇʟ 💌",
        "url": "https://t.me/ABOUT_GETO",
        "id": "@ABOUT_GETO"
    },
    {
        "name": "🤖 𝐁ᴏᴛ 𝐇ᴜʙ 🧸",
        "url": "https://t.me/geto_bot_hub",
        "id": "@geto_bot_hub"
    },
    {
        "name": "📦 𝐌ʏ 𝐁ᴏᴛꜱ 🎀",
        "url": "https://t.me/geto_bot_hub/4",
        "id": -1004350454285
    },
]

# Users must join all configured channels
ADMIN_APPROVAL_REQUIRED = True


# ==========================================
# VALIDATION
# ==========================================

if not TOKEN:
    raise ValueError("BOT_TOKEN missing!")

if not OWNER_ID:
    raise ValueError("OWNER_ID missing or invalid!")


# ==========================================
# DIRECTORIES
# ==========================================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

UPLOAD_BOTS_DIR = os.path.join(BASE_DIR, 'upload_bots')

IROTECH_DIR = os.path.join(BASE_DIR, 'inf')

DATABASE_PATH = os.path.join(IROTECH_DIR, 'bot_data.db')

os.makedirs(UPLOAD_BOTS_DIR, exist_ok=True)

os.makedirs(IROTECH_DIR, exist_ok=True)


# ==========================================
# USER LIMITS
# ==========================================

FREE_USER_LIMIT = 3

SUBSCRIBED_USER_LIMIT = 15

ADMIN_LIMIT = 999

OWNER_LIMIT = float('inf')


# ==========================================
# BOT INITIALIZATION
# ==========================================

bot = telebot.TeleBot(TOKEN)

bot_scripts = {}

user_subscriptions = {}

user_files = {}

active_users = set()


# Only valid IDs are included
admin_ids = {
    uid for uid in (ADMIN_ID, OWNER_ID)
    if uid > 0
}

lock_state = {'on': False}

pending_approvals = {}


# ==========================================
# LOGGING
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


# ==========================================
# USER KEYBOARD
# ==========================================

COMMAND_BUTTONS_LAYOUT_USER_SPEC = [
    ["📢 𝐔ᴩᴅᴀᴛᴇꜱ 𝐂ʜᴀɴɴᴇʟ"],
    ["📤 𝐔ᴩʟᴏᴀᴅ 𝐅ɪʟᴇ", "📂 𝐂ʜᴇᴄᴋ 𝐅ɪʟᴇꜱ"],
    ["⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ", "📊 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ"],
    ["📞 𝐂ᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ"]
]


# ==========================================
# ADMIN KEYBOARD
# ==========================================

ADMIN_COMMAND_BUTTONS_LAYOUT_USER_SPEC = [
    ["📢 𝐔ᴩᴅᴀᴛᴇꜱ 𝐂ʜᴀɴɴᴇʟ"],
    ["📤 𝐔ᴩʟᴏᴀᴅ 𝐅ɪʟᴇ", "📂 𝐂ʜᴇᴄᴋ 𝐅ɪʟᴇꜱ"],
    ["⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ", "📊 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ"],
    ["💳 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴꜱ", "📢 𝐁ʀᴏᴀᴅᴄᴀꜱᴛ"],
    ["🔒 𝐋ᴏᴄᴋ 𝐁ᴏᴛ", "🟢 𝐑ᴜɴɴɪɴɢ 𝐀ʟʟ 𝐂ᴏᴅᴇ"],
    ["⏳ 𝐏ᴇɴᴅɪɴɢ 𝐅ɪʟᴇꜱ", "👑 𝐀ᴅᴍɪɴ 𝐏ᴀɴᴇʟ"],
    ["🛑 𝐀ᴩᴩʀᴏᴠᴇᴅ 𝐅ɪʟᴇꜱ"],
    ["📞 𝐂ᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ"]
]
