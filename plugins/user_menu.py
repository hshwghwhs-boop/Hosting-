# -*- coding: utf-8 -*-
"""Plugin: user menu logic (/start, upload, check files, speed, contact, stats)."""
from config import *
from database import add_active_user, remove_subscription_db
from helpers import get_user_file_count, get_user_file_limit, is_bot_running
from menus import create_reply_keyboard_main_menu

def _logic_send_welcome(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    user_name = message.from_user.first_name
    user_username = message.from_user.username

    if lock_state['on'] and user_id not in admin_ids:
        bot.send_message(chat_id, "⚠️ 𝐁ᴏᴛ ʟᴏᴄᴋᴇᴅ ʙʏ ᴀᴅᴍɪɴ. 𝐓ʀʏ ʟᴀᴛᴇʀ.")
        return

    user_bio = "Could not fetch bio"; photo_file_id = None
    try: user_bio = bot.get_chat(user_id).bio or "No bio"
    except Exception: pass
    try:
        user_profile_photos = bot.get_user_profile_photos(user_id, limit=1)
        if user_profile_photos.photos: photo_file_id = user_profile_photos.photos[0][-1].file_id
    except Exception: pass

    if user_id not in active_users:
        add_active_user(user_id)
        try:
            owner_notification = (f"🎉 𝐍ᴇᴡ 𝐔ꜱᴇʀ!\n👤 𝐍ᴀᴍᴇ: {user_name}\n✳️ 𝐔ꜱᴇʀ: @{user_username or 'N/A'}\n"
                                  f"🆔 𝐈𝐃: `{user_id}`\n📝 𝐁ɪᴏ: {user_bio}")
            bot.send_message(OWNER_ID, owner_notification, parse_mode='Markdown')
            if photo_file_id: bot.send_photo(OWNER_ID, photo_file_id, caption=f"Pic of new user {user_id}")
        except Exception as e: logger.error(f"⚠️ Failed to notify owner: {e}")

    file_limit = get_user_file_limit(user_id)
    current_files = get_user_file_count(user_id)
    limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
    expiry_info = ""
    if user_id == OWNER_ID: user_status = "👑 𝐎ᴡɴᴇʀ"
    elif user_id in admin_ids: user_status = "🛡️ 𝐀ᴅᴍɪɴ"
    elif user_id in user_subscriptions:
        expiry_date = user_subscriptions[user_id].get('expiry')
        if expiry_date and expiry_date > datetime.now():
            user_status = "⭐ 𝐏ʀᴇᴍɪᴜᴍ"; days_left = (expiry_date - datetime.now()).days
            expiry_info = f"\n⏳ 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ ᴇxᴩɪʀᴇꜱ ɪɴ: {days_left} ᴅᴀʏꜱ"
        else: user_status = "🆓 𝐅ʀᴇᴇ 𝐔ꜱᴇʀ (𝐄xᴩɪʀᴇᴅ)"; remove_subscription_db(user_id)
    else: user_status = "🆓 𝐅ʀᴇᴇ 𝐔ꜱᴇʀ"

    welcome_msg_text = (f"〽️ 𝐖ᴇʟᴄᴏᴍᴇ, {user_name}!\n\n🆔 𝐘ᴏᴜʀ 𝐔ꜱᴇʀ 𝐈𝐃: `{user_id}`\n"
                        f"✳️ 𝐔ꜱᴇʀɴᴀᴍᴇ: `@{user_username or 'Not set'}`\n"
                        f"🔰 𝐘ᴏᴜʀ 𝐒ᴛᴀᴛᴜꜱ: {user_status}{expiry_info}\n"
                        f"📁 𝐅ɪʟᴇꜱ 𝐔ᴩʟᴏᴀᴅᴇᴅ: {current_files} / {limit_str}\n\n"
                        f"🤖 𝐇ᴏꜱᴛ & ʀᴜɴ 𝐏ʏᴛʜᴏɴ (`.py`) ᴏʀ 𝐉𝐒 (`.js`) ꜱᴄʀɪᴩᴛꜱ.\n"
                        f"   𝐔ᴩʟᴏᴀᴅ ꜱɪɴɢʟᴇ ꜱᴄʀɪᴩᴛꜱ ᴏʀ `.zip` ᴀʀᴄʜɪᴠᴇꜱ.\n\n"
                        f"👇 𝐔ꜱᴇ ʙᴜᴛᴛᴏɴꜱ ᴏʀ ᴛʏᴩᴇ ᴄᴏᴍᴍᴀɴᴅꜱ.")
    main_reply_markup = create_reply_keyboard_main_menu(user_id)
    try:
        if photo_file_id: bot.send_photo(chat_id, photo_file_id)
        bot.send_message(chat_id, welcome_msg_text, reply_markup=main_reply_markup, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"Error sending welcome: {e}", exc_info=True)
        try: bot.send_message(chat_id, welcome_msg_text, reply_markup=main_reply_markup, parse_mode='Markdown')
        except Exception as fallback_e: logger.error(f"Fallback failed: {fallback_e}")

def _logic_updates_channel(message):
    channel_username = UPDATE_CHANNEL.replace('@', '')
    channel_link = f"https://t.me/{channel_username}"
    text = (
        f"📢 **𝐎ꜰꜰɪᴄɪᴀʟ 𝐔ᴩᴅᴀᴛᴇꜱ 𝐂ʜᴀɴɴᴇʟ**\n\n"
        f"🔗 **𝐋ɪɴᴋ:** {channel_link}\n"
        f"📛 **𝐔ꜱᴇʀɴᴀᴍᴇ:** `@{channel_username}`\n\n"
        f"👆 𝐔ᴩᴀʀ ᴡᴀʟᴇ ʟɪɴᴋ ᴩᴇ ᴄʟɪᴄᴋ ᴋᴀʀᴏ ʏᴀ ᴄᴏᴩʏ ᴋᴀʀᴋᴇ 𝐓ᴇʟᴇɢʀᴀᴍ ᴍᴇ ᴏᴩᴇɴ ᴋᴀʀᴏ.\n\n"
        f"📌 𝐘ᴀʜᴀɴ ᴀᴀᴩᴋᴏ ᴍɪʟᴇɴɢᴇ:\n"
        f"• 𝐁ᴏᴛ ᴋᴇ ɴᴀʏᴇ ꜰᴇᴀᴛᴜʀᴇꜱ\n"
        f"• 𝐁ᴜɢ ꜰɪxᴇꜱ & ᴜᴩᴅᴀᴛᴇꜱ\n"
        f"• 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ ᴩʟᴀɴꜱ\n"
        f"• 𝐂ᴏɴᴛᴀᴄᴛ ᴅᴇᴛᴀɪʟꜱ"
    )
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('📢 𝐎ᴩᴇɴ 𝐂ʜᴀɴɴᴇʟ', url=channel_link))
    bot.reply_to(message, text, reply_markup=markup, parse_mode='Markdown')

def _logic_upload_file(message):
    user_id = message.from_user.id
    if lock_state['on'] and user_id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐁ᴏᴛ ʟᴏᴄᴋᴇᴅ, ᴄᴀɴɴᴏᴛ ᴀᴄᴄᴇᴩᴛ ꜰɪʟᴇꜱ.")
        return
    file_limit = get_user_file_limit(user_id)
    current_files = get_user_file_count(user_id)
    if current_files >= file_limit:
        limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
        bot.reply_to(message, f"⚠️ 𝐅ɪʟᴇ ʟɪᴍɪᴛ ({current_files}/{limit_str}) ʀᴇᴀᴄʜᴇᴅ.")
        return
    bot.reply_to(message, "📤 𝐒ᴇɴᴅ ʏᴏᴜʀ 𝐏ʏᴛʜᴏɴ (`.py`), 𝐉𝐒 (`.js`), ᴏʀ 𝐙𝐈𝐏 (`.zip`) ꜰɪʟᴇ.\n\n⚠️ 𝐍ᴏᴛᴇ: 𝐀ᴅᴍɪɴ ᴀᴩᴩʀᴏᴠᴀʟ ʀᴇQᴜɪʀᴇᴅ.")

def _logic_check_files(message):
    user_id = message.from_user.id
    user_files_list = user_files.get(user_id, [])
    pending_list = pending_approvals.get(user_id, [])

    if not user_files_list and not pending_list:
        bot.reply_to(message, "📂 𝐘ᴏᴜʀ ꜰɪʟᴇꜱ:\n\n(𝐍ᴏ ꜰɪʟᴇꜱ ᴜᴩʟᴏᴀᴅᴇᴅ ʏᴇᴛ)")
        return

    text = "📂 **𝐘ᴏᴜʀ 𝐅ɪʟᴇꜱ:**\n\n"

    if pending_list:
        text += "⏳ **𝐏ᴇɴᴅɪɴɢ 𝐀ᴩᴩʀᴏᴠᴀʟ:**\n"
        for f in pending_list:
            text += f"  • `{f[0]}` ({f[1]}) - ⏳ 𝐖ᴀɪᴛɪɴɢ\n"
        text += "\n"

    if user_files_list:
        text += "✅ **𝐀ᴄᴛɪᴠᴇ 𝐅ɪʟᴇꜱ:**\n"
        markup = types.InlineKeyboardMarkup(row_width=1)
        for file_name, file_type in sorted(user_files_list):
            is_running = is_bot_running(user_id, file_name)
            status_icon = "🟢 𝐑ᴜɴɴɪɴɢ" if is_running else "🔴 𝐒ᴛᴏᴩᴩᴇᴅ"
            btn_text = f"{file_name} ({file_type}) - {status_icon}"
            markup.add(types.InlineKeyboardButton(btn_text, callback_data=f'file_{user_id}_{file_name}'))
        bot.reply_to(message, text, reply_markup=markup, parse_mode='Markdown')
    else:
        bot.reply_to(message, text, parse_mode='Markdown')

def _logic_bot_speed(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    start_time_ping = time.time()
    wait_msg = bot.reply_to(message, "🏃 𝐓ᴇꜱᴛɪɴɢ ꜱᴩᴇᴇᴅ...")
    try:
        bot.send_chat_action(chat_id, 'typing')
        response_time = round((time.time() - start_time_ping) * 1000, 2)
        status = "🔓 𝐔ɴʟᴏᴄᴋᴇᴅ" if not lock_state['on'] else "🔒 𝐋ᴏᴄᴋᴇᴅ"
        if user_id == OWNER_ID: user_level = "👑 𝐎ᴡɴᴇʀ"
        elif user_id in admin_ids: user_level = "🛡️ 𝐀ᴅᴍɪɴ"
        elif user_id in user_subscriptions and user_subscriptions[user_id].get('expiry', datetime.min) > datetime.now(): user_level = "⭐ 𝐏ʀᴇᴍɪᴜᴍ"
        else: user_level = "🆓 𝐅ʀᴇᴇ 𝐔ꜱᴇʀ"
        speed_msg = (f"⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ & 𝐒ᴛᴀᴛᴜꜱ:\n\n⏱️ 𝐀𝐏𝐈 𝐑ᴇꜱᴩᴏɴꜱᴇ 𝐓ɪᴍᴇ: {response_time} ᴍꜱ\n"
                     f"🚦 𝐁ᴏᴛ 𝐒ᴛᴀᴛᴜꜱ: {status}\n"
                     f"👤 𝐘ᴏᴜʀ 𝐋ᴇᴠᴇʟ: {user_level}")
        bot.edit_message_text(speed_msg, chat_id, wait_msg.message_id)
    except Exception as e:
        logger.error(f"Error during speed test: {e}", exc_info=True)
        bot.edit_message_text("❌ 𝐄ʀʀᴏʀ ᴅᴜʀɪɴɢ ꜱᴩᴇᴇᴅ ᴛᴇꜱᴛ.", chat_id, wait_msg.message_id)

def _logic_contact_owner(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('📞 𝐂ᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ', url=f'https://t.me/{YOUR_USERNAME.replace("@", "")}'))
    bot.reply_to(message, "𝐂ʟɪᴄᴋ ᴛᴏ ᴄᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ:", reply_markup=markup)

def _logic_statistics(message):
    user_id = message.from_user.id
    total_users = len(active_users)
    total_files_records = sum(len(files) for files in user_files.values())
    total_pending = sum(len(files) for files in pending_approvals.values())

    running_bots_count = 0
    user_running_bots = 0

    for script_key_iter, script_info_iter in list(bot_scripts.items()):
        s_owner_id, _ = script_key_iter.split('_', 1)
        if is_bot_running(int(s_owner_id), script_info_iter['file_name']):
            running_bots_count += 1
            if int(s_owner_id) == user_id:
                user_running_bots +=1

    stats_msg_base = (f"📊 𝐁ᴏᴛ 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ:\n\n"
                      f"👥 𝐓ᴏᴛᴀʟ 𝐔ꜱᴇʀꜱ: {total_users}\n"
                      f"📂 𝐓ᴏᴛᴀʟ 𝐅ɪʟᴇ 𝐑ᴇᴄᴏʀᴅꜱ: {total_files_records}\n"
                      f"🟢 𝐓ᴏᴛᴀʟ 𝐀ᴄᴛɪᴠᴇ 𝐁ᴏᴛꜱ: {running_bots_count}\n")

    if user_id in admin_ids:
        stats_msg_admin = (f"🔒 𝐁ᴏᴛ 𝐒ᴛᴀᴛᴜꜱ: {'🔴 𝐋ᴏᴄᴋᴇᴅ' if lock_state['on'] else '🟢 𝐔ɴʟᴏᴄᴋᴇᴅ'}\n"
                           f"⏳ 𝐏ᴇɴᴅɪɴɢ 𝐀ᴩᴩʀᴏᴠᴀʟꜱ: {total_pending}\n"
                           f"🤖 𝐘ᴏᴜʀ 𝐑ᴜɴɴɪɴɢ 𝐁ᴏᴛꜱ: {user_running_bots}")
        stats_msg = stats_msg_base + stats_msg_admin
    else:
        stats_msg = stats_msg_base + f"🤖 𝐘ᴏᴜʀ 𝐑ᴜɴɴɪɴɢ 𝐁ᴏᴛꜱ: {user_running_bots}"

    bot.reply_to(message, stats_msg)

@bot.message_handler(commands=['start', 'help'])
def command_send_welcome(message): _logic_send_welcome(message)

@bot.message_handler(commands=['status'])
def command_show_status(message): _logic_statistics(message)

@bot.message_handler(commands=['updateschannel'])
def command_updates_channel(message): _logic_updates_channel(message)

@bot.message_handler(commands=['uploadfile'])
def command_upload_file(message): _logic_upload_file(message)

@bot.message_handler(commands=['checkfiles'])
def command_check_files(message): _logic_check_files(message)

@bot.message_handler(commands=['botspeed'])
def command_bot_speed(message): _logic_bot_speed(message)

@bot.message_handler(commands=['contactowner'])
def command_contact_owner(message): _logic_contact_owner(message)

@bot.message_handler(commands=['statistics'])
def command_statistics(message): _logic_statistics(message)
