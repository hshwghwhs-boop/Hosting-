# -*- coding: utf-8 -*-
"""Inline and reply keyboard menus."""
from config import *

def create_main_menu_inline(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = [
        types.InlineKeyboardButton('📢 𝐔ᴩᴅᴀᴛᴇꜱ 𝐂ʜᴀɴɴᴇʟ', callback_data='updates_channel'),
        types.InlineKeyboardButton('📤 𝐔ᴩʟᴏᴀᴅ 𝐅ɪʟᴇ', callback_data='upload'),
        types.InlineKeyboardButton('📂 𝐂ʜᴇᴄᴋ 𝐅ɪʟᴇꜱ', callback_data='check_files'),
        types.InlineKeyboardButton('⚡ 𝐁ᴏᴛ 𝐒ᴩᴇᴇᴅ', callback_data='speed'),
        types.InlineKeyboardButton('📞 𝐂ᴏɴᴛᴀᴄᴛ 𝐎ᴡɴᴇʀ', url=f'https://t.me/{YOUR_USERNAME.replace("@", "")}')
    ]

    if user_id in admin_ids:
        admin_buttons = [
            types.InlineKeyboardButton('💳 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴꜱ', callback_data='subscription'),
            types.InlineKeyboardButton('📊 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ', callback_data='stats'),
            types.InlineKeyboardButton('🔒 𝐋ᴏᴄᴋ 𝐁ᴏᴛ' if not lock_state['on'] else '🔓 𝐔ɴʟᴏᴄᴋ 𝐁ᴏᴛ',
                                     callback_data='lock_bot' if not lock_state['on'] else 'unlock_bot'),
            types.InlineKeyboardButton('📢 𝐁ʀᴏᴀᴅᴄᴀꜱᴛ', callback_data='broadcast'),
            types.InlineKeyboardButton('👑 𝐀ᴅᴍɪɴ 𝐏ᴀɴᴇʟ', callback_data='admin_panel'),
            types.InlineKeyboardButton('🟢 𝐑ᴜɴ 𝐀ʟʟ 𝐔ꜱᴇʀ 𝐒ᴄʀɪᴩᴛꜱ', callback_data='run_all_scripts'),
            types.InlineKeyboardButton('⏳ 𝐏ᴇɴᴅɪɴɢ 𝐅ɪʟᴇꜱ', callback_data='pending_files')
        ]
        markup.add(buttons[0])
        markup.add(buttons[1], buttons[2])
        markup.add(buttons[3], admin_buttons[0])
        markup.add(admin_buttons[1], admin_buttons[3])
        markup.add(admin_buttons[2], admin_buttons[5])
        markup.add(admin_buttons[6])
        markup.add(types.InlineKeyboardButton('🛑 𝐀ᴩᴩʀᴏᴠᴇᴅ 𝐅ɪʟᴇꜱ', callback_data='approved_files'))
        markup.add(admin_buttons[4])
        markup.add(buttons[4])
    else:
        markup.add(buttons[0])
        markup.add(buttons[1], buttons[2])
        markup.add(buttons[3])
        markup.add(types.InlineKeyboardButton('📊 𝐒ᴛᴀᴛɪꜱᴛɪᴄꜱ', callback_data='stats'))
        markup.add(buttons[4])
    return markup

def create_reply_keyboard_main_menu(user_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    layout_to_use = ADMIN_COMMAND_BUTTONS_LAYOUT_USER_SPEC if user_id in admin_ids else COMMAND_BUTTONS_LAYOUT_USER_SPEC
    for row_buttons_text in layout_to_use:
        markup.add(*[types.KeyboardButton(text) for text in row_buttons_text])
    return markup

def create_control_buttons(script_owner_id, file_name, is_running=True):
    markup = types.InlineKeyboardMarkup(row_width=2)
    if is_running:
        markup.row(
            types.InlineKeyboardButton("🔴 𝐒ᴛᴏᴩ", callback_data=f'stop_{script_owner_id}_{file_name}'),
            types.InlineKeyboardButton("🔄 𝐑ᴇꜱᴛᴀʀᴛ", callback_data=f'restart_{script_owner_id}_{file_name}')
        )
        markup.row(
            types.InlineKeyboardButton("🗑️ 𝐃ᴇʟᴇᴛᴇ", callback_data=f'delete_{script_owner_id}_{file_name}'),
            types.InlineKeyboardButton("📜 𝐋ᴏɢꜱ", callback_data=f'logs_{script_owner_id}_{file_name}')
        )
    else:
        markup.row(
            types.InlineKeyboardButton("🟢 𝐒ᴛᴀʀᴛ", callback_data=f'start_{script_owner_id}_{file_name}'),
            types.InlineKeyboardButton("🗑️ 𝐃ᴇʟᴇᴛᴇ", callback_data=f'delete_{script_owner_id}_{file_name}')
        )
        markup.row(
            types.InlineKeyboardButton("📜 𝐕ɪᴇᴡ 𝐋ᴏɢꜱ", callback_data=f'logs_{script_owner_id}_{file_name}')
        )
    markup.add(types.InlineKeyboardButton("🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐅ɪʟᴇꜱ", callback_data='check_files'))
    return markup

def create_admin_panel():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton('➕ 𝐀ᴅᴅ 𝐀ᴅᴍɪɴ', callback_data='add_admin'),
        types.InlineKeyboardButton('➖ 𝐑ᴇᴍᴏᴠᴇ 𝐀ᴅᴍɪɴ', callback_data='remove_admin')
    )
    markup.row(types.InlineKeyboardButton('📋 𝐋ɪꜱᴛ 𝐀ᴅᴍɪɴꜱ', callback_data='list_admins'))
    markup.row(types.InlineKeyboardButton('🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐌ᴀɪɴ', callback_data='back_to_main'))
    return markup

def create_subscription_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton('➕ 𝐀ᴅᴅ 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ', callback_data='add_subscription'),
        types.InlineKeyboardButton('➖ 𝐑ᴇᴍᴏᴠᴇ 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ', callback_data='remove_subscription')
    )
    markup.row(types.InlineKeyboardButton('🔍 𝐂ʜᴇᴄᴋ 𝐒ᴜʙꜱᴄʀɪᴩᴛɪᴏɴ', callback_data='check_subscription'))
    markup.row(types.InlineKeyboardButton('🔙 𝐁ᴀᴄᴋ ᴛᴏ 𝐌ᴀɪɴ', callback_data='back_to_main'))
    return markup
