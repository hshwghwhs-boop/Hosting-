# -*- coding: utf-8 -*-
"""Runs hosted .py/.js scripts and reports startup errors / crashes."""
from config import *
from database import remove_user_file_db
from helpers import clean_env, kill_process_tree, report_error, watch_script_exit
from installer import attempt_install_npm, attempt_install_pip

def run_script(script_path, script_owner_id, user_folder, file_name, message_obj_for_reply, attempt=1):
    _err = lambda text, **kw: report_error(message_obj_for_reply, script_owner_id, text, file_name=file_name, **kw)
    max_attempts = 2
    if attempt > max_attempts:
        _err(f"❌ 𝐅ᴀɪʟᴇᴅ ᴀꜰᴛᴇʀ {max_attempts} ᴀᴛᴛᴇᴍᴩᴛꜱ.")
        return

    script_key = f"{script_owner_id}_{file_name}"
    logger.info(f"Attempt {attempt} Python: {script_path}")

    try:
        if not os.path.exists(script_path):
             _err(f"❌ 𝐒ᴄʀɪᴩᴛ ɴᴏᴛ ꜰᴏᴜɴᴅ!")
             if script_owner_id in user_files:
                 user_files[script_owner_id] = [f for f in user_files.get(script_owner_id, []) if f[0] != file_name]
             remove_user_file_db(script_owner_id, file_name)
             return

        if attempt == 1:
            check_command = [sys.executable, script_path]
            check_proc = None
            try:
                check_proc = subprocess.Popen(check_command, cwd=user_folder, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='ignore', env=clean_env())
                stdout, stderr = check_proc.communicate(timeout=5)
                return_code = check_proc.returncode
                if return_code != 0 and stderr:
                    match_py = re.search(r"ModuleNotFoundError: No module named '(.+?)'", stderr)
                    if match_py:
                        module_name = match_py.group(1).strip().strip("'\"")
                        if attempt_install_pip(module_name, message_obj_for_reply, script_owner_id):
                            time.sleep(2)
                            threading.Thread(target=run_script, args=(script_path, script_owner_id, user_folder, file_name, message_obj_for_reply, attempt + 1)).start()
                            return
                        else:
                            _err(f"❌ 𝐈ɴꜱᴛᴀʟʟ ꜰᴀɪʟᴇᴅ.")
                            return
                    else:
                         error_summary = stderr[-1500:]
                         _err(f"❌ 𝐄ʀʀᴏʀ:\n```\n{error_summary}\n```", parse_mode='Markdown')
                         return
            except subprocess.TimeoutExpired:
                if check_proc and check_proc.poll() is None: check_proc.kill(); check_proc.communicate()
            except FileNotFoundError:
                 _err(f"❌ 𝐏ʏᴛʜᴏɴ ɪɴᴛᴇʀᴩʀᴇᴛᴇʀ ɴᴏᴛ ꜰᴏᴜɴᴅ.")
                 return
            except Exception as e:
                 _err(f"❌ 𝐄ʀʀᴏʀ: {e}")
                 return
            finally:
                 if check_proc and check_proc.poll() is None:
                     check_proc.kill(); check_proc.communicate()

        log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        log_file = None; process = None
        try: log_file = open(log_file_path, 'w', encoding='utf-8', errors='ignore')
        except Exception as e:
             _err(f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ ᴏᴩᴇɴ ʟᴏɢ ꜰɪʟᴇ: {e}")
             return
        try:
            startupinfo = None; creationflags = 0
            if os.name == 'nt':
                 startupinfo = subprocess.STARTUPINFO(); startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                 startupinfo.wShowWindow = subprocess.SW_HIDE
            process = subprocess.Popen(
                [sys.executable, script_path], cwd=user_folder, stdout=log_file, stderr=log_file,
                stdin=subprocess.PIPE, startupinfo=startupinfo, creationflags=creationflags,
                encoding='utf-8', errors='ignore', env=clean_env()
            )
            bot_scripts[script_key] = {
                'process': process, 'log_file': log_file, 'file_name': file_name,
                'chat_id': message_obj_for_reply.chat.id,
                'script_owner_id': script_owner_id,
                'start_time': datetime.now(), 'user_folder': user_folder, 'type': 'py', 'script_key': script_key
            }
            bot.reply_to(message_obj_for_reply, f"✅ 𝐏ʏᴛʜᴏɴ '{file_name}' 𝐒ᴛᴀʀᴛᴇᴅ! (PID: {process.pid})")
            threading.Thread(target=watch_script_exit, args=(process, script_key, script_owner_id, file_name, user_folder, message_obj_for_reply), daemon=True).start()
        except FileNotFoundError:
             _err(f"❌ 𝐏ʏᴛʜᴏɴ ɴᴏᴛ ꜰᴏᴜɴᴅ.")
             if log_file and not log_file.closed: log_file.close()
             if script_key in bot_scripts: del bot_scripts[script_key]
        except Exception as e:
            if log_file and not log_file.closed: log_file.close()
            _err(f"❌ 𝐄ʀʀᴏʀ: {str(e)}")
            if process and process.poll() is None:
                 kill_process_tree({'process': process, 'log_file': log_file, 'script_key': script_key})
            if script_key in bot_scripts: del bot_scripts[script_key]
    except Exception as e:
        _err(f"❌ 𝐔ɴᴇxᴩᴇᴄᴛᴇᴅ 𝐄ʀʀᴏʀ: {str(e)}")
        if script_key in bot_scripts:
             kill_process_tree(bot_scripts[script_key])
             del bot_scripts[script_key]

def run_js_script(script_path, script_owner_id, user_folder, file_name, message_obj_for_reply, attempt=1):
    _err = lambda text, **kw: report_error(message_obj_for_reply, script_owner_id, text, file_name=file_name, **kw)
    max_attempts = 2
    if attempt > max_attempts:
        _err(f"❌ 𝐅ᴀɪʟᴇᴅ ᴀꜰᴛᴇʀ {max_attempts} ᴀᴛᴛᴇᴍᴩᴛꜱ.")
        return

    script_key = f"{script_owner_id}_{file_name}"
    logger.info(f"Attempt {attempt} JS: {script_path}")

    try:
        if not os.path.exists(script_path):
             _err(f"❌ 𝐒ᴄʀɪᴩᴛ ɴᴏᴛ ꜰᴏᴜɴᴅ!")
             if script_owner_id in user_files:
                 user_files[script_owner_id] = [f for f in user_files.get(script_owner_id, []) if f[0] != file_name]
             remove_user_file_db(script_owner_id, file_name)
             return

        if attempt == 1:
            check_command = ['node', script_path]
            check_proc = None
            try:
                check_proc = subprocess.Popen(check_command, cwd=user_folder, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='ignore', env=clean_env())
                stdout, stderr = check_proc.communicate(timeout=5)
                return_code = check_proc.returncode
                if return_code != 0 and stderr:
                    match_js = re.search(r"Cannot find module '(.+?)'", stderr)
                    if match_js:
                        module_name = match_js.group(1).strip().strip("'\"")
                        if not module_name.startswith('.') and not module_name.startswith('/'):
                             if attempt_install_npm(module_name, user_folder, message_obj_for_reply, script_owner_id):
                                 time.sleep(2)
                                 threading.Thread(target=run_js_script, args=(script_path, script_owner_id, user_folder, file_name, message_obj_for_reply, attempt + 1)).start()
                                 return
                             else:
                                 _err(f"❌ 𝐍𝐏𝐌 𝐈ɴꜱᴛᴀʟʟ ꜰᴀɪʟᴇᴅ.")
                                 return
                    error_summary = stderr[-1500:]
                    _err(f"❌ 𝐄ʀʀᴏʀ:\n```\n{error_summary}\n```", parse_mode='Markdown')
                    return
            except subprocess.TimeoutExpired:
                if check_proc and check_proc.poll() is None: check_proc.kill(); check_proc.communicate()
            except FileNotFoundError:
                 _err("❌ 'node' ɴᴏᴛ ꜰᴏᴜɴᴅ.")
                 return
            except Exception as e:
                 _err(f"❌ 𝐄ʀʀᴏʀ: {e}")
                 return
            finally:
                 if check_proc and check_proc.poll() is None:
                     check_proc.kill(); check_proc.communicate()

        log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        log_file = None; process = None
        try: log_file = open(log_file_path, 'w', encoding='utf-8', errors='ignore')
        except Exception as e:
            _err(f"❌ 𝐅ᴀɪʟᴇᴅ ᴛᴏ ᴏᴩᴇɴ ʟᴏɢ: {e}")
            return
        try:
            startupinfo = None; creationflags = 0
            if os.name == 'nt':
                 startupinfo = subprocess.STARTUPINFO(); startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                 startupinfo.wShowWindow = subprocess.SW_HIDE
            process = subprocess.Popen(
                ['node', script_path], cwd=user_folder, stdout=log_file, stderr=log_file,
                stdin=subprocess.PIPE, startupinfo=startupinfo, creationflags=creationflags,
                encoding='utf-8', errors='ignore', env=clean_env()
            )
            bot_scripts[script_key] = {
                'process': process, 'log_file': log_file, 'file_name': file_name,
                'chat_id': message_obj_for_reply.chat.id,
                'script_owner_id': script_owner_id,
                'start_time': datetime.now(), 'user_folder': user_folder, 'type': 'js', 'script_key': script_key
            }
            bot.reply_to(message_obj_for_reply, f"✅ 𝐉𝐒 '{file_name}' 𝐒ᴛᴀʀᴛᴇᴅ! (PID: {process.pid})")
            threading.Thread(target=watch_script_exit, args=(process, script_key, script_owner_id, file_name, user_folder, message_obj_for_reply), daemon=True).start()
        except FileNotFoundError:
             _err("❌ 'node' ɴᴏᴛ ꜰᴏᴜɴᴅ.")
             if log_file and not log_file.closed: log_file.close()
             if script_key in bot_scripts: del bot_scripts[script_key]
        except Exception as e:
            if log_file and not log_file.closed: log_file.close()
            _err(f"❌ 𝐄ʀʀᴏʀ: {str(e)}")
            if process and process.poll() is None:
                 kill_process_tree({'process': process, 'log_file': log_file, 'script_key': script_key})
            if script_key in bot_scripts: del bot_scripts[script_key]
    except Exception as e:
        _err(f"❌ 𝐔ɴᴇxᴩᴇᴄᴛᴇᴅ 𝐄ʀʀᴏʀ: {str(e)}")
        if script_key in bot_scripts:
             kill_process_tree(bot_scripts[script_key])
             del bot_scripts[script_key]
