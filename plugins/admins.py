# -*- coding: utf-8 -*-
"""Plugin: add / remove admins (owner only)."""
from config import *
from database import add_admin_db, remove_admin_db

def add_admin_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "👑 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃 ᴛᴏ ᴩʀᴏᴍᴏᴛᴇ.\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_add_admin_id)

def process_add_admin_id(message):
    owner_id_check = message.from_user.id
    if owner_id_check != OWNER_ID: bot.reply_to(message, "⚠️ 𝐎ᴡɴᴇʀ ᴏɴʟʏ."); return
    if message.text.lower() == '/cancel': bot.reply_to(message, "𝐂ᴀɴᴄᴇʟʟᴇᴅ."); return
    try:
        new_admin_id = int(message.text.strip())
        if new_admin_id <= 0: raise ValueError("ID must be positive")
        if new_admin_id == OWNER_ID: bot.reply_to(message, "⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐎ᴡɴᴇʀ."); return
        if new_admin_id in admin_ids: bot.reply_to(message, f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴅᴍɪɴ."); return
        add_admin_db(new_admin_id)
        bot.reply_to(message, f"✅ `{new_admin_id}` ᴩʀᴏᴍᴏᴛᴇᴅ ᴛᴏ 𝐀ᴅᴍɪɴ.")
        try: bot.send_message(new_admin_id, "🎉 𝐘ᴏᴜ ᴀʀᴇ ɴᴏᴡ 𝐀ᴅᴍɪɴ.")
        except Exception as e: logger.error(f"Error: {e}")
    except ValueError:
        bot.reply_to(message, "⚠️ 𝐈ɴᴠᴀʟɪᴅ 𝐈𝐃. /cancel ᴛᴏ ᴀʙᴏʀᴛ.")
        msg = bot.send_message(message.chat.id, "👑 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃.")
        bot.register_next_step_handler(msg, process_add_admin_id)
    except Exception as e: logger.error(f"Error: {e}", exc_info=True); bot.reply_to(message, "Error.")

def remove_admin_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "👑 𝐄ɴᴛᴇʀ 𝐀ᴅᴍɪɴ 𝐈𝐃 ᴛᴏ ʀᴇᴍᴏᴠᴇ.\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_remove_admin_id)

def process_remove_admin_id(message):
    owner_id_check = message.from_user.id
    if owner_id_check != OWNER_ID: bot.reply_to(message, "⚠️ 𝐎ᴡɴᴇʀ ᴏɴʟʏ."); return
    if message.text.lower() == '/cancel': bot.reply_to(message, "𝐂ᴀɴᴄᴇʟʟᴇᴅ."); return
    try:
        admin_id_remove = int(message.text.strip())
        if admin_id_remove <= 0: raise ValueError("ID must be positive")
        if admin_id_remove == OWNER_ID: bot.reply_to(message, "⚠️ 𝐂ᴀɴɴᴏᴛ ʀᴇᴍᴏᴠᴇ 𝐎ᴡɴᴇʀ."); return
        if admin_id_remove not in admin_ids: bot.reply_to(message, f"⚠️ 𝐍ᴏᴛ 𝐀ᴅᴍɪɴ."); return
        if remove_admin_db(admin_id_remove):
            bot.reply_to(message, f"✅ 𝐀ᴅᴍɪɴ `{admin_id_remove}` ʀᴇᴍᴏᴠᴇᴅ.")
            try: bot.send_message(admin_id_remove, "ℹ️ 𝐍ᴏ ʟᴏɴɢᴇʀ 𝐀ᴅᴍɪɴ.")
            except Exception as e: logger.error(f"Error: {e}")
        else: bot.reply_to(message, f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ ʀᴇᴍᴏᴠᴇ.")
    except ValueError:
        bot.reply_to(message, "⚠️ 𝐈ɴᴠᴀʟɪᴅ 𝐈𝐃. /cancel.")
        msg = bot.send_message(message.chat.id, "👑 𝐄ɴᴛᴇʀ 𝐀ᴅᴍɪɴ 𝐈𝐃.")
        bot.register_next_step_handler(msg, process_remove_admin_id)
    except Exception as e: logger.error(f"Error: {e}", exc_info=True); bot.reply_to(message, "Error.")
