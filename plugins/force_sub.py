# -*- coding: utf-8 -*-
"""Plugin: Force Subscribe - users must join all FORCE_SUB_CHANNELS (see config.py) before using the bot.
Admins/Owner are never blocked. Must be imported FIRST in bot.py so it checks before every other handler."""
from types import SimpleNamespace
from config import *
from helpers import _edit_safe

_verified_cache = {}      # user_id -> time of last successful check
CACHE_SECONDS = 300       # re-check membership every 5 minutes
_MEMBER_STATUSES = ('creator', 'administrator', 'member')
ALL_CONTENT = ['text', 'document', 'photo', 'video', 'audio', 'voice', 'sticker',
               'animation', 'video_note', 'contact', 'location']

def _is_member(chat_id, user_id):
    """True = joined, False = not joined, None = could not check (bot not admin / wrong id)."""
    try:
        m = bot.get_chat_member(chat_id, user_id)
        if m.status in _MEMBER_STATUSES:
            return True
        if m.status == 'restricted' and getattr(m, 'is_member', False):
            return True
        return False
    except Exception as e:
        logger.warning(f"Force-sub: cannot check {chat_id} (is bot admin there?): {e}")
        return None

def get_missing_channels(user_id):
    missing, checked = [], {}
    for ch in FORCE_SUB_CHANNELS:
        cid = ch['id']
        if cid not in checked:
            checked[cid] = _is_member(cid, user_id)
        if checked[cid] is False:      # None (cannot check) is treated as joined, so a bad id never blocks everyone
            missing.append(ch)
    return missing

def needs_join(user_id):
    if not FORCE_SUB_ENABLED or not FORCE_SUB_CHANNELS or user_id in admin_ids:
        return False
    t = _verified_cache.get(user_id)
    if t and time.time() - t < CACHE_SECONDS:
        return False
    if get_missing_channels(user_id):
        return True
    _verified_cache[user_id] = time.time()
    return False

def _join_markup(missing):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for ch in missing:
        markup.add(types.InlineKeyboardButton(ch['name'].strip(), url=ch['url']))
    markup.add(types.InlineKeyboardButton("✅ 𝐕ᴇʀɪꜰʏ", callback_data='fsub_verify'))
    return markup

def _send_join_prompt(chat_id, user_id):
    missing = get_missing_channels(user_id)
    if not missing:
        _verified_cache[user_id] = time.time()
        bot.send_message(chat_id, "✅ 𝐕ᴇʀɪꜰɪᴇᴅ! 𝐒ᴇɴᴅ /start ᴀɢᴀɪɴ.")
        return
    bot.send_message(
        chat_id,
        "🔒 𝐉ᴏɪɴ ᴀʟʟ ᴛʜᴇ ᴄʜᴀɴɴᴇʟꜱ/ɢʀᴏᴜᴩꜱ ʙᴇʟᴏᴡ ᴛᴏ ᴜꜱᴇ ᴛʜɪꜱ ʙᴏᴛ.\n\n"
        "𝐉ᴏɪɴ ᴇᴠᴇʀʏᴛʜɪɴɢ, ᴛʜᴇɴ ᴛᴀᴩ ✅ 𝐕ᴇʀɪꜰʏ.",
        reply_markup=_join_markup(missing))

@bot.message_handler(func=lambda m: m.chat.type == 'private' and needs_join(m.from_user.id),
                     content_types=ALL_CONTENT)
def force_sub_message(message):
    _send_join_prompt(message.chat.id, message.from_user.id)

@bot.callback_query_handler(func=lambda c: c.data != 'fsub_verify' and needs_join(c.from_user.id))
def force_sub_callback(call):
    bot.answer_callback_query(call.id, "🔒 𝐉ᴏɪɴ ᴀʟʟ ᴄʜᴀɴɴᴇʟꜱ ꜰɪʀꜱᴛ!", show_alert=True)
    _send_join_prompt(call.message.chat.id, call.from_user.id)

@bot.callback_query_handler(func=lambda c: c.data == 'fsub_verify')
def force_sub_verify(call):
    user_id = call.from_user.id
    missing = [] if user_id in admin_ids else get_missing_channels(user_id)
    if missing:
        bot.answer_callback_query(call.id, "❌ 𝐘ᴏᴜ ʜᴀᴠᴇ ɴᴏᴛ ᴊᴏɪɴᴇᴅ ᴀʟʟ ʏᴇᴛ!", show_alert=True)
        try:
            bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                          reply_markup=_join_markup(missing))
        except Exception:
            pass
        return
    _verified_cache[user_id] = time.time()
    bot.answer_callback_query(call.id, "✅ 𝐕ᴇʀɪꜰɪᴇᴅ!")
    _edit_safe("✅ 𝐕ᴇʀɪꜰɪᴇᴅ! 𝐖ᴇʟᴄᴏᴍᴇ.", call.message.chat.id, call.message.message_id)
    # imported here (not at top) so this plugin registers its handlers BEFORE user_menu does
    from plugins.user_menu import _logic_send_welcome
    _logic_send_welcome(SimpleNamespace(from_user=call.from_user, chat=call.message.chat))
