# -*- coding: utf-8 -*-
"""Plugin: add / remove / check user subscriptions."""
from config import *
from database import remove_subscription_db, save_subscription

def add_subscription_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💳 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃 & ᴅᴀʏꜱ (ᴇ.ɢ., `12345678 30`).\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_add_subscription_details)

def process_add_subscription_details(message):
    admin_id_check = message.from_user.id
    if admin_id_check not in admin_ids: bot.reply_to(message, "⚠️ 𝐍ᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ."); return
    if message.text.lower() == '/cancel': bot.reply_to(message, "𝐂ᴀɴᴄᴇʟʟᴇᴅ."); return
    try:
        parts = message.text.split()
        if len(parts) != 2: raise ValueError("Incorrect format")
        sub_user_id = int(parts[0].strip()); days = int(parts[1].strip())
        if sub_user_id <= 0 or days <= 0: raise ValueError("Must be positive")

        current_expiry = user_subscriptions.get(sub_user_id, {}).get('expiry')
        start_date_new_sub = datetime.now()
        if current_expiry and current_expiry > start_date_new_sub: start_date_new_sub = current_expiry
        new_expiry = start_date_new_sub + timedelta(days=days)
        save_subscription(sub_user_id, new_expiry)

        bot.reply_to(message, f"✅ 𝐒ᴜʙ ꜰᴏʀ `{sub_user_id}` ʙʏ {days} ᴅᴀʏꜱ.\n𝐄xᴩɪʀʏ: {new_expiry:%Y-%m-%d}")
        try: bot.send_message(sub_user_id, f"🎉 𝐒ᴜʙ ᴀᴄᴛɪᴠᴀᴛᴇᴅ ʙʏ {days} ᴅᴀʏꜱ! 𝐄xᴩɪʀᴇꜱ: {new_expiry:%Y-%m-%d}.")
        except Exception as e: logger.error(f"Error: {e}")
    except ValueError as e:
        bot.reply_to(message, f"⚠️ 𝐈ɴᴠᴀʟɪᴅ: {e}. 𝐅ᴏʀᴍᴀᴛ: `ID days` ᴏʀ /cancel.")
        msg = bot.send_message(message.chat.id, "💳 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃 & ᴅᴀʏꜱ, ᴏʀ /cancel.")
        bot.register_next_step_handler(msg, process_add_subscription_details)
    except Exception as e: logger.error(f"Error: {e}", exc_info=True); bot.reply_to(message, "Error.")

def remove_subscription_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💳 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃 ᴛᴏ ʀᴇᴍᴏᴠᴇ ꜱᴜʙ.\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_remove_subscription_id)

def process_remove_subscription_id(message):
    admin_id_check = message.from_user.id
    if admin_id_check not in admin_ids: bot.reply_to(message, "⚠️ 𝐍ᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ."); return
    if message.text.lower() == '/cancel': bot.reply_to(message, "𝐂ᴀɴᴄᴇʟʟᴇᴅ."); return
    try:
        sub_user_id_remove = int(message.text.strip())
        if sub_user_id_remove <= 0: raise ValueError("Must be positive")
        if sub_user_id_remove not in user_subscriptions:
            bot.reply_to(message, f"⚠️ 𝐍ᴏ ᴀᴄᴛɪᴠᴇ ꜱᴜʙ."); return
        remove_subscription_db(sub_user_id_remove)
        bot.reply_to(message, f"✅ 𝐒ᴜʙ ʀᴇᴍᴏᴠᴇᴅ.")
        try: bot.send_message(sub_user_id_remove, "ℹ️ 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ ʀᴇᴍᴏᴠᴇᴅ.")
        except Exception as e: logger.error(f"Error: {e}")
    except ValueError:
        bot.reply_to(message, "⚠️ 𝐈ɴᴠᴀʟɪᴅ 𝐈𝐃. /cancel.")
        msg = bot.send_message(message.chat.id, "💳 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃.")
        bot.register_next_step_handler(msg, process_remove_subscription_id)
    except Exception as e: logger.error(f"Error: {e}", exc_info=True); bot.reply_to(message, "Error.")

def check_subscription_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💳 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃 ᴛᴏ ᴄʜᴇᴄᴋ ꜱᴜʙ.\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_check_subscription_id)

def process_check_subscription_id(message):
    admin_id_check = message.from_user.id
    if admin_id_check not in admin_ids: bot.reply_to(message, "⚠️ 𝐍ᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ."); return
    if message.text.lower() == '/cancel': bot.reply_to(message, "𝐂ᴀɴᴄᴇʟʟᴇᴅ."); return
    try:
        sub_user_id_check = int(message.text.strip())
        if sub_user_id_check <= 0: raise ValueError("Must be positive")
        if sub_user_id_check in user_subscriptions:
            expiry_dt = user_subscriptions[sub_user_id_check].get('expiry')
            if expiry_dt:
                if expiry_dt > datetime.now():
                    days_left = (expiry_dt - datetime.now()).days
                    bot.reply_to(message, f"✅ 𝐀ᴄᴛɪᴠᴇ ꜱᴜʙ.\n𝐄xᴩɪʀᴇꜱ: {expiry_dt:%Y-%m-%d %H:%M:%S} ({days_left} ᴅᴀʏꜱ ʟᴇꜰᴛ).")
                else:
                    bot.reply_to(message, f"⚠️ 𝐄xᴩɪʀᴇᴅ ꜱᴜʙ (𝐎ɴ: {expiry_dt:%Y-%m-%d %H:%M:%S}).")
                    remove_subscription_db(sub_user_id_check)
            else: bot.reply_to(message, f"⚠️ 𝐄xᴩɪʀʏ ᴍɪꜱꜱɪɴɢ.")
        else: bot.reply_to(message, f"ℹ️ 𝐍ᴏ ꜱᴜʙ ʀᴇᴄᴏʀᴅ.")
    except ValueError:
        bot.reply_to(message, "⚠️ 𝐈ɴᴠᴀʟɪᴅ 𝐈𝐃. /cancel.")
        msg = bot.send_message(message.chat.id, "💳 𝐄ɴᴛᴇʀ 𝐔ꜱᴇʀ 𝐈𝐃.")
        bot.register_next_step_handler(msg, process_check_subscription_id)
    except Exception as e: logger.error(f"Error: {e}", exc_info=True); bot.reply_to(message, "Error.")
