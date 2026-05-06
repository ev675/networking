import tkinter as tk
from tkinter import ttk, messagebox
import pyautogui
import threading
import speech_recognition as sr
import pyttsx3
import webbrowser
import time

class EmergencyKeyboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Emergency Virtual Keyboard")
        self.root.geometry("800x400")
        self.root.attributes("-topmost", True)  # Keep on top
        self.root.configure(bg="#2c3e50")

        self.engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.is_listening = False
        self.nato_alphabet = {
            'alpha': 'a', 'bravo': 'b', 'charlie': 'c', 'delta': 'd', 'echo': 'e',
            'foxtrot': 'f', 'golf': 'g', 'hotel': 'h', 'india': 'i', 'juliet': 'j',
            'kilo': 'k', 'lima': 'l', 'mike': 'm', 'november': 'n', 'oscar': 'o',
            'papa': 'p', 'quebec': 'q', 'romeo': 'r', 'sierra': 's', 'tango': 't',
            'uniform': 'u', 'victor': 'v', 'whiskey': 'w', 'x-ray': 'x', 'yankee': 'y', 'zulu': 'z'
        }

        self.setup_ui()
        self.speak("Emergency Virtual Keyboard activated. I am here to help you.")

    def setup_ui(self):
        # Title
        title_label = tk.Label(self.root, text="EMERGENCY VIRTUAL KEYBOARD", font=("Helvetica", 16, "bold"), fg="white", bg="#2c3e50")
        title_label.pack(pady=10)

        # Status Display
        self.status_var = tk.StringVar(value="Status: Ready")
        status_label = tk.Label(self.root, textvariable=self.status_var, font=("Helvetica", 10), fg="#ecf0f1", bg="#2c3e50")
        status_label.pack()

        # Keyboard Frame
        self.kb_frame = tk.Frame(self.root, bg="#2c3e50")
        self.kb_frame.pack(pady=10, padx=10, fill="both", expand=True)

        self.create_keyboard()

        # Control Frame
        control_frame = tk.Frame(self.root, bg="#2c3e50")
        control_frame.pack(pady=10)

        self.voice_btn = tk.Button(control_frame, text="🎤 Start Voice Control", command=self.toggle_voice, 
                                   font=("Helvetica", 12, "bold"), bg="#e74c3c", fg="white", padx=20, pady=10)
        self.voice_btn.pack(side="left", padx=10)

        emergency_btn = tk.Button(control_frame, text="🆘 EMERGENCY HELP", command=self.emergency_action,
                                  font=("Helvetica", 12, "bold"), bg="#f39c12", fg="white", padx=20, pady=10)
        emergency_btn.pack(side="left", padx=10)

        help_btn = tk.Button(control_frame, text="❓ Help", command=self.show_help,
                             font=("Helvetica", 12), bg="#3498db", fg="white", padx=20, pady=10)
        help_btn.pack(side="left", padx=10)

    def create_keyboard(self):
        keys = [
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M'],
            ['Space', 'Backspace', 'Enter', 'Search']
        ]

        for row_idx, row in enumerate(keys):
            row_frame = tk.Frame(self.kb_frame, bg="#2c3e50")
            row_frame.pack()
            for key in row:
                btn = tk.Button(row_frame, text=key, width=8, height=2, 
                                command=lambda k=key: self.on_key_press(k),
                                bg="#34495e", fg="white", font=("Helvetica", 10, "bold"),
                                activebackground="#1abc9c")
                btn.pack(side="left", padx=2, pady=2)

    def emergency_action(self):
        self.speak("Emergency help requested. I am now providing continuous guidance. You can say your search query or type your message now.")
        self.status_var.set("Status: EMERGENCY MODE ACTIVE")

    def on_key_press(self, key):
        if key == 'Space':
            pyautogui.press('space')
        elif key == 'Backspace':
            pyautogui.press('backspace')
        elif key == 'Enter':
            pyautogui.press('enter')
        elif key == 'Search':
            self.speak("What would you like to search for?")
            self.status_var.set("Status: Waiting for search query...")
            # We'll trigger voice search here or manually
            self.start_voice_search()
        else:
            pyautogui.write(key.lower())

    def speak(self, text):
        def _speak():
            self.engine.say(text)
            self.engine.runAndWait()
        threading.Thread(target=_speak, daemon=True).start()

    def toggle_voice(self):
        if not self.is_listening:
            self.is_listening = True
            self.voice_btn.config(text="🛑 Stop Voice Control", bg="#c0392b")
            self.status_var.set("Status: Listening...")
            threading.Thread(target=self.listen_loop, daemon=True).start()
        else:
            self.is_listening = False
            self.voice_btn.config(text="🎤 Start Voice Control", bg="#e74c3c")
            self.status_var.set("Status: Ready")

    def listen_loop(self):
        while self.is_listening:
            try:
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    
                command = self.recognizer.recognize_google(audio).lower()
                self.root.after(0, lambda: self.status_var.set(f"Status: Heard '{command}'"))
                self.process_command(command)
            except sr.WaitTimeoutError:
                continue
            except Exception as e:
                print(f"Error in listen loop: {e}")
                continue

    def process_command(self, command):
        command = command.strip()
        
        # Check for NATO phonetic letters first
        if command in self.nato_alphabet:
            letter = self.nato_alphabet[command]
            pyautogui.write(letter)
            self.speak(f"Typed {letter}")
            return

        if "type" in command:
            text_to_type = command.replace("type", "").strip()
            pyautogui.write(text_to_type)
            self.speak(f"Typed {text_to_type}")
        elif "letter" in command:
            letter_cmd = command.replace("letter", "").strip()
            # Handle cases like "letter alpha" or "letter a"
            if letter_cmd in self.nato_alphabet:
                letter = self.nato_alphabet[letter_cmd]
            else:
                letter = letter_cmd[0] if letter_cmd else ""
            
            if letter:
                pyautogui.write(letter)
                self.speak(f"Typed {letter}")
        elif "search" in command:
            query = command.replace("search", "").strip()
            if query:
                self.perform_search(query)
            else:
                self.start_voice_search()
        elif "enter" in command:
            pyautogui.press('enter')
            self.speak("Pressed Enter")
        elif "backspace" in command:
            pyautogui.press('backspace')
            self.speak("Deleted")
        elif "space" in command:
            pyautogui.press('space')
            self.speak("Space")
        elif "clear" in command:
            pyautogui.hotkey('ctrl', 'a')
            pyautogui.press('backspace')
            self.speak("Cleared text")
        elif "stop" in command:
            self.speak("Voice control stopped")
            self.root.after(0, self.toggle_voice)
        elif len(command) == 1 and command.isalpha():
            # If just a single letter is heard
            pyautogui.write(command)
            self.speak(f"Typed {command}")

    def start_voice_search(self):
        self.speak("Listening for search query")
        try:
            with sr.Microphone() as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
            query = self.recognizer.recognize_google(audio)
            self.perform_search(query)
        except:
            self.speak("I didn't catch that. Please try again.")

    def perform_search(self, query):
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        self.speak(f"Searching for {query}")

    def show_help(self):
        help_text = (
            "Voice Commands:\n"
            "- 'Type [text]': Types the text\n"
            "- 'Letter [A-Z]': Types a single letter\n"
            "- 'Alpha', 'Bravo', ...: NATO phonetic for letters\n"
            "- 'Search [query]': Searches on Google\n"
            "- 'Enter', 'Space', 'Backspace': Keyboard actions\n"
            "- 'Clear': Selects all and deletes\n"
            "- 'Stop': Stops voice control\n\n"
            "This application is designed for emergency use."
        )
        self.speak("You can use NATO phonetic alphabet like Alpha, Bravo for better letter accuracy. Say type, search, or keyboard actions to control your system.")
        tk.messagebox.showinfo("Voice Commands & Help", help_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = EmergencyKeyboardApp(root)
    root.mainloop()
