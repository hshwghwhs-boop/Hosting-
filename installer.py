# -*- coding: utf-8 -*-
"""Auto-install missing Python/Node packages for hosted scripts."""
from config import *
from helpers import report_error

def attempt_install_pip(module_name, message, owner_id=None):
    package_name = TELEGRAM_MODULES.get(module_name.lower(), module_name)
    if package_name is None:
        return False
    try:
        bot.reply_to(message, f"🐍 𝐈ɴꜱᴛᴀʟʟɪɴɢ `{package_name}`...", parse_mode='Markdown')
        command = [sys.executable, '-m', 'pip', 'install', package_name]
        result = subprocess.run(command, capture_output=True, text=True, check=False, encoding='utf-8', errors='ignore')
        if result.returncode == 0:
            bot.reply_to(message, f"✅ 𝐏ᴀᴄᴋᴀɢᴇ `{package_name}` 𝐈ɴꜱᴛᴀʟʟᴇᴅ.", parse_mode='Markdown')
            return True
        else:
            error_msg = f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ 𝐈ɴꜱᴛᴀʟʟ `{package_name}`.\n```\n{result.stderr or result.stdout}\n```"
            if len(error_msg) > 4000: error_msg = error_msg[:4000] + "\n... (truncated)"
            report_error(message, owner_id, error_msg, parse_mode='Markdown')
            return False
    except Exception as e:
        report_error(message, owner_id, f"❌ 𝐄ʀʀᴏʀ: {str(e)}")
        return False

def attempt_install_npm(module_name, user_folder, message, owner_id=None):
    try:
        bot.reply_to(message, f"🟠 𝐈ɴꜱᴛᴀʟʟɪɴɢ `{module_name}`...", parse_mode='Markdown')
        command = ['npm', 'install', module_name]
        result = subprocess.run(command, capture_output=True, text=True, check=False, cwd=user_folder, encoding='utf-8', errors='ignore')
        if result.returncode == 0:
            bot.reply_to(message, f"✅ 𝐍ᴏᴅᴇ 𝐏ᴀᴄᴋᴀɢᴇ `{module_name}` 𝐈ɴꜱᴛᴀʟʟᴇᴅ.", parse_mode='Markdown')
            return True
        else:
            error_msg = f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ 𝐈ɴꜱᴛᴀʟʟ `{module_name}`.\n```\n{result.stderr or result.stdout}\n```"
            if len(error_msg) > 4000: error_msg = error_msg[:4000] + "\n... (truncated)"
            report_error(message, owner_id, error_msg, parse_mode='Markdown')
            return False
    except FileNotFoundError:
         report_error(message, owner_id, "❌ 'npm' ɴᴏᴛ ꜰᴏᴜɴᴅ.")
         return False
    except Exception as e:
        report_error(message, owner_id, f"❌ 𝐄ʀʀᴏʀ: {str(e)}")
        return False

TELEGRAM_MODULES = {
    'telebot': 'pyTelegramBotAPI',
    'telegram': 'python-telegram-bot',
    'python_telegram_bot': 'python-telegram-bot',
    'aiogram': 'aiogram',
    'pyrogram': 'pyrogram',
    'telethon': 'telethon',
    'telethon.sync': 'telethon',
    'telepot': 'telepot',
    'pytg': 'pytg',
    'tgcrypto': 'tgcrypto',
    'telegram_upload': 'telegram-upload',
    'telegram_send': 'telegram-send',
    'telegram_text': 'telegram-text',
    'mtproto': 'telegram-mtproto',
    'tl': 'telethon',
    'telegram_utils': 'telegram-utils',
    'telegram_logger': 'telegram-logger',
    'telegram_handlers': 'python-telegram-handlers',
    'telegram_redis': 'telegram-redis',
    'telegram_sqlalchemy': 'telegram-sqlalchemy',
    'telegram_payment': 'telegram-payment',
    'telegram_shop': 'telegram-shop-sdk',
    'pytest_telegram': 'pytest-telegram',
    'telegram_debug': 'telegram-debug',
    'telegram_scraper': 'telegram-scraper',
    'telegram_analytics': 'telegram-analytics',
    'telegram_nlp': 'telegram-nlp-toolkit',
    'telegram_ai': 'telegram-ai',
    'telegram_api': 'telegram-api-client',
    'telegram_web': 'telegram-web-integration',
    'telegram_games': 'telegram-games',
    'telegram_quiz': 'telegram-quiz-bot',
    'telegram_ffmpeg': 'telegram-ffmpeg',
    'telegram_media': 'telegram-media-utils',
    'telegram_2fa': 'telegram-twofa',
    'telegram_crypto': 'telegram-crypto-bot',
    'telegram_i18n': 'telegram-i18n',
    'telegram_translate': 'telegram-translate',
    'bs4': 'beautifulsoup4',
    'requests': 'requests',
    'pillow': 'Pillow',
    'cv2': 'opencv-python',
    'yaml': 'PyYAML',
    'dotenv': 'python-dotenv',
    'dateutil': 'python-dateutil',
    'pandas': 'pandas',
    'numpy': 'numpy',
    'flask': 'Flask',
    'django': 'Django',
    'sqlalchemy': 'SQLAlchemy',
    'asyncio': None, 'json': None, 'datetime': None, 'os': None, 'sys': None,
    're': None, 'time': None, 'math': None, 'random': None, 'logging': None,
    'threading': None, 'subprocess':None, 'zipfile':None, 'tempfile':None,
    'shutil':None, 'sqlite3':None, 'psutil': 'psutil', 'atexit': None
}
