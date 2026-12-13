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


TOKEN = os.getenv("BOT_TOKEN")

OWNER_ID = int(os.getenv("OWNER_ID", "0"))

ADMIN_ID = int(os.getenv("ADMIN_ID", str(OWNER_ID)))

YOUR_USERNAME = '@SUPRME_DEFAULTERS'

UPDATE_CHANNEL = '@geto_bot_hub'

ADMIN_APPROVAL_REQUIRED = True

if not TOKEN or not OWNER_ID:
    raise ValueError("BOT_TOKEN or OWNER_ID missing!")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

UPLOAD_BOTS_DIR = os.path.join(BASE_DIR, 'upload_bots')

IROTECH_DIR = os.path.join(BASE_DIR, 'inf')

DATABASE_PATH = os.path.join(IROTECH_DIR, 'bot_data.db')

FREE_USER_LIMIT = 3

SUBSCRIBED_USER_LIMIT = 15

ADMIN_LIMIT = 999

OWNER_LIMIT = float('inf')

os.makedirs(UPLOAD_BOTS_DIR, exist_ok=True)

os.makedirs(IROTECH_DIR, exist_ok=True)

bot = telebot.TeleBot(TOKEN)

bot_scripts = {}

user_subscriptions = {}

user_files = {}

active_users = set()

admin_ids = {ADMIN_ID, OWNER_ID}

lock_state = {'on': False}

pending_approvals = {}

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)

COMMAND_BUTTONS_LAYOUT_USER_SPEC = [
    ["📢 𝐔ᴩᴅᴀᴛᴇꜱ 𝐂ʜᴀɴɴᴇʟ"],
    ["📤 𝐔ᴩʟᴏᴀᴅ 𝐅ɪʟᴇ", "📂 𝐂ʜᴇᴄᴋ 𝐅ɪʟᴇꜱ"],
    ["⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ", "📊 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ"],
    ["📞 𝐂ᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ"]
]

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
