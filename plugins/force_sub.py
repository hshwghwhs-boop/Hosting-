# -*- coding: utf-8 -*-
"""Plugin: Force Subscribe - users must join all FORCE_SUB_CHANNELS."""

from types import SimpleNamespace
from config import *
from helpers import _edit_safe

# ==========================================
# SETTINGS
# ==========================================

_verified_cache = {}

CACHE_SECONDS = 300

_MEMBER_STATUSES = (
    'creator',
    'administrator',
    'member'
)

ALL_CONTENT = [
    'text', 'document', 'photo', 'video', 'audio',
    'voice', 'sticker', 'animation', 'video_note',
    'contact', 'location'
]


# ==========================================
# CHECK CHANNEL MEMBERSHIP
# ==========================================

def _is_member(chat_id, user_id):
    """
    True  = Joined
    False = Not joined
    None  = API error / permission problem
    """

    try:
        member = bot.get_chat_member(chat_id, user_id)

        if member.status in _MEMBER_STATUSES:
            return True

        if (
            member.status == 'restricted'
            and getattr(member, 'is_member', False)
        ):
            return True

        return False

    except Exception as e:
        logger.warning(
            f"Force Subscribe Error | "
            f"Channel: {chat_id} | "
            f"User: {user_id} | "
            f"Error: {e}"
        )

        return None


# ==========================================
# GET MISSING CHANNELS
# ==========================================

def get_missing_channels(user_id):

    missing = []
    checked = {}

    for ch in FORCE_SUB_CHANNELS:

        cid = ch['id']

        if cid not in checked:
            checked[cid] = _is_member(cid, user_id)

        # IMPORTANT:
        # Only confirmed membership is accepted.
        # False or None means verification is required.

        if checked[cid] is not True:
            missing.append(ch)

    return missing


# ==========================================
# VERIFY REQUIREMENT
# ==========================================

def needs_join(user_id):

    if not FORCE_SUB_ENABLED:
        return False

    if not FORCE_SUB_CHANNELS:
        return False

    # Admin and Owner bypass
    if user_id in admin_ids:
        return False

    cached_time = _verified_cache.get(user_id)

    if cached_time:
        if time.time() - cached_time < CACHE_SECONDS:
            return False

    # Check all channels
    missing = get_missing_channels(user_id)

    if missing:
        _verified_cache.pop(user_id, None)
        return True

    _verified_cache[user_id] = time.time()

    return False


# ==========================================
# JOIN BUTTONS
# ==========================================

def _join_markup(missing):

    markup = types.InlineKeyboardMarkup(row_width=1)

    for ch in missing:

        markup.add(
            types.InlineKeyboardButton(
                ch['name'].strip(),
                url=ch['url']
            )
        )

    markup.add(
        types.InlineKeyboardButton(
            "✅ 𝐕ᴇʀɪꜰʏ",
            callback_data='fsub_verify'
        )
    )

    return markup


# ==========================================
# SEND JOIN MESSAGE
# ==========================================

def _send_join_prompt(chat_id, user_id):

    missing = get_missing_channels(user_id)

    if not missing:

        _verified_cache[user_id] = time.time()

        bot.send_message(
            chat_id,
            "✅ 𝐕ᴇʀɪꜰɪᴇᴅ!\n\n"
            "𝐒ᴇɴᴅ /start ᴀɢᴀɪɴ ᴛᴏ ᴜꜱᴇ ᴛʜᴇ ʙᴏᴛ."
        )

        return

    bot.send_message(
        chat_id,

        "🔒 𝐉ᴏɪɴ ᴀʟʟ ᴛʜᴇ ᴄʜᴀɴɴᴇʟꜱ/ɢʀᴏᴜᴩꜱ ʙᴇʟᴏᴡ "
        "ᴛᴏ ᴜꜱᴇ ᴛʜɪꜱ ʙᴏᴛ.\n\n"

        "𝐉ᴏɪɴ ᴇᴠᴇʀʏᴛʜɪɴɢ, ᴛʜᴇɴ ᴛᴀᴩ "
        "✅ 𝐕ᴇʀɪꜰʏ.",

        reply_markup=_join_markup(missing)
    )


# ==========================================
# BLOCK MESSAGES UNTIL JOINED
# ==========================================

@bot.message_handler(
    func=lambda m: (
        m.chat.type == 'private'
        and needs_join(m.from_user.id)
    ),
    content_types=ALL_CONTENT
)
def force_sub_message(message):

    _send_join_prompt(
        message.chat.id,
        message.from_user.id
    )


# ==========================================
# BLOCK CALLBACKS UNTIL JOINED
# ==========================================

@bot.callback_query_handler(
    func=lambda c: (
        c.data != 'fsub_verify'
        and needs_join(c.from_user.id)
    )
)
def force_sub_callback(call):

    bot.answer_callback_query(
        call.id,
        "🔒 𝐉ᴏɪɴ ᴀʟʟ ᴄʜᴀɴɴᴇʟꜱ ꜰɪʀꜱᴛ!",
        show_alert=True
    )

    _send_join_prompt(
        call.message.chat.id,
        call.from_user.id
    )


# ==========================================
# VERIFY BUTTON
# ==========================================

@bot.callback_query_handler(
    func=lambda c: c.data == 'fsub_verify'
)
def force_sub_verify(call):

    user_id = call.from_user.id

    # Admin / Owner bypass
    if user_id in admin_ids:

        _verified_cache[user_id] = time.time()

        bot.answer_callback_query(
            call.id,
            "✅ 𝐕ᴇʀɪꜰɪᴇᴅ!"
        )

        return

    # Always check membership again
    missing = get_missing_channels(user_id)

    if missing:

        _verified_cache.pop(user_id, None)

        bot.answer_callback_query(
            call.id,
            "❌ 𝐘ᴏᴜ ʜᴀᴠᴇ ɴᴏᴛ ᴊᴏɪɴᴇᴅ ᴀʟʟ ʏᴇᴛ!",
            show_alert=True
        )

        try:

            bot.edit_message_reply_markup(
                call.message.chat.id,
                call.message.message_id,
                reply_markup=_join_markup(missing)
            )

        except Exception as e:

            logger.warning(
                f"Force-sub markup update failed: {e}"
            )

        return

    # Verification successful
    _verified_cache[user_id] = time.time()

    bot.answer_callback_query(
        call.id,
        "✅ 𝐕ᴇʀɪꜰɪᴇᴅ!"
    )

    _edit_safe(
        "✅ 𝐕ᴇʀɪꜰɪᴇᴅ! 𝐖ᴇʟᴄᴏᴍᴇ.",
        call.message.chat.id,
        call.message.message_id
    )

    # Send welcome menu
    from plugins.user_menu import _logic_send_welcome

    _logic_send_welcome(
        SimpleNamespace(
            from_user=call.from_user,
            chat=call.message.chat
        )
    )
