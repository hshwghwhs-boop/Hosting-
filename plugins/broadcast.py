# -*- coding: utf-8 -*-
"""Plugin: broadcast message to all users."""
from config import *

def broadcast_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "📢 𝐒ᴇɴᴅ ᴍᴇꜱꜱᴀɢᴇ ᴛᴏ ʙʀᴏᴀᴅᴄᴀꜱᴛ.\n/cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    bot.register_next_step_handler(msg, process_broadcast_message)

def process_broadcast_message(message):
    user_id = message.from_user.id
    if user_id not in admin_ids: bot.reply_to(message, "⚠️ 𝐍ᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ."); return
    if message.text and message.text.lower() == '/cancel': bot.reply_to(message, "𝐂ᴀɴᴄᴇʟʟᴇᴅ."); return

    broadcast_content = message.text
    if not broadcast_content and not (message.photo or message.video or message.document or message.sticker or message.voice or message.audio):
         bot.reply_to(message, "⚠️ 𝐄ᴍᴩᴛʏ ᴍᴇꜱꜱᴀɢᴇ. /cancel ᴛᴏ ᴀʙᴏʀᴛ.")
         msg = bot.send_message(message.chat.id, "📢 𝐒ᴇɴᴅ ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴍᴇꜱꜱᴀɢᴇ ᴏʀ /cancel.")
         bot.register_next_step_handler(msg, process_broadcast_message)
         return

    target_count = len(active_users)
    markup = types.InlineKeyboardMarkup()
    markup.row(types.InlineKeyboardButton("✅ 𝐂ᴏɴꜰɪʀᴍ & 𝐒ᴇɴᴅ", callback_data=f"confirm_broadcast_{message.message_id}"),
               types.InlineKeyboardButton("❌ 𝐂ᴀɴᴄᴇʟ", callback_data="cancel_broadcast"))

    preview_text = broadcast_content[:1000].strip() if broadcast_content else "(Media message)"
    bot.reply_to(message, f"⚠️ 𝐂ᴏɴꜰɪʀᴍ 𝐁ʀᴏᴀᴅᴄᴀꜱᴛ:\n\n```\n{preview_text}\n```\n"
                          f"𝐓ᴏ **{target_count}** ᴜꜱᴇʀꜱ. 𝐒ᴜʀᴇ?", reply_markup=markup, parse_mode='Markdown')

def handle_confirm_broadcast(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    if user_id not in admin_ids: bot.answer_callback_query(call.id, "⚠️ 𝐀ᴅᴍɪɴ ᴏɴʟʏ.", show_alert=True); return
    try:
        original_message = call.message.reply_to_message
        if not original_message: raise ValueError("Could not retrieve original message.")

        broadcast_text = None
        broadcast_photo_id = None
        broadcast_video_id = None

        if original_message.text:
            broadcast_text = original_message.text
        elif original_message.photo:
            broadcast_photo_id = original_message.photo[-1].file_id
        elif original_message.video:
            broadcast_video_id = original_message.video.file_id
        else:
            raise ValueError("No text or supported media.")

        bot.answer_callback_query(call.id, "🚀 𝐒ᴛᴀʀᴛɪɴɢ ʙʀᴏᴀᴅᴄᴀꜱᴛ...")
        bot.edit_message_text(f"📢 𝐁ʀᴏᴀᴅᴄᴀꜱᴛɪɴɢ ᴛᴏ {len(active_users)} ᴜꜱᴇʀꜱ...",
                              chat_id, call.message.message_id, reply_markup=None)
        thread = threading.Thread(target=execute_broadcast, args=(
            broadcast_text, broadcast_photo_id, broadcast_video_id,
            original_message.caption if (broadcast_photo_id or broadcast_video_id) else None,
            chat_id))
        thread.start()
    except ValueError as ve:
        logger.error(f"Error: {ve}")
        bot.edit_message_text(f"❌ 𝐄ʀʀᴏʀ: {ve}", chat_id, call.message.message_id, reply_markup=None)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        bot.edit_message_text("❌ 𝐔ɴᴇxᴩᴇᴄᴛᴇᴅ ᴇʀʀᴏʀ.", chat_id, call.message.message_id, reply_markup=None)

def handle_cancel_broadcast(call):
    bot.answer_callback_query(call.id, "𝐂ᴀɴᴄᴇʟʟᴇᴅ.")
    bot.delete_message(call.message.chat.id, call.message.message_id)
    if call.message.reply_to_message:
        try: bot.delete_message(call.message.chat.id, call.message.reply_to_message.message_id)
        except: pass

def execute_broadcast(broadcast_text, photo_id, video_id, caption, admin_chat_id):
    sent_count = 0; failed_count = 0; blocked_count = 0
    start_exec_time = time.time()
    users_to_broadcast = list(active_users); total_users = len(users_to_broadcast)
    batch_size = 25; delay_batches = 1.5

    for i, user_id_bc in enumerate(users_to_broadcast):
        try:
            if broadcast_text:
                bot.send_message(user_id_bc, broadcast_text, parse_mode='Markdown')
            elif photo_id:
                bot.send_photo(user_id_bc, photo_id, caption=caption, parse_mode='Markdown' if caption else None)
            elif video_id:
                bot.send_video(user_id_bc, video_id, caption=caption, parse_mode='Markdown' if caption else None)
            sent_count += 1
        except telebot.apihelper.ApiTelegramException as e:
            err_desc = str(e).lower()
            if any(s in err_desc for s in ["bot was blocked", "user is deactivated", "chat not found", "kicked from", "restricted"]):
                blocked_count += 1
            elif "flood control" in err_desc or "too many requests" in err_desc:
                retry_after = 5; match = re.search(r"retry after (\d+)", err_desc)
                if match: retry_after = int(match.group(1)) + 1
                time.sleep(retry_after)
                try:
                    if broadcast_text: bot.send_message(user_id_bc, broadcast_text, parse_mode='Markdown')
                    elif photo_id: bot.send_photo(user_id_bc, photo_id, caption=caption, parse_mode='Markdown' if caption else None)
                    elif video_id: bot.send_video(user_id_bc, video_id, caption=caption, parse_mode='Markdown' if caption else None)
                    sent_count += 1
                except Exception as e_retry: failed_count +=1
            else: failed_count += 1
        except Exception as e: failed_count += 1

        if (i + 1) % batch_size == 0 and i < total_users - 1:
            time.sleep(delay_batches)
        elif i % 5 == 0: time.sleep(0.2)

    duration = round(time.time() - start_exec_time, 2)
    result_msg = (f"📢 𝐁ʀᴏᴀᴅᴄᴀꜱᴛ 𝐂ᴏᴍᴩʟᴇᴛᴇ!\n\n✅ 𝐒ᴇɴᴛ: {sent_count}\n❌ 𝐅ᴀɪʟᴇᴅ: {failed_count}\n"
                  f"🚫 𝐁ʟᴏᴄᴋᴇᴅ: {blocked_count}\n👥 𝐓ᴀʀɢᴇᴛꜱ: {total_users}\n⏱️ 𝐃ᴜʀᴀᴛɪᴏɴ: {duration}s")
    logger.info(result_msg)
    try: bot.send_message(admin_chat_id, result_msg)
    except Exception as e: logger.error(f"Error: {e}")
