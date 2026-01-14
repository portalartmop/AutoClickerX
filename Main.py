import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Controller as KeyboardController, Listener, KeyCode, Key
import threading
import time
import sys
import winsound  # Windows-only sound

KEYBOARD_KEYS = [
    'a','b','c','d','e','f','g','h','i','j','k','l','m',
    'n','o','p','q','r','s','t','u','v','w','x','y','z',
    '0','1','2','3','4','5','6','7','8','9',
    'space','enter','tab','backspace','shift','ctrl','alt','esc',
    'up','down','left','right'
]

SPECIAL_KEYS_MAP = {
    "space": Key.space,
    "enter": Key.enter,
    "tab": Key.tab,
    "backspace": Key.backspace,
    "shift": Key.shift,
    "ctrl": Key.ctrl,
    "alt": Key.alt,
    "esc": Key.esc,
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
}

mouse = MouseController()
keyboard = KeyboardController()

clicking = False
selected_mode = "ultra"
custom_delay = 0.001
target_type = "mouse"
mouse_button = Button.left
keyboard_key = 'a'
TOGGLE_KEY = KeyCode(char='`')

def play_sound_start():
    winsound.MessageBeep(winsound.MB_ICONASTERISK)

def play_sound_stop():
    winsound.MessageBeep(winsound.MB_ICONHAND)

def run_macro_sequence():
    lines = macro_text.get("1.0", tk.END).strip().splitlines()
    for line in lines:
        if not clicking:
            break
        try:
            key_name, duration = line.strip().split()
            duration = float(duration)

            if key_name.lower() == "wait":
                elapsed = 0
                interval = 0.01
                while elapsed < duration:
                    if not clicking:
                        break
                    time.sleep(interval)
                    elapsed += interval
                continue

            key = SPECIAL_KEYS_MAP.get(key_name.lower(), key_name.lower())
            keyboard.press(key)
            elapsed = 0
            interval = 0.01
            while elapsed < duration:
                if not clicking:
                    break
                time.sleep(interval)
                elapsed += interval
            keyboard.release(key)

        except Exception as e:
            print(f"Macro error: {e}")

def click_loop():
    if target_type == "macro":
        while clicking:
            run_macro_sequence()
    else:
        while clicking:
            if target_type == "mouse":
                mouse.click(mouse_button)
            elif target_type == "keyboard":
                keyboard.press(keyboard_key)
                keyboard.release(keyboard_key)
            time.sleep(0.001 if selected_mode == "ultra" else custom_delay)

def toggle_clicking():
    global clicking
    update_mode()
    update_target()
    clicking = not clicking
    start_btn.config(text="Stop" if clicking else "Start")
    if clicking:
        play_sound_start()
        threading.Thread(target=click_loop, daemon=True).start()
    else:
        play_sound_stop()

def update_mode():
    global selected_mode, custom_delay
    mode = mode_var.get()
    if mode == "Ultra Fast":
        selected_mode = "ultra"
    else:
        selected_mode = "custom"
        try:
            cps = float(cps_entry.get())
            custom_delay = max(0.001, 1.0 / cps)
        except:
            custom_delay = 0.01

def update_target(event=None):
    global target_type, mouse_button, keyboard_key
    target_type = target_var.get().lower()
    if target_type == "mouse":
        btn = mouse_var.get()
        mouse_button = {"Left": Button.left, "Right": Button.right, "Middle": Button.middle}.get(btn, Button.left)
        mouse_frame.pack(pady=6)
        keyboard_frame.pack_forget()
        macro_frame.pack_forget()
    elif target_type == "keyboard":
        key_name = key_var.get().lower()
        keyboard_key = SPECIAL_KEYS_MAP.get(key_name, key_name)
        keyboard_frame.pack(pady=6)
        mouse_frame.pack_forget()
        macro_frame.pack_forget()
    elif target_type == "macro":
        macro_frame.pack(pady=6)
        mouse_frame.pack_forget()
        keyboard_frame.pack_forget()

def on_press(key):
    if key == TOGGLE_KEY:
        toggle_clicking()

def start_hotkey_listener():
    listener = Listener(on_press=on_press)
    listener.daemon = True
    listener.start()

def disable_maximize_button(win):
    if sys.platform == "win32":
        import ctypes
        GWL_STYLE = -16
        WS_MAXIMIZEBOX = 0x00010000
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
        style = ctypes.windll.user32.GetWindowLongPtrW(hwnd, GWL_STYLE)
        style &= ~WS_MAXIMIZEBOX
        ctypes.windll.user32.SetWindowLongPtrW(hwnd, GWL_STYLE, style)
        SWP_NOMOVE = 0x2
        SWP_NOSIZE = 0x1
        SWP_NOZORDER = 0x4
        SWP_FRAMECHANGED = 0x20
        ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0,
                                          SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

def on_configure(event):
    max_width, max_height = 480, 700
    if event.width > max_width or event.height > max_height:
        root.geometry(f"{max_width}x{max_height}")

def apply_light_theme():
    root.configure(bg="white")
    style.configure("TLabel", background="white", foreground="black")
    style.configure("TButton", background="#e1e1e1", foreground="black")
    style.configure("TCombobox", fieldbackground="white", background="#e1e1e1", foreground="black")
    style.configure("TEntry", fieldbackground="white", foreground="black")

    for widget in [mode_combo, target_combo, mouse_combo, key_combo]:
        widget.configure(background="white", foreground="black")
        try:
            widget.children["!entry"].configure(background="white", foreground="black")
        except Exception:
            pass

    mouse_frame.configure(bg="white")
    keyboard_frame.configure(bg="white")
    macro_frame.configure(bg="white")

    for lbl in info_labels:
        lbl.configure(bg="white", fg="#555")

    macro_text.configure(bg="white", fg="black", insertbackground="black", highlightthickness=0, borderwidth=0)

def save_macros():
    content = macro_text.get("1.0", tk.END)
    file_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                             filetypes=[("Text Files", "*.txt")])
    if file_path:
        with open(file_path, "w") as f:
            f.write(content)
        messagebox.showinfo("Saved", "Macro saved successfully!")

def load_macros():
    file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if file_path:
        with open(file_path, "r") as f:
            content = f.read()
        macro_text.delete("1.0", tk.END)
        macro_text.insert("1.0", content)
        messagebox.showinfo("Loaded", "Macro loaded successfully!")

root = tk.Tk()
root.title("AutoClickerX - Light Theme")
root.geometry("480x700")
root.resizable(False, False)
root.bind("<Configure>", on_configure)

style = ttk.Style()
style.theme_use("clam")
style.configure("TLabel", font=("Consolas", 11))
style.configure("TButton", font=("Consolas", 12), padding=8)
style.configure("TCombobox", font=("Consolas", 11))
style.configure("TEntry", font=("Consolas", 11))

# Black text button style
style.configure("Black.TButton", foreground="black")

ttk.Label(root, text="⚡ AUTOCLICKER-X", font=("Consolas", 16, "bold")).pack(pady=12)

ttk.Label(root, text="Mode:").pack(pady=(10, 0))
mode_var = tk.StringVar(value="Ultra Fast")
mode_combo = ttk.Combobox(root, textvariable=mode_var, values=["Ultra Fast", "Custom CPS"], state="readonly")
mode_combo.pack()

ttk.Label(root, text="Custom CPS:").pack(pady=(10, 0))
cps_entry = ttk.Entry(root)
cps_entry.insert(0, "20")
cps_entry.pack()

ttk.Label(root, text="Target Type:").pack(pady=(10, 0))
target_var = tk.StringVar(value="Mouse")
target_combo = ttk.Combobox(root, textvariable=target_var, values=["Mouse", "Keyboard", "Macro"], state="readonly")
target_combo.pack()
target_combo.bind("<<ComboboxSelected>>", update_target)

mouse_frame = tk.Frame(root)
ttk.Label(mouse_frame, text="Mouse Button:").pack(pady=4)
mouse_var = tk.StringVar(value="Left")
mouse_combo = ttk.Combobox(mouse_frame, textvariable=mouse_var, values=["Left", "Right", "Middle"], state="readonly")
mouse_combo.pack()

keyboard_frame = tk.Frame(root)
ttk.Label(keyboard_frame, text="Keyboard Key:").pack(pady=4)
key_var = tk.StringVar(value="a")
key_combo = ttk.Combobox(keyboard_frame, textvariable=key_var, values=KEYBOARD_KEYS, state="readonly")
key_combo.pack()

macro_frame = tk.Frame(root, bg="white")
ttk.Label(macro_frame, text="🎯 Macro Commands (key seconds):").pack(pady=(4, 0))

macro_box = tk.Frame(macro_frame, bg="white", highlightbackground="black", highlightthickness=1)
macro_box.pack(pady=6)

macro_text = tk.Text(
    macro_box,
    height=8, width=44,
    font=("Consolas", 10),
    bg="white", fg="black",
    insertbackground="black",
    highlightthickness=0,
    borderwidth=0,
    padx=10, pady=5
)
macro_text.pack()
macro_text.insert("1.0", "w 4\ns 3\nspace 1.5")

macro_btn_frame = tk.Frame(macro_frame, bg="white")
macro_btn_frame.pack(pady=6)
save_macro_btn = ttk.Button(macro_btn_frame, text="💾 Save Macro", command=save_macros, style="Black.TButton")
save_macro_btn.pack(side="left", padx=5)
load_macro_btn = ttk.Button(macro_btn_frame, text="📂 Load Macro", command=load_macros, style="Black.TButton")
load_macro_btn.pack(side="left", padx=5)

for cb in [mode_combo, target_combo, mouse_combo, key_combo]:
    cb.configure(foreground="black")
    try:
        cb.children["!entry"].configure(foreground="black")
    except Exception:
        pass

start_btn = ttk.Button(root, text="Start", command=toggle_clicking)
start_btn.pack(pady=20)

info_texts = [
    "Toggle Hotkey: ` (Backtick)",
    "Max Speed: 1000 CPS (1 ms delay)",
    "Works in Games & Background",
    "Macros editable and savable"
]
info_labels = []
for txt in info_texts:
    lbl = tk.Label(root, text=txt, font=("Consolas", 10), fg="#555", bg="white")
    lbl.pack()
    info_labels.append(lbl)

update_target()
apply_light_theme()
start_hotkey_listener()
disable_maximize_button(root)

root.mainloop()
