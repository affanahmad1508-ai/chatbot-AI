import os
import webbrowser
import datetime
import subprocess
import shutil
import speech_recognition as sr
import pyttsx3

from pathlib import Path
from urllib.parse import quote_plus
from openai import OpenAI
from config import api_key

# ==========================================
# INITIALIZATION
# ==========================================

client = OpenAI(api_key=api_key)

chat_history = []

# Initialize voice engine
engine = pyttsx3.init()
engine.setProperty("rate", 175)
engine.setProperty("volume", 1.0)

USER_HOME = Path.home()

SEARCH_LOCATIONS = [
    USER_HOME / "Desktop",
    USER_HOME / "Documents",
    USER_HOME / "Downloads",
    USER_HOME / "Pictures",
    USER_HOME / "Videos",
    USER_HOME / "Music",
]

SKIP_FOLDERS = {
    ".git", ".venv", "node_modules",
    "__pycache__", "AppData"
}


# ==========================================
# VOICE OUTPUT
# ==========================================

def say(text):
    print("Jarvis:", text)

    try:
        engine.say(str(text))
        engine.runAndWait()
    except Exception as e:
        print("Voice Error:", e)


# ==========================================
# AI CHAT
# ==========================================

def chat(query):

    global chat_history

    chat_history.append({
        "role": "user",
        "content": query
    })

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions="You are Jarvis, a helpful Windows desktop voice assistant. Address the user politely.",
            input=chat_history
        )

        answer = response.output_text

        chat_history.append({
            "role": "assistant",
            "content": answer
        })

        # Keep conversation history manageable
        chat_history = chat_history[-20:]

        say(answer)

        return answer

    except Exception as e:
        print("OpenAI Error:", e)
        say("Sorry sir, I encountered an error.")


# ==========================================
# SAVE AI RESPONSES
# ==========================================

def ai(prompt):

    try:

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )

        answer = response.output_text

        os.makedirs("Openai", exist_ok=True)

        filename = (
            "Openai/response_"
            + datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".txt"
        )

        with open(filename, "w", encoding="utf-8") as f:
            f.write(answer)

        say("AI response saved successfully.")
        say(answer)

        return answer


    except Exception as e:
        print("OpenAI Error:", e)
        say("Unable to generate response.")


# ==========================================
# OPEN ANY WEBSITE
# ==========================================

def open_website(query):

    websites = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "whatsapp": "https://web.whatsapp.com",
        "facebook": "https://www.facebook.com",
        "instagram": "https://www.instagram.com",
        "gmail": "https://mail.google.com",
        "github": "https://github.com",
        "chatgpt": "https://chatgpt.com"
    }

    for name, url in websites.items():

        if name in query:
            webbrowser.open(url)
            say(f"Opening {name} sir.")
            return True

    return False


# ==========================================
# OPEN INSTALLED APPLICATIONS
# ==========================================

APP_COMMANDS = {

    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "calc": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "file explorer": ["explorer.exe"],
    "explorer": ["explorer.exe"],
    "task manager": ["taskmgr.exe"],
    "command prompt": ["cmd.exe"],
    "control panel": ["control.exe"],
    "settings": ["ms-settings:"],

    "chrome": ["chrome.exe"],
    "google chrome": ["chrome.exe"],
    "edge": ["msedge.exe"],
    "microsoft edge": ["msedge.exe"],
    "firefox": ["firefox.exe"],
    "vlc": ["vlc.exe"],
    "visual studio code": ["code.exe"],
    "vs code": ["code.exe"],
    "pycharm": ["pycharm64.exe"]
}


def get_start_menu_shortcuts():

    folders = [
        Path(os.environ.get("APPDATA", "")) /
        "Microsoft/Windows/Start Menu/Programs",

        Path(os.environ.get("PROGRAMDATA", "")) /
        "Microsoft/Windows/Start Menu/Programs"
    ]

    for folder in folders:

        if folder.exists():

            for root, dirs, files in os.walk(folder):

                dirs[:] = [
                    d for d in dirs
                    if d not in SKIP_FOLDERS
                ]

                for file in files:

                    if file.lower().endswith(".lnk"):
                        yield Path(root) / file


def open_application(app_name):

    app_name = app_name.lower().strip()

    # First check predefined application commands
    if app_name in APP_COMMANDS:

        try:

            subprocess.Popen(APP_COMMANDS[app_name])

            say(f"Opening {app_name} sir.")
            return True

        except Exception:
            pass

    # Then search Windows Start Menu shortcuts
    shortcuts = list(get_start_menu_shortcuts())

    for shortcut in shortcuts:

        name = shortcut.stem.lower()

        if name == app_name or app_name == name:

            try:
                os.startfile(str(shortcut))
                say(f"Opening {shortcut.stem} sir.")
                return True

            except Exception as e:
                print(e)

    # Try an executable available in PATH
    executable = shutil.which(app_name)

    if executable:

        try:
            subprocess.Popen([executable])
            say(f"Opening {app_name} sir.")
            return True

        except Exception as e:
            print(e)

    say(f"Sorry sir, I could not find {app_name}.")
    return False


# ==========================================
# FIND FILES AND FOLDERS
# ==========================================

def find_file(filename, folders_only=False):

    filename = filename.lower().strip()

    if not filename:
        return None

    matches = []

    for location in SEARCH_LOCATIONS:

        if not location.exists():
            continue

        for root, dirs, files in os.walk(location):

            dirs[:] = [
                d for d in dirs
                if d not in SKIP_FOLDERS
            ]

            items = dirs if folders_only else files

            for item in items:

                item_path = Path(root) / item

                if item.lower() == filename:
                    return item_path

                if filename in item.lower():
                    matches.append(item_path)

                if len(matches) >= 10:
                    break

            if len(matches) >= 10:
                break

    if matches:
        return matches[0]

    return None


def open_file_or_folder(name, folders_only=False):

    path = Path(name.strip().strip('"'))

    # First check whether the user provided a complete path
    if path.exists():

        try:
            os.startfile(str(path))
            say(f"Opening {path.name} sir.")
            return True

        except Exception as e:
            print("Opening error:", e)
            return False

    # Search common user folders
    result = find_file(name, folders_only)

    if result:

        try:
            os.startfile(str(result))
            say(f"Opening {result.name} sir.")
            return True

        except Exception as e:
            print("Opening error:", e)
            return False

    say(f"Sorry sir, I could not find {name}.")
    return False


# ==========================================
# OPEN COMMON WINDOWS FOLDERS
# ==========================================

FOLDER_SHORTCUTS = {

    "desktop": USER_HOME / "Desktop",
    "downloads": USER_HOME / "Downloads",
    "documents": USER_HOME / "Documents",
    "pictures": USER_HOME / "Pictures",
    "videos": USER_HOME / "Videos",
    "music": USER_HOME / "Music",
    "home": USER_HOME
}


def open_folder(folder_name):

    folder_name = folder_name.lower().strip()

    if folder_name in FOLDER_SHORTCUTS:

        folder_path = FOLDER_SHORTCUTS[folder_name]

        if folder_path.exists():

            os.startfile(str(folder_path))
            say(f"Opening {folder_name} folder sir.")
            return True

    return open_file_or_folder(
        folder_name,
        folders_only=True
    )


# ==========================================
# GOOGLE SEARCH
# ==========================================

def google_search(query):

    search_url = (
        "https://www.google.com/search?q="
        + quote_plus(query)
    )

    webbrowser.open(search_url)

    say(f"Searching Google for {query}.")


# ==========================================
# TIME AND DATE
# ==========================================

def tell_time():

    now = datetime.datetime.now()

    say(
        "Sir, the time is "
        + now.strftime("%I:%M %p")
    )


def tell_date():

    today = datetime.datetime.now()

    say(
        "Sir, today is "
        + today.strftime("%A, %d %B %Y")
    )


# ==========================================
# SPEECH RECOGNITION
# ==========================================

def takeCommand():

    recognizer = sr.Recognizer()

    try:

        with sr.Microphone() as source:

            print("\nListening...")

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            recognizer.pause_threshold = 0.8

            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=12
            )

        print("Recognizing...")

        query = recognizer.recognize_google(
            audio,
            language="en-in"
        )

        print("You:", query)

        return query.lower().strip()

    except sr.WaitTimeoutError:
        return ""

    except sr.UnknownValueError:
        print("Sorry, I did not understand.")
        return ""

    except Exception as e:
        print("Microphone Error:", e)
        return ""


# ==========================================
# MAIN JARVIS ASSISTANT
# ==========================================

if __name__ == "__main__":

    print("=" * 45)
    print("       WELCOME TO JARVIS AI")
    print("=" * 45)

    say("Jarvis AI is ready. How can I help you sir?")

    while True:

        query = takeCommand()

        if not query:
            continue

        # EXIT
        if "jarvis quit" in query or "exit jarvis" in query:

            say("Goodbye sir. Have a nice day.")
            break

        # RESET CHAT
        elif "reset chat" in query:

            chat_history = []
            say("Chat history has been reset.")

        # TIME
        elif "the time" in query or query == "time":

            tell_time()

        # DATE
        elif "today's date" in query or "what is the date" in query:

            tell_date()

        # OPEN WEBSITES
        elif query.startswith("open ") and open_website(query):

            continue

        # OPEN FOLDER
        elif query.startswith("open folder "):

            folder_name = query.replace(
                "open folder ", "", 1
            )

            open_folder(folder_name)

        # OPEN FILE
        elif query.startswith("open file "):

            filename = query.replace(
                "open file ", "", 1
            )

            open_file_or_folder(filename)

        # FIND FILE
        elif query.startswith("find file "):

            filename = query.replace(
                "find file ", "", 1
            )

            result = find_file(filename)

            if result:
                say(f"File found at {result}")
                os.startfile(str(result.parent))
            else:
                say("Sorry sir, file not found.")

        # OPEN APPLICATION
        elif query.startswith("open application "):

            app_name = query.replace(
                "open application ", "", 1
            )

            open_application(app_name)

        elif query.startswith("open app "):

            app_name = query.replace(
                "open app ", "", 1
            )

            open_application(app_name)

        # OPEN ANY APPLICATION
        elif query.startswith("open "):

            app_name = query.replace(
                "open ", "", 1
            )

            if not open_application(app_name):

                say("Would you like me to search Google?")

        # GOOGLE SEARCH
        elif query.startswith("search google for "):

            search_query = query.replace(
                "search google for ", "", 1
            )

            google_search(search_query)

        elif query.startswith("search for "):

            search_query = query.replace(
                "search for ", "", 1
            )

            google_search(search_query)

        # AI PROMPT AND SAVE
        elif query.startswith("using artificial intelligence"):

            ai(query)

        # NORMAL AI CHAT
        else:

            print("Jarvis is thinking...")
            chat(query)
