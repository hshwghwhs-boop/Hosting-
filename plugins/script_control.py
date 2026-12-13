# -*- coding: utf-8 -*-
"""Plugin: start / stop / restart / delete / logs of a hosted file."""
from config import *
from database import remove_user_file_db
from helpers import get_user_folder, is_bot_running, kill_process_tree
from menus import create_control_buttons
from plugins.file_list import check_files_callback
from runner import run_js_script, run_script

def start_bot_callback(call):
    try:
        _, script_owner_id_str, file_name = call.data.split('_', 2)
        script_owner_id = int(script_owner_id_str)
        requesting_user_id = call.from_user.id
        chat_id_for_reply = call.message.chat.id

        if not (requesting_user_id == script_owner_id or requesting_user_id in admin_ids):
            bot.answer_callback_query(call.id, "⚠️ 𝐏ᴇʀᴍɪꜱꜱɪᴏɴ ᴅᴇɴɪᴇᴅ.", show_alert=True); return

        user_files_list = user_files.get(script_owner_id, [])
        file_info = next((f for f in user_files_list if f[0] == file_name), None)
        if not file_info:
            bot.answer_callback_query(call.id, "⚠️ 𝐅ɪʟᴇ ɴᴏᴛ ꜰᴏᴜɴᴅ.", show_alert=True); check_files_callback(call); return

        file_type = file_info[1]
        user_folder = get_user_folder(script_owner_id)
        file_path = os.path.join(user_folder, file_name)

        if not os.path.exists(file_path):
            bot.answer_callback_query(call.id, f"⚠️ 𝐅ɪʟᴇ ᴍɪꜱꜱɪɴɢ! 𝐑ᴇ-ᴜᴩʟᴏᴀᴅ.", show_alert=True)
            remove_user_file_db(script_owner_id, file_name); check_files_callback(call); return

        if is_bot_running(script_owner_id, file_name):
            bot.answer_callback_query(call.id, f"⚠️ 𝐀ʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ.", show_alert=True)
            try: bot.edit_message_reply_markup(chat_id_for_reply, call.message.message_id, reply_markup=create_control_buttons(script_owner_id, file_name, True))
            except Exception as e: logger.error(f"Error: {e}")
            return

        bot.answer_callback_query(call.id, f"⏳ 𝐒ᴛᴀʀᴛɪɴɢ {file_name}...")

        if file_type == 'py':
            threading.Thread(target=run_script, args=(file_path, script_owner_id, user_folder, file_name, call.message)).start()
        elif file_type == 'js':
            threading.Thread(target=run_js_script, args=(file_path, script_owner_id, user_folder, file_name, call.message)).start()
        else:
             bot.send_message(chat_id_for_reply, f"❌ 𝐔ɴᴋɴᴏᴡɴ ᴛʏᴩᴇ."); return

        time.sleep(1.5)
        is_now_running = is_bot_running(script_owner_id, file_name)
        status_text = '🟢 𝐑ᴜɴɴɪɴɢ' if is_now_running else '🟡 𝐒ᴛᴀʀᴛɪɴɢ'
        try:
            bot.edit_message_text(
                f"⚙️ 𝐂ᴏɴᴛʀᴏʟꜱ ꜰᴏʀ: `{file_name}` ({file_type}) ᴏꜰ 𝐔ꜱᴇʀ `{script_owner_id}`\n𝐒ᴛᴀᴛᴜꜱ: {status_text}",
                chat_id_for_reply, call.message.message_id,
                reply_markup=create_control_buttons(script_owner_id, file_name, is_now_running), parse_mode='Markdown'
            )
        except telebot.apihelper.ApiTelegramException as e:
             if "message is not modified" not in str(e): raise
    except (ValueError, IndexError) as e:
        bot.answer_callback_query(call.id, "Error: Invalid.", show_alert=True)
    except Exception as e:
        logger.error(f"Error in start_bot: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error starting.", show_alert=True)

def stop_bot_callback(call):
    try:
        _, script_owner_id_str, file_name = call.data.split('_', 2)
        script_owner_id = int(script_owner_id_str)
        requesting_user_id = call.from_user.id
        chat_id_for_reply = call.message.chat.id

        if not (requesting_user_id == script_owner_id or requesting_user_id in admin_ids):
            bot.answer_callback_query(call.id, "⚠️ 𝐏ᴇʀᴍɪꜱꜱɪᴏɴ ᴅᴇɴɪᴇᴅ.", show_alert=True); return

        user_files_list = user_files.get(script_owner_id, [])
        file_info = next((f for f in user_files_list if f[0] == file_name), None)
        if not file_info:
            bot.answer_callback_query(call.id, "⚠️ 𝐅ɪʟᴇ ɴᴏᴛ ꜰᴏᴜɴᴅ.", show_alert=True); check_files_callback(call); return

        file_type = file_info[1]
        script_key = f"{script_owner_id}_{file_name}"

        if not is_bot_running(script_owner_id, file_name):
            bot.answer_callback_query(call.id, f"⚠️ 𝐀ʟʀᴇᴀᴅʏ ꜱᴛᴏᴩᴩᴇᴅ.", show_alert=True)
            try:
                 bot.edit_message_text(
                     f"⚙️ 𝐂ᴏɴᴛʀᴏʟꜱ ꜰᴏʀ: `{file_name}` ({file_type}) ᴏꜰ 𝐔ꜱᴇʀ `{script_owner_id}`\n𝐒ᴛᴀᴛᴜꜱ: 🔴 𝐒ᴛᴏᴩᴩᴇᴅ",
                     chat_id_for_reply, call.message.message_id,
                     reply_markup=create_control_buttons(script_owner_id, file_name, False), parse_mode='Markdown')
            except Exception as e: logger.error(f"Error: {e}")
            return

        bot.answer_callback_query(call.id, f"⏳ 𝐒ᴛᴏᴩᴩɪɴɢ {file_name}...")
        process_info = bot_scripts.get(script_key)
        if process_info:
            kill_process_tree(process_info)
            if script_key in bot_scripts: del bot_scripts[script_key]

        try:
            bot.edit_message_text(
                f"⚙️ 𝐂ᴏɴᴛʀᴏʟꜱ ꜰᴏʀ: `{file_name}` ({file_type}) ᴏꜰ 𝐔ꜱᴇʀ `{script_owner_id}`\n𝐒ᴛᴀᴛᴜꜱ: 🔴 𝐒ᴛᴏᴩᴩᴇᴅ",
                chat_id_for_reply, call.message.message_id,
                reply_markup=create_control_buttons(script_owner_id, file_name, False), parse_mode='Markdown'
            )
        except telebot.apihelper.ApiTelegramException as e:
             if "message is not modified" not in str(e): raise
    except (ValueError, IndexError) as e:
        bot.answer_callback_query(call.id, "Error: Invalid.", show_alert=True)
    except Exception as e:
        logger.error(f"Error in stop_bot: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error stopping.", show_alert=True)

def restart_bot_callback(call):
    try:
        _, script_owner_id_str, file_name = call.data.split('_', 2)
        script_owner_id = int(script_owner_id_str)
        requesting_user_id = call.from_user.id
        chat_id_for_reply = call.message.chat.id

        if not (requesting_user_id == script_owner_id or requesting_user_id in admin_ids):
            bot.answer_callback_query(call.id, "⚠️ 𝐏ᴇʀᴍɪꜱꜱɪᴏɴ ᴅᴇɴɪᴇᴅ.", show_alert=True); return

        user_files_list = user_files.get(script_owner_id, [])
        file_info = next((f for f in user_files_list if f[0] == file_name), None)
        if not file_info:
            bot.answer_callback_query(call.id, "⚠️ 𝐅ɪʟᴇ ɴᴏᴛ ꜰᴏᴜɴᴅ.", show_alert=True); check_files_callback(call); return

        file_type = file_info[1]; user_folder = get_user_folder(script_owner_id)
        file_path = os.path.join(user_folder, file_name); script_key = f"{script_owner_id}_{file_name}"

        if not os.path.exists(file_path):
            bot.answer_callback_query(call.id, f"⚠️ 𝐅ɪʟᴇ ᴍɪꜱꜱɪɴɢ!", show_alert=True)
            remove_user_file_db(script_owner_id, file_name)
            if script_key in bot_scripts: del bot_scripts[script_key]
            check_files_callback(call); return

        bot.answer_callback_query(call.id, f"⏳ 𝐑ᴇꜱᴛᴀʀᴛɪɴɢ {file_name}...")
        if is_bot_running(script_owner_id, file_name):
            process_info = bot_scripts.get(script_key)
            if process_info: kill_process_tree(process_info)
            if script_key in bot_scripts: del bot_scripts[script_key]
            time.sleep(1.5)

        if file_type == 'py':
            threading.Thread(target=run_script, args=(file_path, script_owner_id, user_folder, file_name, call.message)).start()
        elif file_type == 'js':
            threading.Thread(target=run_js_script, args=(file_path, script_owner_id, user_folder, file_name, call.message)).start()
        else:
             bot.send_message(chat_id_for_reply, f"❌ 𝐔ɴᴋɴᴏᴡɴ ᴛʏᴩᴇ."); return

        time.sleep(1.5)
        is_now_running = is_bot_running(script_owner_id, file_name)
        status_text = '🟢 𝐑ᴜɴɴɪɴɢ' if is_now_running else '🟡 𝐒ᴛᴀʀᴛɪɴɢ'
        try:
            bot.edit_message_text(
                f"⚙️ 𝐂ᴏɴᴛʀᴏʟꜱ ꜰᴏʀ: `{file_name}` ({file_type}) ᴏꜰ 𝐔ꜱᴇʀ `{script_owner_id}`\n𝐒ᴛᴀᴛᴜꜱ: {status_text}",
                chat_id_for_reply, call.message.message_id,
                reply_markup=create_control_buttons(script_owner_id, file_name, is_now_running), parse_mode='Markdown'
            )
        except telebot.apihelper.ApiTelegramException as e:
             if "message is not modified" not in str(e): raise
    except (ValueError, IndexError) as e:
        bot.answer_callback_query(call.id, "Error: Invalid.", show_alert=True)
    except Exception as e:
        logger.error(f"Error in restart: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error restarting.", show_alert=True)

def delete_bot_callback(call):
    try:
        _, script_owner_id_str, file_name = call.data.split('_', 2)
        script_owner_id = int(script_owner_id_str)
        requesting_user_id = call.from_user.id
        chat_id_for_reply = call.message.chat.id

        if not (requesting_user_id == script_owner_id or requesting_user_id in admin_ids):
            bot.answer_callback_query(call.id, "⚠️ 𝐏ᴇʀᴍɪꜱꜱɪᴏɴ ᴅᴇɴɪᴇᴅ.", show_alert=True); return

        user_files_list = user_files.get(script_owner_id, [])
        if not any(f[0] == file_name for f in user_files_list):
            bot.answer_callback_query(call.id, "⚠️ 𝐅ɪʟᴇ ɴᴏᴛ ꜰᴏᴜɴᴅ.", show_alert=True); check_files_callback(call); return

        bot.answer_callback_query(call.id, f"🗑️ 𝐃ᴇʟᴇᴛɪɴɢ {file_name}...")
        script_key = f"{script_owner_id}_{file_name}"
        if is_bot_running(script_owner_id, file_name):
            process_info = bot_scripts.get(script_key)
            if process_info: kill_process_tree(process_info)
            if script_key in bot_scripts: del bot_scripts[script_key]
            time.sleep(0.5)

        user_folder = get_user_folder(script_owner_id)
        file_path = os.path.join(user_folder, file_name)
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        deleted_disk = []
        if os.path.exists(file_path):
            try: os.remove(file_path); deleted_disk.append(file_name)
            except OSError as e: logger.error(f"Error deleting: {e}")
        if os.path.exists(log_path):
            try: os.remove(log_path); deleted_disk.append(os.path.basename(log_path))
            except OSError as e: logger.error(f"Error deleting log: {e}")

        remove_user_file_db(script_owner_id, file_name)
        try:
            bot.edit_message_text(
                f"🗑️ `{file_name}` 𝐃ᴇʟᴇᴛᴇᴅ!",
                chat_id_for_reply, call.message.message_id, reply_markup=None, parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Error editing msg: {e}")
    except (ValueError, IndexError) as e:
        bot.answer_callback_query(call.id, "Error: Invalid.", show_alert=True)
    except Exception as e:
        logger.error(f"Error in delete: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error deleting.", show_alert=True)

def logs_bot_callback(call):
    try:
        _, script_owner_id_str, file_name = call.data.split('_', 2)
        script_owner_id = int(script_owner_id_str)
        requesting_user_id = call.from_user.id
        chat_id_for_reply = call.message.chat.id

        if not (requesting_user_id == script_owner_id or requesting_user_id in admin_ids):
            bot.answer_callback_query(call.id, "⚠️ 𝐏ᴇʀᴍɪꜱꜱɪᴏɴ ᴅᴇɴɪᴇᴅ.", show_alert=True); return

        user_folder = get_user_folder(script_owner_id)
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        if not os.path.exists(log_path):
            bot.answer_callback_query(call.id, f"⚠️ 𝐍ᴏ ʟᴏɢꜱ.", show_alert=True); return

        bot.answer_callback_query(call.id)
        try:
            log_content = ""; file_size = os.path.getsize(log_path)
            max_log_kb = 100; max_tg_msg = 4096
            if file_size == 0: log_content = "(Log empty)"
            elif file_size > max_log_kb * 1024:
                 with open(log_path, 'rb') as f: f.seek(-max_log_kb * 1024, os.SEEK_END); log_bytes = f.read()
                 log_content = log_bytes.decode('utf-8', errors='ignore')
                 log_content = f"(Last {max_log_kb} KB)\n...\n" + log_content
            else:
                 with open(log_path, 'r', encoding='utf-8', errors='ignore') as f: log_content = f.read()

            if len(log_content) > max_tg_msg:
                log_content = log_content[-max_tg_msg:]
                first_nl = log_content.find('\n')
                if first_nl != -1: log_content = "...\n" + log_content[first_nl+1:]
                else: log_content = "...\n" + log_content
            if not log_content.strip(): log_content = "(No visible content)"

            bot.send_message(chat_id_for_reply, f"📜 𝐋ᴏɢꜱ ꜰᴏʀ `{file_name}`:\n```\n{log_content}\n```", parse_mode='Markdown')
        except Exception as e:
            logger.error(f"Error reading log: {e}", exc_info=True)
            bot.send_message(chat_id_for_reply, f"❌ 𝐄ʀʀᴏʀ ʀᴇᴀᴅɪɴɢ ʟᴏɢ.")
    except (ValueError, IndexError) as e:
        bot.answer_callback_query(call.id, "Error: Invalid.", show_alert=True)
    except Exception as e:
        logger.error(f"Error in logs: {e}", exc_info=True)
        bot.answer_callback_query(call.id, "Error.", show_alert=True)
