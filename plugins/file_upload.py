# -*- coding: utf-8 -*-
"""Plugin: file uploads (.py/.js/.zip) and sending files for admin approval."""
from config import *
from database import save_pending_file, save_user_file
from helpers import get_user_file_count, get_user_file_limit, get_user_folder
from runner import run_js_script, run_script

def handle_zip_file(downloaded_file_content, file_name_zip, message):
    user_id = message.from_user.id
    user_folder = get_user_folder(user_id)
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp(prefix=f"user_{user_id}_zip_")
        zip_path = os.path.join(temp_dir, file_name_zip)
        with open(zip_path, 'wb') as new_file: new_file.write(downloaded_file_content)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for member in zip_ref.infolist():
                member_path = os.path.abspath(os.path.join(temp_dir, member.filename))
                if not member_path.startswith(os.path.abspath(temp_dir)):
                    raise zipfile.BadZipFile(f"Zip has unsafe path: {member.filename}")
            zip_ref.extractall(temp_dir)

        extracted_items = os.listdir(temp_dir)
        py_files = [f for f in extracted_items if f.endswith('.py')]
        js_files = [f for f in extracted_items if f.endswith('.js')]
        req_file = 'requirements.txt' if 'requirements.txt' in extracted_items else None
        pkg_json = 'package.json' if 'package.json' in extracted_items else None

        if req_file:
            req_path = os.path.join(temp_dir, req_file)
            bot.reply_to(message, f"🔄 𝐈ɴꜱᴛᴀʟʟɪɴɢ 𝐏ʏᴛʜᴏɴ ᴅᴇᴩꜱ...")
            try:
                command = [sys.executable, '-m', 'pip', 'install', '-r', req_path]
                result = subprocess.run(command, capture_output=True, text=True, check=True, encoding='utf-8', errors='ignore')
                bot.reply_to(message, f"✅ 𝐏ʏᴛʜᴏɴ ᴅᴇᴩꜱ 𝐈ɴꜱᴛᴀʟʟᴇᴅ.")
            except subprocess.CalledProcessError as e:
                error_msg = f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ 𝐈ɴꜱᴛᴀʟʟ 𝐏ʏᴛʜᴏɴ ᴅᴇᴩꜱ.\n```\n{e.stderr or e.stdout}\n```"
                if len(error_msg) > 4000: error_msg = error_msg[:4000]
                bot.reply_to(message, error_msg, parse_mode='Markdown'); return
            except Exception as e:
                 bot.reply_to(message, f"❌ 𝐄ʀʀᴏʀ: {e}"); return

        if pkg_json:
            bot.reply_to(message, f"🔄 𝐈ɴꜱᴛᴀʟʟɪɴɢ 𝐍ᴏᴅᴇ ᴅᴇᴩꜱ...")
            try:
                command = ['npm', 'install']
                result = subprocess.run(command, capture_output=True, text=True, check=True, cwd=temp_dir, encoding='utf-8', errors='ignore')
                bot.reply_to(message, f"✅ 𝐍ᴏᴅᴇ ᴅᴇᴩꜱ 𝐈ɴꜱᴛᴀʟʟᴇᴅ.")
            except FileNotFoundError:
                bot.reply_to(message, "❌ 'npm' ɴᴏᴛ ꜰᴏᴜɴᴅ."); return
            except subprocess.CalledProcessError as e:
                error_msg = f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ 𝐈ɴꜱᴛᴀʟʟ 𝐍ᴏᴅᴇ ᴅᴇᴩꜱ.\n```\n{e.stderr or e.stdout}\n```"
                if len(error_msg) > 4000: error_msg = error_msg[:4000]
                bot.reply_to(message, error_msg, parse_mode='Markdown'); return
            except Exception as e:
                 bot.reply_to(message, f"❌ 𝐄ʀʀᴏʀ: {e}"); return

        main_script_name = None; file_type = None
        preferred_py = ['main.py', 'bot.py', 'app.py']; preferred_js = ['index.js', 'main.js', 'bot.js', 'app.js']
        for p in preferred_py:
            if p in py_files: main_script_name = p; file_type = 'py'; break
        if not main_script_name:
             for p in preferred_js:
                 if p in js_files: main_script_name = p; file_type = 'js'; break
        if not main_script_name:
            if py_files: main_script_name = py_files[0]; file_type = 'py'
            elif js_files: main_script_name = js_files[0]; file_type = 'js'
        if not main_script_name:
            bot.reply_to(message, "❌ 𝐍ᴏ `.py` ᴏʀ `.js` ꜱᴄʀɪᴩᴛ ꜰᴏᴜɴᴅ!"); return

        for item_name in os.listdir(temp_dir):
            src_path = os.path.join(temp_dir, item_name)
            dest_path = os.path.join(user_folder, item_name)
            if os.path.isdir(dest_path): shutil.rmtree(dest_path)
            elif os.path.exists(dest_path): os.remove(dest_path)
            shutil.move(src_path, dest_path)

        if ADMIN_APPROVAL_REQUIRED and user_id not in admin_ids:
            save_pending_file(user_id, main_script_name, file_type, message.message_id)
            bot.reply_to(
                message,
                f"✅ 𝐙𝐈𝐏 𝐄xᴛʀᴀᴄᴛᴇᴅ!\n📁 𝐌ᴀɪɴ: `{main_script_name}` ({file_type})\n\n"
                f"⚠️ **𝐀ᴅᴍɪɴ 𝐀ᴩᴩʀᴏᴠᴀʟ 𝐑ᴇQᴜɪʀᴇᴅ** ʙᴇꜰᴏʀᴇ ʜᴏꜱᴛɪɴɢ.",
                parse_mode='Markdown'
            )
            notify_admins_for_approval(user_id, main_script_name, file_type, message)
            return

        save_user_file(user_id, main_script_name, file_type)
        main_script_path = os.path.join(user_folder, main_script_name)
        bot.reply_to(message, f"✅ 𝐒ᴛᴀʀᴛɪɴɢ `{main_script_name}`...", parse_mode='Markdown')

        if file_type == 'py':
             threading.Thread(target=run_script, args=(main_script_path, user_id, user_folder, main_script_name, message)).start()
        elif file_type == 'js':
             threading.Thread(target=run_js_script, args=(main_script_path, user_id, user_folder, main_script_name, message)).start()

    except zipfile.BadZipFile as e:
        bot.reply_to(message, f"❌ 𝐈ɴᴠᴀʟɪᴅ 𝐙𝐈𝐏: {e}")
    except Exception as e:
        bot.reply_to(message, f"❌ 𝐄ʀʀᴏʀ: {str(e)}")
    finally:
        if temp_dir and os.path.exists(temp_dir):
            try: shutil.rmtree(temp_dir)
            except Exception as e: logger.error(f"Failed to clean temp: {e}")

def handle_js_file(file_path, script_owner_id, user_folder, file_name, message):
    try:
        save_user_file(script_owner_id, file_name, 'js')
        threading.Thread(target=run_js_script, args=(file_path, script_owner_id, user_folder, file_name, message)).start()
    except Exception as e:
        bot.reply_to(message, f"❌ 𝐄ʀʀᴏʀ: {str(e)}")

def handle_py_file(file_path, script_owner_id, user_folder, file_name, message):
    try:
        save_user_file(script_owner_id, file_name, 'py')
        threading.Thread(target=run_script, args=(file_path, script_owner_id, user_folder, file_name, message)).start()
    except Exception as e:
        bot.reply_to(message, f"❌ 𝐄ʀʀᴏʀ: {str(e)}")

def notify_admins_for_approval(user_id, file_name, file_type, original_message):
    try:
        user_info = bot.get_chat(user_id)
        user_name = user_info.first_name or "Unknown"
        user_username = user_info.username or "NoUsername"

        approval_text = (
            f"🔔 **𝐍𝐄𝐖 𝐅𝐈𝐋𝐄 𝐀𝐏𝐏𝐑𝐎𝐕𝐀𝐋 𝐑𝐄𝐐𝐔𝐄𝐒𝐓**\n\n"
            f"👤 𝐔ꜱᴇʀ: {user_name} (@{user_username})\n"
            f"🆔 𝐔ꜱᴇʀ 𝐈𝐃: `{user_id}`\n"
            f"📁 𝐅ɪʟᴇ: `{file_name}`\n"
            f"📝 𝐓ʏᴩᴇ: `{file_type}`\n"
            f"⏰ 𝐓ɪᴍᴇ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"⏳ 𝐖ᴀɪᴛɪɴɢ ꜰᴏʀ ᴀᴩᴩʀᴏᴠᴀʟ..."
        )

        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.row(
            types.InlineKeyboardButton("✅ 𝐀ᴩᴩʀᴏᴠᴇ & 𝐑ᴜɴ", callback_data=f'approve_{user_id}_{file_name}'),
            types.InlineKeyboardButton("❌ 𝐑ᴇᴊᴇᴄᴛ", callback_data=f'reject_{user_id}_{file_name}')
        )

        for admin_id in admin_ids:
            try:
                bot.send_message(admin_id, approval_text, reply_markup=markup, parse_mode='Markdown')
            except Exception as e:
                logger.error(f"Failed to notify admin {admin_id}: {e}")
    except Exception as e:
        logger.error(f"Error notifying admins: {e}", exc_info=True)

@bot.message_handler(content_types=['document'])
def handle_file_upload_doc(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    doc = message.document
    logger.info(f"Doc from {user_id}: {doc.file_name} ({doc.mime_type}), Size: {doc.file_size}")

    if lock_state['on'] and user_id not in admin_ids:
        bot.reply_to(message, "⚠️ 𝐁ᴏᴛ ʟᴏᴄᴋᴇᴅ, ᴄᴀɴɴᴏᴛ ᴀᴄᴄᴇᴩᴛ ꜰɪʟᴇꜱ.")
        return

    file_limit = get_user_file_limit(user_id)
    current_files = get_user_file_count(user_id)
    if current_files >= file_limit:
        limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
        bot.reply_to(message, f"⚠️ 𝐅ɪʟᴇ ʟɪᴍɪᴛ ({current_files}/{limit_str}) ʀᴇᴀᴄʜᴇᴅ.")
        return

    file_name = doc.file_name
    if not file_name: bot.reply_to(message, "⚠️ 𝐍ᴏ ꜰɪʟᴇ ɴᴀᴍᴇ."); return
    file_ext = os.path.splitext(file_name)[1].lower()
    if file_ext not in ['.py', '.js', '.zip']:
        bot.reply_to(message, "⚠️ 𝐎ɴʟʏ `.py`, `.js`, `.zip` ᴀʟʟᴏᴡᴇᴅ.")
        return
    max_file_size = 20 * 1024 * 1024
    if doc.file_size > max_file_size:
        bot.reply_to(message, f"⚠️ 𝐅ɪʟᴇ ᴛᴏᴏ ʟᴀʀɢᴇ (𝐌ᴀx: 20 𝐌𝐁)."); return

    try:
        try:
            bot.forward_message(OWNER_ID, chat_id, message.message_id)
            bot.send_message(OWNER_ID, f"⬆️ 𝐅ɪʟᴇ '{file_name}' ꜰʀᴏᴍ {message.from_user.first_name} (`{user_id}`)", parse_mode='Markdown')
        except Exception as e: logger.error(f"Failed to forward: {e}")

        download_wait_msg = bot.reply_to(message, f"⏳ 𝐃ᴏᴡɴʟᴏᴀᴅɪɴɢ `{file_name}`...")
        file_info_tg_doc = bot.get_file(doc.file_id)
        downloaded_file_content = bot.download_file(file_info_tg_doc.file_path)
        bot.edit_message_text(f"✅ 𝐃ᴏᴡɴʟᴏᴀᴅᴇᴅ `{file_name}`. 𝐏ʀᴏᴄᴇꜱꜱɪɴɢ...", chat_id, download_wait_msg.message_id)
        user_folder = get_user_folder(user_id)

        if file_ext == '.zip':
            handle_zip_file(downloaded_file_content, file_name, message)
        else:
            file_path = os.path.join(user_folder, file_name)
            with open(file_path, 'wb') as f: f.write(downloaded_file_content)

            if ADMIN_APPROVAL_REQUIRED and user_id not in admin_ids:
                save_pending_file(user_id, file_name, file_ext.replace('.', ''), message.message_id)
                bot.reply_to(
                    message,
                    f"⏳ 𝐅ɪʟᴇ `{file_name}` ᴜᴩʟᴏᴀᴅᴇᴅ!\n\n"
                    f"⚠️ **𝐀ᴅᴍɪɴ 𝐀ᴩᴩʀᴏᴠᴀʟ 𝐑ᴇQᴜɪʀᴇᴅ** ʙᴇꜰᴏʀᴇ ʜᴏꜱᴛɪɴɢ.\n"
                    f"𝐘ᴏᴜ'ʟʟ ʙᴇ ɴᴏᴛɪꜰɪᴇᴅ ᴏɴᴄᴇ ᴀᴅᴍɪɴ ᴀᴩᴩʀᴏᴠᴇꜱ/ʀᴇᴊᴇᴄᴛꜱ.",
                    parse_mode='Markdown'
                )
                notify_admins_for_approval(user_id, file_name, file_ext.replace('.', ''), message)
            else:
                if file_ext == '.js': handle_js_file(file_path, user_id, user_folder, file_name, message)
                elif file_ext == '.py': handle_py_file(file_path, user_id, user_folder, file_name, message)
    except telebot.apihelper.ApiTelegramException as e:
         logger.error(f"Telegram API Error: {e}", exc_info=True)
         if "file is too big" in str(e).lower():
              bot.reply_to(message, f"❌ 𝐅ɪʟᴇ ᴛᴏᴏ ʟᴀʀɢᴇ.")
         else: bot.reply_to(message, f"❌ 𝐀𝐏𝐈 𝐄ʀʀᴏʀ: {str(e)}")
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        bot.reply_to(message, f"❌ 𝐔ɴᴇxᴩᴇᴄᴛᴇᴅ 𝐄ʀʀᴏʀ: {str(e)}")
