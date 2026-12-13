# -*- coding: utf-8 -*-
"""Plugin: file list, file control panel, bot speed, back to main."""
from config import *
from helpers import get_user_file_count, get_user_file_limit, is_bot_running
from menus import create_control_buttons, create_main_menu_inline

def updates_channel_callback(call):
    user_id = call.from_user.id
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
    bot.answer_callback_query(call.id)
    try:
        bot.send_message(call.message.chat.id, text, reply_markup=markup, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"Error sending updates channel: {e}")

def upload_callback(call):
    user_id = call.from_user.id
    file_limit = get_user_file_limit(user_id)
    current_files = get_user_file_count(user_id)
    if current_files >= file_limit:
        limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
        bot.answer_callback_query(call.id, f"⚠️ 𝐅ɪʟᴇ ʟɪᴍɪᴛ ʀᴇᴀᴄʜᴇᴅ.", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "📤 𝐒ᴇɴᴅ ʏᴏᴜʀ 𝐏ʏᴛʜᴏɴ (`.py`), 𝐉𝐒 (`.js`), ᴏʀ 𝐙𝐈𝐏 (`.zip`) ꜰɪʟᴇ.\n\n⚠️ 𝐀ᴅᴍɪɴ ᴀᴩᴩʀᴏᴠᴀʟ ʀᴇQᴜɪʀᴇᴅ.")

def check_files_callback(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    user_files_list = user_files.get(user_id, [])
    pending_list = pending_approvals.get(user_id, [])

    if not user_files_list and not pending_list:
        bot.answer_callback_query(call.id, "⚠️ 𝐍ᴏ ꜰɪʟᴇꜱ ᴜᴩʟᴏᴀᴅᴇᴅ.", show_alert=True)
        try:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐌ᴀɪɴ", callback_data='back_to_main'))
            bot.edit_message_text("📂 𝐘ᴏᴜʀ ꜰɪʟᴇꜱ:\n\n(𝐍ᴏ ꜰɪʟᴇꜱ ᴜᴩʟᴏᴀᴅᴇᴅ)", chat_id, call.message.message_id, reply_markup=markup)
        except Exception as e: logger.error(f"Error editing msg: {e}")
        return

    bot.answer_callback_query(call.id)
    text = "📂 **𝐘ᴏᴜʀ 𝐅ɪʟᴇꜱ:**\n\n"
    markup = types.InlineKeyboardMarkup(row_width=1)

    if pending_list:
        text += "⏳ **𝐏ᴇɴᴅɪɴɢ 𝐀ᴩᴩʀᴏᴠᴀʟ:**\n"
        for f in pending_list:
            text += f"  • `{f[0]}` ({f[1]}) - ⏳ 𝐖ᴀɪᴛɪɴɢ\n"
        text += "\n"

    if user_files_list:
        text += "✅ **𝐀ᴄᴛɪᴠᴇ 𝐅ɪʟᴇꜱ:**\n"
        for file_name, file_type in sorted(user_files_list):
            is_running = is_bot_running(user_id, file_name)
            status_icon = "🟢 𝐑ᴜɴɴɪɴɢ" if is_running else "🔴 𝐒ᴛᴏᴩᴩᴇᴅ"
            btn_text = f"{file_name} ({file_type}) - {status_icon}"
            markup.add(types.InlineKeyboardButton(btn_text, callback_data=f'file_{user_id}_{file_name}'))

    markup.add(types.InlineKeyboardButton("🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐌ᴀɪɴ", callback_data='back_to_main'))
    try:
        bot.edit_message_text(text, chat_id, call.message.message_id, reply_markup=markup, parse_mode='Markdown')
    except telebot.apihelper.ApiTelegramException as e:
         if "message is not modified" not in str(e): logger.error(f"Error editing msg: {e}")
    except Exception as e: logger.error(f"Error: {e}", exc_info=True)

def file_control_callback(call):
    try:
        _, script_owner_id_str, file_name = call.data.split('_', 2)
        script_owner_id = int(script_owner_id_str)
        requesting_user_id = call.from_user.id

        if not (requesting_user_id == script_owner_id or requesting_user_id in admin_ids):
            bot.answer_callback_query(call.id, "⚠️ 𝐘ᴏᴜ ᴄᴀɴ ᴏɴʟʏ ᴍᴀɴᴀɢᴇ ʏᴏᴜʀ ᴏᴡɴ ꜰɪʟᴇꜱ.", show_alert=True)
            check_files_callback(call)
            return

        user_files_list = user_files.get(script_owner_id, [])
        if not any(f[0] == file_name for f in user_files_list):
            bot.answer_callback_query(call.id, "⚠️ 𝐅ɪʟᴇ ɴᴏᴛ ꜰᴏᴜɴᴅ.", show_alert=True)
            check_files_callback(call)
            return

        bot.answer_callback_query(call.id)
        is_running = is_bot_running(script_owner_id, file_name)
        status_text = '🟢 𝐑ᴜɴɴɪɴɢ' if is_running else '🔴 𝐒ᴛᴏᴩᴩᴇᴅ'
        file_type = next((f[1] for f in user_files_list if f[0] == file_name), '?')
        try:
            bot.edit_message_text(
                f"⚙️ 𝐂ᴏɴᴛʀᴏʟꜱ ꜰᴏʀ: `{file_name}` ({file_type}) ᴏꜰ 𝐔ꜱᴇʀ `{script_owner_id}`\n𝐒ᴛᴀᴛᴜꜱ: {status_text}",
                call.message.chat.id, call.message.message_id,
                reply_markup=create_control_buttons(script_owner_id, file_name, is_running),
                parse_mode='Markdown'
            )
        except telebot.apihelper.ApiTelegramException as e:
             if "message is not modified" not in str(e): raise
    except (ValueError, IndexError) as ve:
        logger.error(f"Error parsing file control: {ve}")
        bot.answer_callback_query(call.id, "Error: Invalid action.", show_alert=True)
    except Exception as e:
        logger.error(f"Error in file_control: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error occurred.", show_alert=True)

def speed_callback(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    start_cb_ping_time = time.time()
    try:
        bot.edit_message_text("🏃 𝐓ᴇꜱᴛɪɴɢ ꜱᴩᴇᴇᴅ...", chat_id, call.message.message_id)
        bot.send_chat_action(chat_id, 'typing')
        response_time = round((time.time() - start_cb_ping_time) * 1000, 2)
        status = "🔓 𝐔ɴʟᴏᴄᴋᴇᴅ" if not lock_state['on'] else "🔒 𝐋ᴏᴄᴋᴇᴅ"
        if user_id == OWNER_ID: user_level = "👑 𝐎ᴡɴᴇʀ"
        elif user_id in admin_ids: user_level = "🛡️ 𝐀ᴅᴍɪɴ"
        elif user_id in user_subscriptions and user_subscriptions[user_id].get('expiry', datetime.min) > datetime.now(): user_level = "⭐ 𝐏ʀᴇᴍɪᴜᴍ"
        else: user_level = "🆓 𝐅ʀᴇᴇ 𝐔ꜱᴇʀ"
        speed_msg = (f"⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ & 𝐒ᴛᴀᴛᴜꜱ:\n\n⏱️ 𝐀𝐏𝐈 𝐑ᴇꜱᴩᴏɴꜱᴇ 𝐓ɪᴍᴇ: {response_time} ᴍꜱ\n"
                     f"🚦 𝐁ᴏᴛ 𝐒ᴛᴀᴛᴜꜱ: {status}\n"
                     f"👤 𝐘ᴏᴜʀ 𝐋ᴇᴠᴇʟ: {user_level}")
        bot.answer_callback_query(call.id)
        bot.edit_message_text(speed_msg, chat_id, call.message.message_id, reply_markup=create_main_menu_inline(user_id))
    except Exception as e:
         logger.error(f"Error in speed: {e}", exc_info=True)
         bot.answer_callback_query(call.id, "Error.", show_alert=True)

def back_to_main_callback(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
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
        else: user_status = "🆓 𝐅ʀᴇᴇ 𝐔ꜱᴇʀ (𝐄xᴩɪʀᴇᴅ)"
    else: user_status = "🆓 𝐅ʀᴇᴇ 𝐔ꜱᴇʀ"
    main_menu_text = (f"〽️ 𝐖ᴇʟᴄᴏᴍᴇ ʙᴀᴄᴋ, {call.from_user.first_name}!\n\n🆔 𝐈𝐃: `{user_id}`\n"
                      f"🔰 𝐒ᴛᴀᴛᴜꜱ: {user_status}{expiry_info}\n📁 𝐅ɪʟᴇꜱ: {current_files} / {limit_str}\n\n"
                      f"👇 𝐔ꜱᴇ ʙᴜᴛᴛᴏɴꜱ ᴏʀ ᴛʏᴩᴇ ᴄᴏᴍᴍᴀɴᴅꜱ.")
    try:
        bot.answer_callback_query(call.id)
        bot.edit_message_text(main_menu_text, chat_id, call.message.message_id,
                              reply_markup=create_main_menu_inline(user_id), parse_mode='Markdown')
    except telebot.apihelper.ApiTelegramException as e:
         if "message is not modified" not in str(e): logger.error(f"API error: {e}")
    except Exception as e: logger.error(f"Error: {e}", exc_info=True)
