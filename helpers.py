# -*- coding: utf-8 -*-
"""Helper functions: folders, limits, safe send/edit, error reporting, process control."""
from config import *

def clean_env():
    """Environment for hosted scripts: hide the host bot's own secrets so
    uploaded scripts can't pick up the hosting bot's token."""
    env = os.environ.copy()
    for k in ("BOT_TOKEN", "TOKEN", "OWNER_ID", "ADMIN_ID"):
        env.pop(k, None)
    return env

def get_user_folder(user_id):
    user_folder = os.path.join(UPLOAD_BOTS_DIR, str(user_id))
    os.makedirs(user_folder, exist_ok=True)
    return user_folder

def get_user_file_limit(user_id):
    if user_id == OWNER_ID: return OWNER_LIMIT
    if user_id in admin_ids: return ADMIN_LIMIT
    if user_id in user_subscriptions and user_subscriptions[user_id]['expiry'] > datetime.now():
        return SUBSCRIBED_USER_LIMIT
    return FREE_USER_LIMIT

def get_user_file_count(user_id):
    return len(user_files.get(user_id, []))

def _short_hash(s):
    return hashlib.md5(str(s).encode('utf-8', errors='ignore')).hexdigest()[:8]

def _safe_send(chat_id, text, parse_mode=None, reply_to_msg=None):
    for pm in ([parse_mode, None] if parse_mode else [None]):
        try:
            if reply_to_msg is not None:
                bot.reply_to(reply_to_msg, text, parse_mode=pm)
            else:
                bot.send_message(chat_id, text, parse_mode=pm)
            return True
        except Exception as e:
            logger.warning(f"send failed (parse_mode={pm}) to {chat_id}: {e}")
    if reply_to_msg is not None:
        try:
            bot.send_message(reply_to_msg.chat.id, text)
            return True
        except Exception as e:
            logger.error(f"final send fallback failed: {e}")
    return False

def _edit_safe(text, chat_id, message_id, reply_markup=None):
    for pm in ('Markdown', None):
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=reply_markup, parse_mode=pm)
            return True
        except telebot.apihelper.ApiTelegramException as e:
            if "message is not modified" in str(e):
                return True
            logger.warning(f"edit failed (parse_mode={pm}): {e}")
        except Exception as e:
            logger.warning(f"edit failed (parse_mode={pm}): {e}")
    return False

def report_error(message_obj, script_owner_id, text, file_name=None, parse_mode=None):
    """Send an error to whoever triggered the run (admin/owner) AND to the file's owner."""
    if file_name:
        text = f"📁 𝐅ɪʟᴇ: `{file_name}`\n" + text
    if len(text) > 4000:
        text = text[:4000] + "\n... (truncated)"
    first_chat = None
    try:
        first_chat = message_obj.chat.id
    except Exception:
        pass
    if message_obj is not None and first_chat is not None:
        _safe_send(first_chat, text, parse_mode, reply_to_msg=message_obj)
    if script_owner_id and script_owner_id != first_chat:
        _safe_send(script_owner_id, text, parse_mode)

def watch_script_exit(process, script_key, script_owner_id, file_name, user_folder, message_obj):
    """If a running script crashes later (exit code > 0), send its log tail to admin + owner."""
    try:
        rc = process.wait()
        if rc is None or rc <= 0:
            return  # 0 = normal exit, negative = stopped/cancelled by us
        info = bot_scripts.get(script_key)
        if info and info.get('process') is not process:
            return  # script was restarted meanwhile
        time.sleep(1)
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        tail = ""
        try:
            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                tail = f.read()[-1500:]
        except Exception:
            pass
        report_error(message_obj, script_owner_id,
                     f"❌ 𝐒ᴄʀɪᴩᴛ ᴄʀᴀꜱʜᴇᴅ (ᴇxɪᴛ ᴄᴏᴅᴇ {rc}):\n```\n{tail or '(no log output)'}\n```",
                     file_name=file_name, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"watch_script_exit error: {e}", exc_info=True)

def is_bot_running(script_owner_id, file_name):
    script_key = f"{script_owner_id}_{file_name}"
    script_info = bot_scripts.get(script_key)
    if script_info and script_info.get('process'):
        try:
            proc = psutil.Process(script_info['process'].pid)
            is_running = proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
            if not is_running:
                if 'log_file' in script_info and hasattr(script_info['log_file'], 'close') and not script_info['log_file'].closed:
                    try: script_info['log_file'].close()
                    except Exception as log_e: logger.error(f"Error closing log file: {log_e}")
                if script_key in bot_scripts:
                    del bot_scripts[script_key]
            return is_running
        except psutil.NoSuchProcess:
            if 'log_file' in script_info and hasattr(script_info['log_file'], 'close') and not script_info['log_file'].closed:
                try: script_info['log_file'].close()
                except Exception as log_e: logger.error(f"Error closing log file: {log_e}")
            if script_key in bot_scripts:
                 del bot_scripts[script_key]
            return False
        except Exception as e:
            logger.error(f"Error checking process status for {script_key}: {e}", exc_info=True)
            return False
    return False

def kill_process_tree(process_info):
    pid = None
    log_file_closed = False
    script_key = process_info.get('script_key', 'N/A')

    try:
        if 'log_file' in process_info and hasattr(process_info['log_file'], 'close') and not process_info['log_file'].closed:
            try:
                process_info['log_file'].close()
                log_file_closed = True
                logger.info(f"Closed log file for {script_key}")
            except Exception as log_e:
                logger.error(f"Error closing log file for {script_key}: {log_e}")

        process = process_info.get('process')
        if process and hasattr(process, 'pid'):
           pid = process.pid
           if pid:
                try:
                    parent = psutil.Process(pid)
                    children = parent.children(recursive=True)
                    logger.info(f"Killing process tree for {script_key} (PID: {pid})")

                    for child in children:
                        try: child.terminate()
                        except psutil.NoSuchProcess: pass
                        except Exception as e:
                            try: child.kill()
                            except Exception as e2: logger.error(f"Failed to kill child {child.pid}: {e2}")

                    gone, alive = psutil.wait_procs(children, timeout=1)
                    for p in alive:
                        try: p.kill()
                        except Exception as e: logger.error(f"Failed to kill child {p.pid}: {e}")

                    try:
                        parent.terminate()
                        try: parent.wait(timeout=1)
                        except psutil.TimeoutExpired:
                            parent.kill()
                    except psutil.NoSuchProcess:
                        pass
                    except Exception as e:
                        try: parent.kill()
                        except Exception as e2: logger.error(f"Failed to kill parent {pid}: {e2}")

                except psutil.NoSuchProcess:
                    logger.warning(f"Process {pid} not found.")
           else: logger.error(f"Process PID is None for {script_key}.")
    except Exception as e:
        logger.error(f"❌ Unexpected error killing process tree: {e}", exc_info=True)
