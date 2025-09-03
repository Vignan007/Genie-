import speech_recognition as sr
import pyttsx3
import os
import subprocess
import fnmatch
import psutil
import win32gui
import win32con
from win32process import GetWindowThreadProcessId
from pathlib import Path
import pyautogui
import time

# Initialize the Genie voice engine
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 160)

APP_TITLES = {
    "excel": "excel.exe",
    "word": "winword.exe",
    "powerpoint": "powerpnt.exe",
    "ppt": "powerpnt.exe"
}

ACTION_KEYWORDS = {
    "minimize": ["minimize", "minimise", "hide"],
    "maximize": ["maximize", "maximise", "full screen"],
    "close": ["close", "shutdown", "exit"]
}

def speak(text):
    tts_engine.say(text)
    tts_engine.runAndWait()

def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Genie is listening...")
        audio = recognizer.listen(source)
        try:
            command = recognizer.recognize_google(audio).lower()
            print(f"You said: {command}")
            return command
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that.")
        except sr.RequestError:
            speak("Speech recognition service is unavailable.")
    return ""

def open_application(app_path):
    try:
        subprocess.Popen(["cmd", "/c", "start", "", app_path], shell=True)
        speak("Opening application.")
    except Exception as e:
        speak(f"Failed to open application. {str(e)}")

def open_file_in_app(filename, extensions, app_path):
    user_dirs = [
        Path.home() / "Desktop",
        Path.home() / "Documents",
        Path.home() / "Downloads",
    ]

    patterns = [f"{filename}{ext}" for ext in extensions]

    for directory in user_dirs:
        for root, _, files in os.walk(directory):
            for pattern in patterns:
                for file in fnmatch.filter(files, pattern):
                    full_path = os.path.join(root, file)
                    try:
                        subprocess.Popen(["cmd", "/c", "start", "", app_path, full_path], shell=True)
                        speak(f"Opening {file} in application.")
                        return
                    except Exception as e:
                        speak(f"Failed to open the file. {str(e)}")
                        return
    speak(f"No matching file found for {filename}.")

def manipulate_window(action, app_name):
    process_name = APP_TITLES.get(app_name)
    if not process_name:
        speak("Unsupported application.")
        return

    matched = False

    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] and proc.info['name'].lower() == process_name:
            pid = proc.info['pid']
            hwnds = []
            def callback(hwnd, _):
                try:
                    _, found_pid = GetWindowThreadProcessId(hwnd)
                    if found_pid == pid and win32gui.IsWindowVisible(hwnd):
                        hwnds.append(hwnd)
                except Exception:
                    pass
            win32gui.EnumWindows(callback, None)
            for hwnd in hwnds:
                matched = True
                window_title = win32gui.GetWindowText(hwnd)
                try:
                    if action == "minimize":
                        win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                        speak(f"Minimized: {window_title or app_name}")
                    elif action == "maximize":
                        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
                        speak(f"Maximized: {window_title or app_name}")
                    elif action == "close":
                        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                        speak(f"Closed: {window_title or app_name}")
                except Exception as e:
                    speak(f"Failed to {action} window: {window_title or app_name}. Error: {str(e)}")
            break

    if not matched:
        speak(f"No running window found for {app_name}.")

def parse_and_act(command):
    for action, keywords in ACTION_KEYWORDS.items():
        for keyword in keywords:
            if keyword in command:
                for app_key in APP_TITLES:
                    if app_key in command:
                        manipulate_window(action, app_key)
                        return True
    return False

def play_presentation():
    time.sleep(1)
    try:
        pyautogui.press('f5')
        speak("Starting the presentation.")
    except Exception as e:
        speak(f"Failed to start the presentation. {str(e)}")

def next_slide():
    try:
        pyautogui.press('right')
        speak("Next slide.")
    except Exception as e:
        speak(f"Failed to go to next slide. {str(e)}")

def previous_slide():
    try:
        pyautogui.press('left')
        speak("Previous slide.")
    except Exception as e:
        speak(f"Failed to go to previous slide. {str(e)}")

def main():
    speak("Hello, I am Genie. How can I help you?")
    while True:
        command = listen()
        if not command:
            continue

        if parse_and_act(command):
            continue

        if "play presentation" in command or "start presentation" in command:
            play_presentation()
            continue

        if "next slide" in command:
            next_slide()
            continue

        if "previous slide" in command:
            previous_slide()
            continue

        if ("open excel" in command) and ("in" not in command):
            open_application("excel")
        elif "open" in command and "in excel" in command:
            filename = command.split("open")[-1].split("in excel")[0].strip()
            open_file_in_app(filename, [".xlsx", ".xls"], "excel")

        if ("open word" in command) and ("in" not in command):
            open_application("winword")
        elif "open" in command and "in word" in command:
            filename = command.split("open")[-1].split("in word")[0].strip()
            open_file_in_app(filename, [".docx", ".doc"], "winword")

        if ("open powerpoint" in command or "open ppt" in command) and "in" not in command:
            open_application("powerpnt")
        elif "open" in command and ("in powerpoint" in command or "in ppt" in command):
            filename = command.split("open")[-1].split("in")[0].strip()
            open_file_in_app(filename, [".pptx", ".ppt"], "powerpnt")

        elif "exit" in command or "quit" in command:
            speak("Goodbye!")
            break

# ✅ Correct entry point
if __name__ == "__main__":
    main()
