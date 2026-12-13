# -*- coding: utf-8 -*-
"""GETO Hosting Bot - main file. Run:  python bot.py
Plugins live in the plugins/ folder; shared code in config/database/helpers/runner/menus.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import *
from helpers import kill_process_tree
from keep_alive import keep_alive

# --- Load plugins (importing them registers their handlers) ---
import plugins.force_sub   # MUST be first: blocks users who have not joined the channels
import plugins.user_menu
import plugins.admin_menu
import plugins.commands
import plugins.file_upload
import plugins.callbacks   # also loads file_list, script_control, admin_tools, broadcast, admins, subscriptions, approval

def cleanup():
    logger.warning("Shutdown. Cleaning up...")
    script_keys_to_stop = list(bot_scripts.keys())
    if not script_keys_to_stop: return
    for key in script_keys_to_stop:
        if key in bot_scripts: kill_process_tree(bot_scripts[key])

atexit.register(cleanup)

if __name__ == '__main__':
    logger.info("="*40 + "\n🤖 Bot Starting Up...\n" +
                f"✅ Admin Approval: {'ON' if ADMIN_APPROVAL_REQUIRED else 'OFF'}\n" + "="*40)
    keep_alive()
    logger.info("🚀 Starting polling...")
    while True:
        try:
            bot.infinity_polling(logger_level=logging.INFO, timeout=60, long_polling_timeout=30)
        except requests.exceptions.ReadTimeout: logger.warning("ReadTimeout. Restarting in 5s..."); time.sleep(5)
        except requests.exceptions.ConnectionError as ce: logger.error(f"ConnectionError: {ce}. Retrying in 15s..."); time.sleep(15)
        except Exception as e:
            logger.critical(f"💥 Error: {e}", exc_info=True)
            time.sleep(30)
        finally: logger.warning("Polling finished. Restarting..."); time.sleep(1)
