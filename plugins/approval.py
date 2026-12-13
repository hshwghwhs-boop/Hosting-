# -*- coding: utf-8 -*-
"""Plugin: approve / reject (with reason) / cancel approved file (with reason), pending list."""
from config import *
from database import remove_pending_file, remove_user_file_db, save_user_file
from helpers import _edit_safe, _safe_send, _short_hash, get_user_folder, kill_process_tree
from menus import create_main_menu_inline
from plugins.admin_menu import _build_approved_view
from runner import run_js_script, run_script

def approve_file_callback(call):
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ 𝐀ᴅᴍɪɴ ᴏɴʟʏ.", show_alert=True); return

    try:
        _, user_id_str, file_name = call.data.split('_', 2)
        user_id = int(user_id_str)

        user_pending = pending_approvals.get(user_id, [])
        file_info = next((f for f in user_pending if f[0] == file_name), None)
        if not file_info:
            bot.answer_callback_query(call.id, "⚠️ 𝐀ʟʀᴇᴀᴅʏ ᴩʀᴏᴄᴇꜱꜱᴇᴅ.", show_alert=True)
            return

        file_type = file_info[1]
        user_folder = get_user_folder(user_id)
        file_path = os.path.join(user_folder, file_name)

        if not os.path.exists(file_path):
            bot.answer_callback_query(call.id, f"⚠️ 𝐅ɪʟᴇ ᴍɪꜱꜱɪɴɢ!", show_alert=True)
            remove_pending_file(user_id, file_name)
            return

        bot.answer_callback_query(call.id, "✅ 𝐀ᴩᴩʀᴏᴠᴇᴅ!")

        remove_pending_file(user_id, file_name)
        save_user_file(user_id, file_name, file_type)

        try:
            bot.send_message(
                user_id,
                f"✅ 𝐘ᴏᴜʀ ꜰɪʟᴇ `{file_name}` ᴡᴀꜱ **𝐀𝐏𝐏𝐑𝐎𝐕𝐄𝐃** ʙʏ ᴀᴅᴍɪɴ!\n🚀 𝐒ᴛᴀʀᴛɪɴɢ ɴᴏᴡ...",
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Failed to notify user: {e}")

        if file_type == 'py':
            threading.Thread(target=run_script, args=(file_path, user_id, user_folder, file_name, call.message)).start()
        elif file_type == 'js':
            threading.Thread(target=run_js_script, args=(file_path, user_id, user_folder, file_name, call.message)).start()

        try:
            bot.edit_message_text(
                f"✅ **𝐀𝐏𝐏𝐑𝐎𝐕𝐄𝐃**\n\n"
                f"👤 𝐔ꜱᴇʀ: `{user_id}`\n"
                f"📁 𝐅ɪʟᴇ: `{file_name}`\n"
                f"👮 𝐁ʏ: `{call.from_user.id}`\n"
                f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                call.message.chat.id, call.message.message_id,
                reply_markup=_cancel_markup(user_id, file_name),
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Error editing: {e}")
    except Exception as e:
        logger.error(f"Error in approve: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error.", show_alert=True)

def _reason_text(reason):
    return reason if reason else "ɴᴏᴛ ꜱᴘᴇᴄɪꜰɪᴇᴅ"

def ask_reason(call, action, user_id, file_name, from_list=False):
    """Ask the admin to type a reason (or /skip, /cancel) before rejecting/cancelling a file."""
    label = "ʀᴇᴊᴇᴄᴛ" if action == 'reject' else "ᴄᴀɴᴄᴇʟ"
    text = (f"✍️ 𝐒ᴇɴᴅ ᴛʜᴇ 𝐑𝐄𝐀𝐒𝐎𝐍 ᴛᴏ {label} `{file_name}` (ᴜꜱᴇʀ `{user_id}`).\n\n"
            f"⏭ /skip — ɴᴏ ʀᴇᴀꜱᴏɴ\n❎ /cancel — ᴅᴏɴ'ᴛ {label}")
    try:
        prompt = bot.send_message(call.message.chat.id, text, parse_mode='Markdown')
    except Exception:
        prompt = bot.send_message(call.message.chat.id, text)
    bot.register_next_step_handler(prompt, process_reason, action, user_id, file_name,
                                   call.message.chat.id, call.message.message_id, from_list)

def process_reason(message, action, user_id, file_name, panel_chat_id, panel_msg_id, from_list):
    if message.from_user.id not in admin_ids:
        return
    text = (message.text or "").strip()
    if not message.text:
        prompt = bot.reply_to(message, "⚠️ 𝐏ʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴛʜᴇ ʀᴇᴀꜱᴏɴ ᴀꜱ ᴛᴇxᴛ (/skip ᴏʀ /cancel).")
        bot.register_next_step_handler(prompt, process_reason, action, user_id, file_name,
                                       panel_chat_id, panel_msg_id, from_list)
        return
    low = text.lower().split()[0] if text else ""
    all_buttons = {t for row in (ADMIN_COMMAND_BUTTONS_LAYOUT_USER_SPEC + COMMAND_BUTTONS_LAYOUT_USER_SPEC) for t in row}
    if low.startswith('/cancel') or (text.startswith('/') and not low.startswith('/skip')) or text in all_buttons:
        bot.reply_to(message, "❎ 𝐂ᴀɴᴄᴇʟʟᴇᴅ — ɴᴏ ᴄʜᴀɴɢᴇ ᴍᴀᴅᴇ.")
        return
    reason = None if low.startswith('/skip') else text[:500]
    if action == 'reject':
        do_reject_file(user_id, file_name, message.from_user.id, reason, panel_chat_id, panel_msg_id)
    else:
        do_cancel_file(user_id, file_name, message.from_user.id, reason, panel_chat_id, panel_msg_id, from_list)

def do_reject_file(user_id, file_name, admin_id, reason, panel_chat_id, panel_msg_id):
    if not any(f[0] == file_name for f in pending_approvals.get(user_id, [])):
        bot.send_message(panel_chat_id, "⚠️ 𝐀ʟʀᴇᴀᴅʏ ᴩʀᴏᴄᴇꜱꜱᴇᴅ.")
        return
    remove_pending_file(user_id, file_name)
    file_path = os.path.join(get_user_folder(user_id), file_name)
    if os.path.exists(file_path):
        try: os.remove(file_path)
        except Exception as e: logger.error(f"Error: {e}")

    _safe_send(user_id,
               f"❌ 𝐘ᴏᴜʀ ꜰɪʟᴇ `{file_name}` ᴡᴀꜱ **𝐑𝐄𝐉𝐄𝐂𝐓𝐄𝐃** ʙʏ ᴀᴅᴍɪɴ.\n\n📝 𝐑ᴇᴀꜱᴏɴ: {_reason_text(reason)}",
               'Markdown')
    _edit_safe(
        f"❌ **𝐑𝐄𝐉𝐄𝐂𝐓𝐄𝐃**\n\n"
        f"👤 𝐔ꜱᴇʀ: `{user_id}`\n"
        f"📁 𝐅ɪʟᴇ: `{file_name}`\n"
        f"👮 𝐁ʏ: `{admin_id}`\n"
        f"📝 𝐑ᴇᴀꜱᴏɴ: {_reason_text(reason)}\n"
        f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        panel_chat_id, panel_msg_id)

def reject_file_callback(call):
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ 𝐀ᴅᴍɪɴ ᴏɴʟʏ.", show_alert=True); return
    try:
        _, user_id_str, file_name = call.data.split('_', 2)
        user_id = int(user_id_str)
        if not any(f[0] == file_name for f in pending_approvals.get(user_id, [])):
            bot.answer_callback_query(call.id, "⚠️ 𝐀ʟʀᴇᴀᴅʏ ᴩʀᴏᴄᴇꜱꜱᴇᴅ.", show_alert=True)
            return
        bot.answer_callback_query(call.id, "✍️ 𝐒ᴇɴᴅ ʀᴇᴀꜱᴏɴ")
        ask_reason(call, 'reject', user_id, file_name)
    except Exception as e:
        logger.error(f"Error in reject: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error.", show_alert=True)

def _cancel_markup(user_id, file_name):
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(types.InlineKeyboardButton("🛑 𝐂ᴀɴᴄᴇʟ / 𝐒ᴛᴏᴩ 𝐅ɪʟᴇ", callback_data=f'cx_{user_id}_{_short_hash(file_name)}'))
    return markup

def approved_files_callback(call):
    bot.answer_callback_query(call.id)
    text, markup = _build_approved_view()
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=markup, parse_mode='Markdown')
    except telebot.apihelper.ApiTelegramException as e:
        if "message is not modified" not in str(e): logger.error(f"Error: {e}")
    except Exception as e: logger.error(f"Error: {e}")

def do_cancel_file(user_id, file_name, admin_id, reason, panel_chat_id, panel_msg_id, from_list):
    file_info = next((f for f in user_files.get(user_id, []) if f[0] == file_name), None)
    if not file_info:
        bot.send_message(panel_chat_id, "⚠️ 𝐀ʟʀᴇᴀᴅʏ ʀᴇᴍᴏᴠᴇᴅ/ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return
    script_key = f"{user_id}_{file_name}"

    # 1) stop process if running
    process_info = bot_scripts.get(script_key)
    if process_info:
        kill_process_tree(process_info)
        if script_key in bot_scripts: del bot_scripts[script_key]

    # 2) revoke approval: remove from DB/list, delete script + log
    remove_user_file_db(user_id, file_name)
    user_folder = get_user_folder(user_id)
    for p in (os.path.join(user_folder, file_name),
              os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")):
        if os.path.exists(p):
            try: os.remove(p)
            except Exception as e: logger.error(f"Error deleting {p}: {e}")

    # 3) tell the file owner (with reason)
    _safe_send(user_id,
               f"🛑 𝐘ᴏᴜʀ ꜰɪʟᴇ `{file_name}` ᴡᴀꜱ **𝐂𝐀𝐍𝐂𝐄𝐋𝐋𝐄𝐃** ʙʏ ᴀᴅᴍɪɴ.\n"
               f"𝐈ᴛ ʜᴀꜱ ʙᴇᴇɴ ꜱᴛᴏᴩᴩᴇᴅ ᴀɴᴅ ʀᴇᴍᴏᴠᴇᴅ.\n\n📝 𝐑ᴇᴀꜱᴏɴ: {_reason_text(reason)}",
               'Markdown')

    # 4) update admin panel
    if from_list:
        text, markup = _build_approved_view()
        _edit_safe(text, panel_chat_id, panel_msg_id, reply_markup=markup)
    else:
        _edit_safe(
            f"🛑 **𝐂𝐀𝐍𝐂𝐄𝐋𝐋𝐄𝐃**\n\n"
            f"👤 𝐔ꜱᴇʀ: `{user_id}`\n"
            f"📁 𝐅ɪʟᴇ: `{file_name}`\n"
            f"👮 𝐁ʏ: `{admin_id}`\n"
            f"📝 𝐑ᴇᴀꜱᴏɴ: {_reason_text(reason)}\n"
            f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            panel_chat_id, panel_msg_id)
    bot.send_message(panel_chat_id, f"✅ `{file_name}` ᴄᴀɴᴄᴇʟʟᴇᴅ.", parse_mode='Markdown')

def cancel_approved_callback(call):
    """Admin/Owner: ask for a reason, then stop an already-approved file and revoke approval."""
    try:
        from_list = call.data.startswith('cxl_')
        _, uid_str, fhash = call.data.split('_', 2)
        user_id = int(uid_str)
        file_info = next((f for f in user_files.get(user_id, []) if _short_hash(f[0]) == fhash), None)
        if not file_info:
            bot.answer_callback_query(call.id, "⚠️ 𝐀ʟʀᴇᴀᴅʏ ʀᴇᴍᴏᴠᴇᴅ/ᴄᴀɴᴄᴇʟʟᴇᴅ.", show_alert=True)
            if from_list: approved_files_callback(call)
            return
        bot.answer_callback_query(call.id, "✍️ 𝐒ᴇɴᴅ ʀᴇᴀꜱᴏɴ")
        ask_reason(call, 'cancel', user_id, file_info[0], from_list)
    except Exception as e:
        logger.error(f"Error in cancel_approved: {e}", exc_info=True)
        try: bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception: pass

def pending_files_callback(call):
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ 𝐀ᴅᴍɪɴ ᴏɴʟʏ.", show_alert=True); return

    bot.answer_callback_query(call.id)
    if not pending_approvals:
        try:
            bot.edit_message_text("✅ 𝐍ᴏ ᴩᴇɴᴅɪɴɢ ꜰɪʟᴇꜱ.", call.message.chat.id, call.message.message_id,
                                  reply_markup=create_main_menu_inline(call.from_user.id))
        except Exception as e: logger.error(f"Error: {e}")
        return

    text = "📋 **𝐏ᴇɴᴅɪɴɢ 𝐀ᴩᴩʀᴏᴠᴀʟꜱ:**\n\n"
    markup = types.InlineKeyboardMarkup(row_width=2)
    for uid, files in pending_approvals.items():
        text += f"👤 𝐔ꜱᴇʀ `{uid}`:\n"
        for f in files:
            text += f"  • `{f[0]}` ({f[1]})\n"
            markup.row(
                types.InlineKeyboardButton(f"✅ {f[0][:20]}", callback_data=f'approve_{uid}_{f[0]}'),
                types.InlineKeyboardButton(f"❌ 𝐑ᴇᴊᴇᴄᴛ", callback_data=f'reject_{uid}_{f[0]}')
            )
        text += "\n"
    markup.add(types.InlineKeyboardButton("🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐌ᴀɪɴ", callback_data='back_to_main'))
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=markup, parse_mode='Markdown')
    except Exception as e: logger.error(f"Error: {e}")
