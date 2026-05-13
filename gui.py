import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
from nlp_processor import handle_input, process_file
from voice_engine import speak, listen, skip_speech, set_skip_flag
import threading
import os
import json
from PIL import ImageTk, Image

conversation_history = []
recorded_chat = []

# Colors from LARS_icon theme
BG_COLOR = "#1c1f26"
TEXT_COLOR = "#ffffff"
ACCENT_COLOR = "#7f9cf5"
FONT = ("Segoe UI", 10)

# Paths to assets
ASSET_DIR = os.path.join(os.getcwd(), "assets")
MIC_ICON = os.path.join(ASSET_DIR, "mic_icon.png")
MIC_ON = os.path.join(ASSET_DIR, "mic_on.png")
MIC_OFF = os.path.join(ASSET_DIR, "mic_off.png")
LARS_ICON = os.path.join(ASSET_DIR, "LARS_icon.gif")
PAPERCLIP_ICON = os.path.join(ASSET_DIR, "paperclip_icon.png")

is_listening = False

def resize_image(image_path, size):
    img = Image.open(image_path)
    img = img.resize(size, Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)

def send_message(event=None):
    user_input = entry.get()
    if user_input.strip():
        chat_area.insert(tk.END, "You: " + user_input + "\n")
        chat_area.see(tk.END)
        recorded_chat.append(("You", user_input))
        conversation_history.append({"role": "user", "parts": [user_input]})
        entry.delete(0, tk.END)

        def background_task():
            response = handle_input(user_input, conversation_history)
            conversation_history.append({"role": "model", "parts": [response]})

            def update_gui():
                if "$" in response:
                    chat_area.insert(tk.END, "LARS: ", "latex")
                    chat_area.insert(tk.END, response + "\n", "latex")
                else:
                    chat_area.insert(tk.END, "LARS: " + response + "\n")
                chat_area.see(tk.END)
                recorded_chat.append(("LARS", response))
                set_skip_flag(False)

            chat_area.after(0, update_gui)
            speak(response)

        threading.Thread(target=background_task, daemon=True).start()

def upload_file():
    file_path = filedialog.askopenfilename(filetypes=[
        ("Image Files", "*.png"),
        ("Image Files", "*.jpg"),
        ("Image Files", "*.jpeg"),
        ("PDF Files", "*.pdf"),
        ("Word Documents", "*.docx")
    ])
    if file_path:
        chat_area.insert(tk.END, f"[File uploaded: {file_path}]\n")
        chat_area.see(tk.END)

        def background_task():
            response = process_file(file_path)

            def update_gui():
                chat_area.insert(tk.END, "LARS: " + response + "\n")
                chat_area.see(tk.END)
                recorded_chat.append(("LARS", response))
                set_skip_flag(False)

            chat_area.after(0, update_gui)
            speak(response)

        threading.Thread(target=background_task, daemon=True).start()

def toggle_voice():
    global is_listening
    if is_listening:
        mic_button.config(image=mic_off_img)
        is_listening = False
    else:
        mic_button.config(image=mic_on_img)
        is_listening = True
        threading.Thread(target=voice_input, daemon=True).start()

def voice_input():
    user_input = listen()
    def update_gui_user():
        chat_area.insert(tk.END, "You (voice): " + user_input + "\n")
        chat_area.see(tk.END)
    chat_area.after(0, update_gui_user)

    recorded_chat.append(("You", user_input))
    conversation_history.append({"role": "user", "parts": [user_input]})

    response = handle_input(user_input, conversation_history)
    conversation_history.append({"role": "model", "parts": [response]})

    def update_gui_lars():
        chat_area.insert(tk.END, "LARS: " + response + "\n")
        chat_area.see(tk.END)
        recorded_chat.append(("LARS", response))
        set_skip_flag(False)

    chat_area.after(0, update_gui_lars)
    speak(response)

def save_chat():
    file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Files", "*.json")])
    if file_path:
        with open(file_path, "w") as f:
            json.dump(recorded_chat, f, indent=2)
        messagebox.showinfo("Saved", "Chat history saved successfully!")

def delete_chat():
    global recorded_chat, conversation_history
    recorded_chat = []
    conversation_history = []
    chat_area.delete(1.0, tk.END)
    messagebox.showinfo("Deleted", "Chat history cleared successfully!")

def launch_gui():
    global entry, chat_area, mic_button, mic_icon_img, mic_on_img, mic_off_img, paperclip_img
    window = tk.Tk()
    window.title("LARS - Educational Assistant")
    window.configure(bg=BG_COLOR)
    window.geometry("800x600")

    try:
        lars_icon_img = tk.PhotoImage(file=LARS_ICON)
        window.iconphoto(False, lars_icon_img)
    except tk.TclError:
        pass

    # Main layout frame
    main_frame = tk.Frame(window, bg=BG_COLOR)
    main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

    # Chat area
    chat_area = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, width=60, height=20, font=FONT, bg=BG_COLOR, fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
    chat_area.tag_configure("latex", foreground=ACCENT_COLOR)
    chat_area.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)

    # Input section
    input_frame = tk.Frame(main_frame, bg=BG_COLOR)
    input_frame.pack(fill=tk.X, pady=5)

    entry = tk.Entry(input_frame, width=50, font=FONT, bg="#2a2d36", fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
    entry.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
    entry.focus_set()
    window.bind("<Return>", send_message)

    send_button = tk.Button(input_frame, text="Send", command=send_message, bg=ACCENT_COLOR, fg="white", font=FONT)
    send_button.pack(side=tk.LEFT, padx=5, pady=5)

    paperclip_img = resize_image(PAPERCLIP_ICON, (24, 24))
    upload_button = tk.Button(input_frame, image=paperclip_img, command=upload_file, bg=BG_COLOR, bd=0)
    upload_button.pack(side=tk.LEFT, padx=5, pady=5)

    mic_icon_img = resize_image(MIC_ICON, (24, 24))
    mic_on_img = resize_image(MIC_ON, (24, 24))
    mic_off_img = resize_image(MIC_OFF, (24, 24))
    mic_button = tk.Button(input_frame, image=mic_icon_img, command=toggle_voice, bg=BG_COLOR, bd=0)
    mic_button.pack(side=tk.LEFT, padx=5, pady=5)

    skip_button = tk.Button(input_frame, text="Skip Speech", command=lambda: (set_skip_flag(True), skip_speech()), bg=ACCENT_COLOR, fg="white", font=FONT)
    skip_button.pack(side=tk.LEFT, padx=5, pady=5)

    # Action & subject controls
    actions_frame = tk.Frame(main_frame, bg=BG_COLOR)
    actions_frame.pack(fill=tk.X, pady=5)

    action_var = tk.StringVar(value="Actions")
    action_menu = ttk.OptionMenu(actions_frame, action_var, "Actions", "Save Chat", "Delete Chat", command=lambda x: save_chat() if x == "Save Chat" else delete_chat())
    action_menu.config(width=10)
    action_menu.pack(side=tk.LEFT, padx=5)

    subject_var = tk.StringVar(value="Select Subject")
    subjects = ["Math", "Science", "English", "History", "Computer Science"]
    subject_menu = ttk.OptionMenu(actions_frame, subject_var, "Select Subject", *subjects, command=lambda s: quick_prompt(s))
    subject_menu.config(width=15)
    subject_menu.pack(side=tk.LEFT, padx=5)

    def quick_prompt(subject):
        user_input = f"I need help with {subject}."
        response_template = (
            "I am happy to help with {}! Please tell me what we are working on here. "
            "You can upload an image or document of the questions, and I will walk you through it. "
            "It would be especially helpful if you share your current progress or what you have tried already."
        )
        response = response_template.format(subject.capitalize())
        chat_area.insert(tk.END, "You: " + user_input + "\n")
        chat_area.insert(tk.END, "LARS: " + response + "\n")
        chat_area.see(tk.END)
        recorded_chat.append(("You", user_input))
        recorded_chat.append(("LARS", response))
        conversation_history.append({"role": "user", "parts": [user_input]})
        conversation_history.append({"role": "model", "parts": [response]})
        set_skip_flag(False)
        speak(response)

    window.mainloop()
