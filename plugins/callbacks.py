# -*- coding: utf-8 -*-
"""Plugin: main callback-button dispatcher."""
from config import *
from plugins.admin_tools import admin_panel_callback, list_admins_callback, lock_bot_callback, run_all_scripts_callback, stats_callback, subscription_management_callback, unlock_bot_callback
from plugins.admins import add_admin_init_callback, remove_admin_init_callback
from plugins.approval import approve_file_callback, approved_files_callback, cancel_approved_callback, pending_files_callback, reject_file_callback
from plugins.broadcast import broadcast_init_callback, handle_cancel_broadcast, handle_confirm_broadcast
from plugins.file_list import back_to_main_callback, check_files_callback, file_control_callback, speed_callback, updates_channel_callback, upload_callback
from plugins.script_control import delete_bot_callback, logs_bot_callback, restart_bot_callback, start_bot_callback, stop_bot_callback
from plugins.subscriptions import add_subscription_init_callback, check_subscription_init_callback, remove_subscription_init_callback

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    user_id = call.from_user.id
    data = call.data
    logger.info(f"Callback: User={user_id}, Data='{data}'")

    if lock_state['on'] and user_id not in admin_ids and data not in ['back_to_main', 'speed', 'stats', 'updates_channel']:
        bot.answer_callback_query(call.id, "⚠️ 𝐁ᴏᴛ ʟᴏᴄᴋᴇᴅ ʙʏ ᴀᴅᴍɪɴ.", show_alert=True)
        return
    try:
        if data == 'upload': upload_callback(call)
        elif data == 'check_files': check_files_callback(call)
        elif data == 'updates_channel': updates_channel_callback(call)
        elif data.startswith('file_'): file_control_callback(call)
        elif data.startswith('start_'): start_bot_callback(call)
        elif data.startswith('stop_'): stop_bot_callback(call)
        elif data.startswith('restart_'): restart_bot_callback(call)
        elif data.startswith('delete_'): delete_bot_callback(call)
        elif data.startswith('logs_'): logs_bot_callback(call)
        elif data == 'speed': speed_callback(call)
        elif data == 'back_to_main': back_to_main_callback(call)
        elif data.startswith('confirm_broadcast_'): handle_confirm_broadcast(call)
        elif data == 'cancel_broadcast': handle_cancel_broadcast(call)
        elif data.startswith('approve_'): approve_file_callback(call)
        elif data.startswith('reject_'): reject_file_callback(call)
        elif data == 'pending_files': pending_files_callback(call)
        elif data == 'approved_files': admin_required_callback(call, approved_files_callback)
        elif data.startswith('cxl_'): admin_required_callback(call, cancel_approved_callback)
        elif data.startswith('cx_'): admin_required_callback(call, cancel_approved_callback)
        elif data == 'subscription': admin_required_callback(call, subscription_management_callback)
        elif data == 'stats': stats_callback(call)
        elif data == 'lock_bot': admin_required_callback(call, lock_bot_callback)
        elif data == 'unlock_bot': admin_required_callback(call, unlock_bot_callback)
        elif data == 'run_all_scripts': admin_required_callback(call, run_all_scripts_callback)
        elif data == 'broadcast': admin_required_callback(call, broadcast_init_callback)
        elif data == 'admin_panel': admin_required_callback(call, admin_panel_callback)
        elif data == 'add_admin': owner_required_callback(call, add_admin_init_callback)
        elif data == 'remove_admin': owner_required_callback(call, remove_admin_init_callback)
        elif data == 'list_admins': admin_required_callback(call, list_admins_callback)
        elif data == 'add_subscription': admin_required_callback(call, add_subscription_init_callback)
        elif data == 'remove_subscription': admin_required_callback(call, remove_subscription_init_callback)
        elif data == 'check_subscription': admin_required_callback(call, check_subscription_init_callback)
        else:
            bot.answer_callback_query(call.id, "Unknown action.")
    except Exception as e:
        logger.error(f"Error handling callback '{data}': {e}", exc_info=True)
        try: bot.answer_callback_query(call.id, "Error processing request.", show_alert=True)
        except Exception as e_ans: logger.error(f"Failed to answer callback: {e_ans}")

def admin_required_callback(call, func_to_run):
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.", show_alert=True)
        return
    func_to_run(call)

def owner_required_callback(call, func_to_run):
    if call.from_user.id != OWNER_ID:
        bot.answer_callback_query(call.id, "⚠️ 𝐎ᴡɴᴇʀ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.", show_alert=True)
        return
    func_to_run(call)
