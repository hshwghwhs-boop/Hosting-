# -*- coding: utf-8 -*-
"""Plugin: admin tools (run all, stats, lock/unlock, admin panel, list admins)."""
from config import *
from helpers import get_user_folder, is_bot_running
from menus import create_admin_panel, create_main_menu_inline, create_subscription_menu
from plugins.user_menu import _logic_statistics
from runner import run_js_script, run_script

def _logic_run_all_scripts(message_or_call):
    if isinstance(message_or_call, telebot.types.Message):
        admin_user_id = message_or_call.from_user.id
        admin_chat_id = message_or_call.chat.id
        reply_func = lambda text, **kwargs: bot.reply_to(message_or_call, text, **kwargs)
        admin_message_obj_for_script_runner = message_or_call
    elif isinstance(message_or_call, telebot.types.CallbackQuery):
        admin_user_id = message_or_call.from_user.id
        admin_chat_id = message_or_call.message.chat.id
        bot.answer_callback_query(message_or_call.id)
        reply_func = lambda text, **kwargs: bot.send_message(admin_chat_id, text, **kwargs)
        admin_message_obj_for_script_runner = message_or_call.message
    else:
        return

    if admin_user_id not in admin_ids:
        reply_func("⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return

    reply_func("⏳ 𝐒ᴛᴀʀᴛɪɴɢ ᴩʀᴏᴄᴇꜱꜱ ᴛᴏ ʀᴜɴ ᴀʟʟ ᴜꜱᴇʀ ꜱᴄʀɪᴩᴛꜱ...")

    started_count = 0; attempted_users = 0; skipped_files = 0; error_files_details = []
    all_user_files_snapshot = dict(user_files)

    for target_user_id, files_for_user in all_user_files_snapshot.items():
        if not files_for_user: continue
        attempted_users += 1
        user_folder = get_user_folder(target_user_id)

        for file_name, file_type in files_for_user:
            if not is_bot_running(target_user_id, file_name):
                file_path = os.path.join(user_folder, file_name)
                if os.path.exists(file_path):
                    try:
                        if file_type == 'py':
                            threading.Thread(target=run_script, args=(file_path, target_user_id, user_folder, file_name, admin_message_obj_for_script_runner)).start()
                            started_count += 1
                        elif file_type == 'js':
                            threading.Thread(target=run_js_script, args=(file_path, target_user_id, user_folder, file_name, admin_message_obj_for_script_runner)).start()
                            started_count += 1
                        else:
                            error_files_details.append(f"`{file_name}` - Unknown type")
                            skipped_files += 1
                        time.sleep(0.7)
                    except Exception as e:
                        error_files_details.append(f"`{file_name}` - Error")
                        skipped_files += 1
                else:
                    error_files_details.append(f"`{file_name}` - Not found")
                    skipped_files += 1

    summary_msg = (f"✅ 𝐀ʟʟ 𝐔ꜱᴇʀꜱ' 𝐒ᴄʀɪᴩᴛꜱ - 𝐂ᴏᴍᴩʟᴇᴛᴇ:\n\n"
                   f"▶️ 𝐒ᴛᴀʀᴛᴇᴅ: {started_count} ꜱᴄʀɪᴩᴛꜱ.\n"
                   f"👥 𝐔ꜱᴇʀꜱ ᴩʀᴏᴄᴇꜱꜱᴇᴅ: {attempted_users}.\n")
    if skipped_files > 0:
        summary_msg += f"⚠️ 𝐒ᴋɪᴩᴩᴇᴅ/𝐄ʀʀᴏʀ: {skipped_files}\n"
        if error_files_details:
             summary_msg += "𝐃ᴇᴛᴀɪʟꜱ:\n" + "\n".join([f"  - {err}" for err in error_files_details[:5]])

    reply_func(summary_msg, parse_mode='Markdown')

def subscription_management_callback(call):
    bot.answer_callback_query(call.id)
    try:
        bot.edit_message_text("💳 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ 𝐌ᴀɴᴀɢᴇᴍᴇɴᴛ\n𝐒ᴇʟᴇᴄᴛ ᴀᴄᴛɪᴏɴ:",
                              call.message.chat.id, call.message.message_id, reply_markup=create_subscription_menu())
    except Exception as e: logger.error(f"Error: {e}")

def stats_callback(call):
    bot.answer_callback_query(call.id)
    _logic_statistics(call.message)
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                      reply_markup=create_main_menu_inline(call.from_user.id))
    except Exception as e:
        logger.error(f"Error: {e}")

def lock_bot_callback(call):
    lock_state['on'] = True
    logger.warning(f"Bot locked by {call.from_user.id}")
    bot.answer_callback_query(call.id, "🔒 𝐁ᴏᴛ ʟᴏᴄᴋᴇᴅ.")
    try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=create_main_menu_inline(call.from_user.id))
    except Exception as e: logger.error(f"Error: {e}")

def unlock_bot_callback(call):
    lock_state['on'] = False
    logger.warning(f"Bot unlocked by {call.from_user.id}")
    bot.answer_callback_query(call.id, "🔓 𝐁ᴏᴛ ᴜɴʟᴏᴄᴋᴇᴅ.")
    try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=create_main_menu_inline(call.from_user.id))
    except Exception as e: logger.error(f"Error: {e}")

def run_all_scripts_callback(call):
    _logic_run_all_scripts(call)

def admin_panel_callback(call):
    bot.answer_callback_query(call.id)
    try:
        bot.edit_message_text("👑 𝐀ᴅᴍɪɴ 𝐏ᴀɴᴇʟ\n𝐌ᴀɴᴀɢᴇ ᴀᴅᴍɪɴꜱ.",
                              call.message.chat.id, call.message.message_id, reply_markup=create_admin_panel())
    except Exception as e: logger.error(f"Error: {e}")

def list_admins_callback(call):
    bot.answer_callback_query(call.id)
    try:
        admin_list_str = "\n".join(f"- `{aid}` {'(Owner)' if aid == OWNER_ID else ''}" for aid in sorted(list(admin_ids)))
        if not admin_list_str: admin_list_str = "(No admins configured!)"
        bot.edit_message_text(f"👑 𝐂ᴜʀʀᴇɴᴛ 𝐀ᴅᴍɪɴꜱ:\n\n{admin_list_str}", call.message.chat.id,
                              call.message.message_id, reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e: logger.error(f"Error: {e}")
