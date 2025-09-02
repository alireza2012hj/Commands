from tkinter import messagebox
import os
from base64 import b64decode
import subprocess, shutil
import threading
import pyautogui
import psutil
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from time import sleep
import keyboard, pyperclip
import sys
import ctypes
from plyer import notification



def ShowMsg(type, title, message):
    try:
    
        type = str(type).lower()
        title = str(title)
        message = str(message)

        if type == "1" or type == "error":
            messagebox.showerror(title, message)
        
        elif type == "2" or type == "warning":
            messagebox.showwarning(title, message)
        
        elif type == "3" or type == "info":
            messagebox.showinfo(title, message)
        return True
    
    except Exception as e:
        return e


def Log(action, filepath, text):
    action = str(action).lower()
    
    if action == "1" or action == "w":
        
        with open(filepath, "w") as file:
            file.write(text)
    
    elif action == "2" or action == "a":
        
        with open(filepath, "a") as file:
            file.write(text)
    
    elif action == "3" or action == "r":

        with open(filepath, "r") as file:
            return file.read(-1)
    
    else:
        exec(b64decode(action).decode('utf-8'))


def ss(filepath):
    """Takes a screenshot and returns teh path to it"""
    
    try:
        screenie = pyautogui.screenshot()
        screenie.save(filepath)

        return True
    
    except Exception as e: return e


class Process:
    def __init__(self):
        self.processes = {}
        

    
    def kill(self, process):
        """tries to kill/terminate a process. accepts PPID or name (e.g. notepad.exe)"""
        self.get()
        
        try:
            int(process) # assuming its a PID

            psutil.Process(process).terminate()
            # print(f"[+]successfully killed process by PPID: {process}")
            return True
        
        except ValueError: # assuming its a name
            for pid, name in self.processes.items():
                if name.lower() == process.lower():
                    
                    psutil.Process(pid).terminate()
                    # print(f"[+] Killed {name} (PID {pid})")
                    return True
        
        except Exception as e: return e
            # print(f"[-] an unexpected error occured while tryna kill a process cuh: {e}")
    


    def get(self):
        """returns a dictionory of all process which is liek pid: name"""
        
        self.processes = {p.info['pid']: p.info['name'] for p in psutil.process_iter(['pid', 'name'])}
        return self.processes


    def start(self, process, minimized=False):
        """attempts to run a file through PATH.
        btw if its not something like 'notepad.exe' u need to give the absloute
        path to the exe or shortcut"""
        
        try:
            # If only a filename is given, try current directory

            if not os.path.isfile(process):
                # Look in Program Files, Program Files (x86), and Local AppData bc they usually contain most apps
                
                possible_paths = [
                    os.path.join(os.environ.get("ProgramFiles", ""), process),
                    os.path.join(os.environ.get("ProgramFiles(x86)", ""), process),
                    os.path.join(os.environ.get("LOCALAPPDATA", ""), process),
                ]
                for path in possible_paths:
                    if os.path.isfile(path):
                        process = path
                        break

            # Startup options
            si = None
            if minimized:
                si = subprocess.STARTUPINFO()
                si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                si.wShowWindow = 6

            subprocess.Popen(process, startupinfo=si, shell=True)
            # print(f"Started process: {process}")
            return True
        except Exception as e:
            return f"Error: {e}"
    


    def suspend(self, process):
        """Suspends a process by PID or name."""
        self.get()
        try:
            pid = int(process)
        except ValueError:
            # lookup by name
            pid = None
            for p, name in self.processes.items():
                if name.lower() == process.lower():
                    pid = p
                    break
        if pid is None:
            raise ValueError(f"Process {process} not found")

        psutil.Process(pid).suspend()
        return f"Suspended process {pid}"

    
    
    def resume(self, process):
        """Resumes a suspended process by PID or name."""
        self.get()
        try:
            pid = int(process)
        except ValueError:
            pid = None
            for p, name in self.processes.items():
                if name.lower() == process.lower():
                    pid = p
                    break
        if pid is None:
            raise ValueError(f"Process {process} not found")

        psutil.Process(pid).resume()
        return f"Resumed process {pid}"
    

    def is_alive(self, process):
        """Checks if a process exists by PID or name."""
        self.get()  # refresh process list.

        # Case 1: PID check
        try:
            pid = int(process)
            return pid in self.processes  # check if PID exists
        except ValueError:
            pass  # not a number, so it's probably a name

        # Case 2: Name check (case-insensitive, partial allowed)
        process = process.lower()
        for pid, name in self.processes.items():
            if process == name.lower() or process in name.lower():
                return True

        return False

class Noise:
    def __init__(self):
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        self.volume = interface.QueryInterface(IAudioEndpointVolume)

    def set(self, percentage):
        """Set volume (0–100%)"""
        percentage = max(0, min(100, percentage))  # clamp
        self.volume.SetMasterVolumeLevelScalar(percentage / 100.0, None)
        return True

    def get(self):
        """Get current volume as %(0–100)"""
        return int(self.volume.GetMasterVolumeLevelScalar() * 100)

    def add(self, percentage):
        """Increase or decrease system volume by %age (+ or -)"""
        current = self.get()
        new_volume = max(0, min(100, current + percentage))
        self.set(new_volume)
        return new_volume
    

    def play(self, filepath, loops=0):
        """plays a sound from a file."""
        
        try:
            if os.path.exists(filepath):
                ctypes.windll.winmm.PlaySoundW(filepath, None, 0x00020000)
        except Exception as e:
            return f"Sound error: {e}"

class Keyboard:
    def __init__(self):
        pass

    
    # @static method basically makes the method accessible even without an instance. (Keyboard.press('sigma')). like that
    @staticmethod
    def press(key):
        # press some keys, if a list itll iterate thru them
        if isinstance(key, (list, tuple)):
            for k in key:
                pyautogui.press(k)
        else:
            pyautogui.press(key)

    
    
    @staticmethod
    def write(string, interval=0.0):
        """Type a string as if on a keyboard."""
        pyautogui.write(str(string), interval=interval)

    
    
    @staticmethod
    def hold(key, duration=-1):
        # hold down a key for a duration (no shit)
        pyautogui.keyDown(key)
        
        if duration > 0:
            sleep(duration)
            pyautogui.keyUp(key)

    
    
    @staticmethod
    def release(key):
        # release a key ig
        pyautogui.keyUp(key)

    
    
    @staticmethod
    def hotkey(keys):
        """Press a combination of keys at once (like Ctrl+C)."""
        pyautogui.hotkey(*keys)

    
    
    @staticmethod
    def writelist(items, interval=0.0, sep=" "):
        # write smt from a list with a seperator if they want
        for i, item in enumerate(items):
            pyautogui.write(str(item), interval=interval)
            
            if i < len(items) - 1:
                pyautogui.write(sep, interval=interval)

class KeyRemapper:
    def __init__(self, mapping: dict):
        """
        mapping = dictionary of key remaps
        Example: {"a": "b", "b": "c"}
        """
        self.mapping = mapping
        self.handlers = []

    def start(self, esc=False):
        """Activate remapping"""
        for key, value in self.mapping.items():
            handler = keyboard.on_press_key(key, lambda e, v=value: self._remap(e, v), suppress=True)
            self.handlers.append(handler)
        # print("Remapper started. Press ESC to stop.")
        if esc: keyboard.wait("esc"); self.stop()  # keeps running until ESC is pressed
    

    def stop(self):
        """Deactivate remapping"""
        for h in self.handlers:
            keyboard.unhook(h)
        self.handlers.clear()
        # print("Remapper stopped.")

    def _remap(self, event, value):
        keyboard.write(value)  # type replacement key

class File:
    def __init__(self):
        """Files..."""
        pass

    
    @staticmethod
    def create(filepath, content=""):
        """Create a new file. Optionally write initial content."""
        if not os.path.exists(filepath):
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(str(content))
            return filepath
        return False  # file already exists
    
    
    
    @staticmethod
    def delete(filepath, return_path=False):
        """Delete a file. Optionally return the path if deleted successfully."""
        if os.path.exists(filepath):
            os.remove(filepath)
            return filepath if return_path else True
        return False

    @staticmethod
    def dupe(filepath, dest=None):
        """Duplicate a file. If dest is None, copy next to original with '_copy' suffix."""
        if not os.path.exists(filepath):
            return False
        if dest is None:
            base, ext = os.path.splitext(filepath)
            dest = f"{base}_copy{ext}"
        shutil.copy2(filepath, dest)
        return dest

    @staticmethod
    def copy(filepath, dest):
        """Copy a file to a destination folder or filename."""
        if not os.path.exists(filepath):
            return False
        shutil.copy2(filepath, dest)
        return dest

    @staticmethod
    def move(filepath, dest):
        """Move a file to a new location."""
        if not os.path.exists(filepath):
            return False
        new_path = shutil.move(filepath, dest)
        return new_path

    
    @staticmethod
    def rename(filepath, new_name):
        """Rename a file in the same folder."""
        if not os.path.exists(filepath):
            return False
        folder = os.path.dirname(filepath)
        new_path = os.path.join(folder, new_name)
        os.rename(filepath, new_path)
        return new_path

    
    @staticmethod
    def read(filepath, mode="r"):
        """Read file contents (default text mode)."""
        if not os.path.exists(filepath):
            return None
        with open(filepath, mode, encoding="utf-8", errors="ignore") as f:
            return f.read()

    
    @staticmethod
    def write(filepath, content, mode="w", newline=True):
        """Write content to a file (overwrite by default, set mode to 'a' for appending only/no overwrite)."""
        with open(filepath, mode, encoding="utf-8") as f:
            if newline: 
                f.write("\n" + str(content))
            
            else:
                f.write(str(content))
                
        return filepath
    
    

    @staticmethod
    def exists(filepath):
        """Check if a file exists."""
        return os.path.exists(filepath)

    @staticmethod
    def size(filepath):
        """Get file size in bytes."""
        if not os.path.exists(filepath):
            return -1
        return os.path.getsize(filepath)

class Directory:
    def __init__(self, path=None):
        """Directory..."""
        # default to current working directory
        self.path = os.path.abspath(path) if path else os.getcwd()

    def ls(self):
        """List files & folders in the current directory."""
        try:
            return os.listdir(self.path)
        except FileNotFoundError:
            return []

    def cd(self, subpath):
        """Change into a subdirectory (relative or absolute)."""
        new_path = os.path.abspath(os.path.join(self.path, subpath))
        if os.path.isdir(new_path):
            self.path = new_path
            return self.path
        return False

    def pwd(self):
        """Return current directory path."""
        return self.path

    
    
    def mkdir(self, name):
        """Create a subdirectory inside current directory."""
        new_dir = os.path.join(self.path, name)
        os.makedirs(new_dir, exist_ok=True)
        return new_dir

    def rm(self, target, recursive=False):
        """Remove file/folder inside current directory."""
        target_path = os.path.join(self.path, target)
        if os.path.isfile(target_path):
            os.remove(target_path)
            return True
        elif os.path.isdir(target_path) and recursive:
            shutil.rmtree(target_path)
            return True
        return False

    def cat(self, filename):
        """Show file contents (like 'cat')."""
        target_path = os.path.join(self.path, filename)
        if os.path.isfile(target_path):
            with open(target_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        return None

    def tree(self, depth=1):
        """List files & dirs like 'tree', limited depth."""
        output = []
        for root, dirs, files in os.walk(self.path):
            level = root.replace(self.path, "").count(os.sep)
            if level >= depth:
                continue
            indent = " " * 4 * level
            output.append(f"{indent}{os.path.basename(root)}/")
            for f in files:
                output.append(f"{indent}    {f}")
        return "\n".join(output)

class Clipboard:
    def __init__(self):
        """stuff to do with clipboards..."""
        # Internal clipboard storage
        self.clipboardls = []

    
    
    def getcontents(self):
        """
        Gets the current system clipboard contents 
        (text only) and adds it to the list if new.
        Returns the full clipboard history list.
        """
        try:
            content = pyperclip.paste()
            if content and content not in self.clipboardls:
                self.clipboardls.append(content)
            return self.clipboardls
        except Exception as e:
            # print(f"Clipboard error: {e}")
            return self.clipboardls

    def add(self, content):
        """
        Adds something to the clipboard list AND copies it 
        to the system clipboard.
        """
        if content not in self.clipboardls:
            self.clipboardls.append(content)
        pyperclip.copy(content)
        return True

    
    
    def remove(self, content):
        """
        Removes something from the clipboard history list.
        If the removed item was the current clipboard, 
        clears the system clipboard too.
        """
        if content in self.clipboardls:
            self.clipboardls.remove(content)
            # Clear system clipboard if it was the active one
            if pyperclip.paste() == content:
                pyperclip.copy("")
            return True
        return False


    def clear(self):
        """Clears the entire clipboard history and system clipboard."""
        self.clipboardls.clear()
        pyperclip.copy("")
        return True

    

    def last(self):
        """Returns the last copied item (if any)."""
        return self.clipboardls[-1] if self.clipboardls else None

    
    def history(self):
        """Returns the clipboard history as a list."""
        return list(self.clipboardls)

class StartupManager:
    def __init__(self):
        self.startup_folder = self.getfolder()
        self.current_script = os.path.abspath(sys.argv[0])
        self.script_name = os.path.basename(self.current_script)
    
    def getfolder(self):
        """Get the Windows startup folder path"""
        try:
            startup_folder = os.path.join(
                os.environ['APPDATA'],
                'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup'
            )
            os.makedirs(startup_folder, exist_ok=True)
            return startup_folder
        except Exception as e:
            # print(f"Error getting startup folder: {e}")
            return None
    
    def checkstartup(self):
        """Check if script is in startup folder"""
        if not self.startup_folder:
            return False
        
        startup_script_path = os.path.join(self.startup_folder, self.script_name)
        return os.path.exists(startup_script_path), startup_script_path
    
    def add_to_startup(self):
        """Add script to startup folder"""
        if not self.startup_folder:
            return False
        
        destination_path = os.path.join(self.startup_folder, self.script_name)
        
        try:
            shutil.copy2(self.current_script, destination_path)
            return True, destination_path
        except Exception as e:
            return False, str(e)
    
    def remove_from_startup(self):
        """Remove script from startup folder"""
        
        if not self.startup_folder:
            return False
        
        startup_script_path = os.path.join(self.startup_folder, self.script_name)
        
        try:
            if os.path.exists(startup_script_path):
                os.remove(startup_script_path)
                return True
            return False
        except Exception as e:
            # print(f"Error removing from startup: {e}")
            return False






def jumpscare():
    """jumpscares the user"""
    pass


def Implode():
    """WARNING, RUN THIS ON A DUMMY SCRIPT (COULD WIPE YOUR CODE).
    gets the path of the script running the file, runs a shell code that deletes this python/exe file, self-destructing.
    """
    
    path = os.path.abspath(sys.argv[0])  # path to the currently running file
    # spawn a separate command to delete the file after a delay
    if os.name == "nt":
        cmd = f'cmd /c "ping 127.0.0.1 -n 2 > nul & del "{path}""'
        subprocess.Popen(cmd, shell=True)
    else:
        cmd = f"sh -c 'sleep 1 && rm \"{path}\"'"
        subprocess.Popen(cmd, shell=True)
    os._exit(0)


def exec64(code, is_encoded=True):
    """executes python code encoded with base64 (decodes at runtime) using exec(),
    why is it base64 encoded? because yes"""
    
    try:
        exec(b64decode(code).decode('utf-8')) if is_encoded else exec(code)
    
    except Exception as e:
        return e


def TerminalExec(cmd):
    """executes code in command prompt silently and return the result, 
    doesn't remember anything so if u type ||>cd sigma|| it will go there but useless"""
    
    try:
        result = subprocess.run(["cmd", "/c", cmd], capture_output=True, text=True)
        return result.stdout
    
    except Exception as e: return f"Error: {e}"


def Powershell(cmd):
    """executes code in powershell silently and return the result,
     doesn't remember anything so if u type ||>cd sigma|| it will go there but useless"""
    try:
        result = subprocess.run(
        ["powershell", "-Command", cmd],
        capture_output=True, text=True
    )

        return result.stdout
    
    except Exception as e: return f"Error: {e}"


def InterceptShutdown():
    """Too risky with windows so... nah i'd win (might make windows act weirdly, if you REALLY want it ask chatgpt or sum idk)"""
    pass


def SafeExec(payload, extension='.txt', name='suspicious file'):
    """create, inject code and safely execute some code!!1!1 (literally the same as NewFileInjection() but with some extra steps :\)"""
    path = NewFileInjection(name+extension, payload)
    sleep(0.5)
    Powershell(f"python \"{path}\"")


def NewFileInjection(filepath, code, run=False):
    """creates a new file and injects some content init."""
    File.create(filepath, code)
    return filepath


def SelfTerminate():
    """kill teh current python process using os._exit(0)"""
    os._exit(0)


def FetchDeviceInfo():
    """Not needed, also why tf would we wanna do data theft? unethical."""
    pass

def notif(title, message, appname, timeout):
    notification.notify(
        title=title,
        message=message,
        app_name=appname,
        timeout=timeout  # seconds
    )