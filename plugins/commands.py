# -*- coding: utf-8 -*-
"""Plugin: reply-keyboard button text -> logic map, and /ping."""
from config import *
from plugins.admin_menu import _logic_admin_panel, _logic_approved_files, _logic_broadcast_init, _logic_pending_files, _logic_subscriptions_panel, _logic_toggle_lock_bot
from plugins.admin_tools import _logic_run_all_scripts
from plugins.user_menu import _logic_bot_speed, _logic_check_files, _logic_contact_owner, _logic_statistics, _logic_updates_channel, _logic_upload_file

BUTTON_TEXT_TO_LOGIC = {
    "📢 𝐔ᴩᴅᴀᴛᴇꜱ 𝐂ʜᴀɴɴᴇʟ": _logic_updates_channel,
    "📤 𝐔ᴩʟᴏᴀᴅ 𝐅ɪʟᴇ": _logic_upload_file,
    "📂 𝐂ʜᴇᴄᴋ 𝐅ɪʟᴇꜱ": _logic_check_files,
    "⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ": _logic_bot_speed,
    "📞 𝐂ᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ": _logic_contact_owner,
    "📊 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ": _logic_statistics,
    "💳 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴꜱ": _logic_subscriptions_panel,
    "📢 𝐁ʀᴏᴀᴅᴄᴀꜱᴛ": _logic_broadcast_init,
    "🔒 𝐋ᴏᴄᴋ 𝐁ᴏᴛ": _logic_toggle_lock_bot,
    "🟢 𝐑ᴜɴɴɪɴɢ 𝐀ʟʟ 𝐂ᴏᴅᴇ": _logic_run_all_scripts,
    "👑 𝐀ᴅᴍɪɴ 𝐏ᴀɴᴇʟ": _logic_admin_panel,
    "⏳ 𝐏ᴇɴᴅɪɴɢ 𝐅ɪʟᴇꜱ": _logic_pending_files,
    "🛑 𝐀ᴩᴩʀᴏᴠᴇᴅ 𝐅ɪʟᴇꜱ": _logic_approved_files,
}

@bot.message_handler(func=lambda message: message.text in BUTTON_TEXT_TO_LOGIC)
def handle_button_text(message):
    logic_func = BUTTON_TEXT_TO_LOGIC.get(message.text)
    if logic_func: logic_func(message)

@bot.message_handler(commands=['ping'])
def ping(message):
    start_ping_time = time.time()
    msg = bot.reply_to(message, "𝐏ᴏɴɢ!")
    latency = round((time.time() - start_ping_time) * 1000, 2)
    bot.edit_message_text(f"𝐏ᴏɴɢ! 𝐋ᴀᴛᴇɴᴄʏ: {latency} ᴍꜱ", message.chat.id, msg.message_id)
