# -*- coding: utf-8 -*-
"""Plugin: admin menu logic (subscriptions, broadcast, lock, admin panel, pending, approved files)."""
from config import *
from helpers import _short_hash, is_bot_running
from menus import create_admin_panel, create_subscription_menu
from plugins.admin_tools import _logic_run_all_scripts
from plugins.broadcast import process_broadcast_message

def _logic_subscriptions_panel(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return
    bot.reply_to(message, "💳 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ 𝐌ᴀɴᴀɢᴇᴍᴇɴᴛ", reply_markup=create_subscription_menu())

def _logic_broadcast_init(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return
    msg = bot.reply_to(message, "📢 𝐒ᴇɴᴅ ᴍᴇꜱꜱᴀɢᴇ ᴛᴏ ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴛᴏ ᴀʟʟ ᴀᴄᴛɪᴠᴇ ᴜꜱᴇʀꜱ.\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_broadcast_message)

def _logic_toggle_lock_bot(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return
    lock_state['on'] = not lock_state['on']
    status = "ʟᴏᴄᴋᴇᴅ" if lock_state['on'] else "ᴜɴʟᴏᴄᴋᴇᴅ"
    logger.warning(f"Bot {status} by Admin {message.from_user.id}")
    bot.reply_to(message, f"🔒 𝐁ᴏᴛ ʜᴀꜱ ʙᴇᴇɴ {status}.")

def _logic_admin_panel(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return
    bot.reply_to(message, "👑 𝐀ᴅᴍɪɴ 𝐏ᴀɴᴇʟ\n𝐌ᴀɴᴀɢᴇ ᴀᴅᴍɪɴꜱ.",
                 reply_markup=create_admin_panel())

def _logic_pending_files(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return
    if not pending_approvals:
        bot.reply_to(message, "✅ 𝐍ᴏ ᴩᴇɴᴅɪɴɢ ꜰɪʟᴇꜱ.")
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
    bot.reply_to(message, text, reply_markup=markup, parse_mode='Markdown')

def _build_approved_view():
    rows = []
    for uid, flist in user_files.items():
        if uid in admin_ids:
            continue
        for fn, ft in flist:
            rows.append((uid, fn, ft))
    rows.sort(key=lambda r: (r[0], r[1]))
    text = "🛑 **𝐀ᴩᴩʀᴏᴠᴇᴅ 𝐅ɪʟᴇꜱ** (ᴄᴀɴᴄᴇʟ ᴀɴʏ ꜰɪʟᴇ):\n\n"
    markup = types.InlineKeyboardMarkup(row_width=2)
    if not rows:
        text += "✅ 𝐍ᴏ ᴀᴩᴩʀᴏᴠᴇᴅ ꜰɪʟᴇꜱ."
    for uid, fn, ft in rows[:40]:
        icon = "🟢" if is_bot_running(uid, fn) else "🔴"
        text += f"{icon} `{uid}` • `{fn}` ({ft})\n"
        markup.row(
            types.InlineKeyboardButton(f"{icon} {fn[:22]}", callback_data=f'file_{uid}_{fn}'),
            types.InlineKeyboardButton("🛑 𝐂ᴀɴᴄᴇʟ", callback_data=f'cxl_{uid}_{_short_hash(fn)}')
        )
    if len(rows) > 40:
        text += f"\n... +{len(rows) - 40} ᴍᴏʀᴇ"
    markup.add(types.InlineKeyboardButton("🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐌ᴀɪɴ", callback_data='back_to_main'))
    return text, markup

def _logic_approved_files(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐀ᴅᴍɪɴ ᴩᴇʀᴍɪꜱꜱɪᴏɴꜱ ʀᴇQᴜɪʀᴇᴅ.")
        return
    text, markup = _build_approved_view()
    bot.reply_to(message, text, reply_markup=markup, parse_mode='Markdown')

@bot.message_handler(commands=['subscriptions'])
def command_subscriptions(message): _logic_subscriptions_panel(message)

@bot.message_handler(commands=['broadcast'])
def command_broadcast(message): _logic_broadcast_init(message)

@bot.message_handler(commands=['lockbot'])
def command_lock_bot(message): _logic_toggle_lock_bot(message)

@bot.message_handler(commands=['adminpanel'])
def command_admin_panel(message): _logic_admin_panel(message)

@bot.message_handler(commands=['runningallcode'])
def command_run_all_code(message): _logic_run_all_scripts(message)

@bot.message_handler(commands=['pendingfiles'])
def command_pending_files(message): _logic_pending_files(message)

@bot.message_handler(commands=['approvedfiles'])
def command_approved_files(message): _logic_approved_files(message)
