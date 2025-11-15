import tkinter as tk
from tkinter import ttk, scrolledtext
import requests
import json
import os
import threading

# ==================== إعدادات ====================
SERVER_URL = "http://localhost:6969/ask"
PROXY = "http://user:pass@ip:port"
MODEL = "grok-3-fast"
SESSION_FILE = "grok_session.json"

# ==================== إدارة الجلسة ====================
def load_session():
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return None
    return None


def save_session(extra_data):
    with open(SESSION_FILE, "w", encoding="utf-8") as f:
        json.dump(extra_data, f)

# ==================== إرسال الرسائل ====================
def send_message(message, extra_data=None):
    payload = {
        "proxy": PROXY,
        "message": message,
        "model": MODEL,
        "extra_data": extra_data
    }
    try:
        response = requests.post(SERVER_URL, json=payload)
        return response.json()
    except Exception as e:
        return {"response": f"خطأ: {e}"}

# ==================== واجهة المستخدم ====================
class GrokGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Grok Client GUI – Arabic & English Support")
        self.root.geometry("900x600")
        self.root.configure(bg="#111111")

        self.extra_data = load_session()

        # ====== اختيار اللغة ======
        self.language = tk.StringVar(value="ar")
        lang_frame = tk.Frame(root, bg="#111111")
        lang_frame.pack(pady=5)

        ttk.Radiobutton(lang_frame, text="العربية", variable=self.language, value="ar").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(lang_frame, text="English", variable=self.language, value="en").pack(side=tk.LEFT, padx=10)

        # ====== صندوق المحادثة ======
        self.chat_box = scrolledtext.ScrolledText(root, font=("Segoe UI", 12), bg="#000000", fg="#00ff6a", wrap=tk.WORD)
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.chat_box.insert(tk.END, "🔵 تم تحميل الجلسة. ابدأ الكتابة...\n" if self.extra_data else "🟡 جلسة جديدة بدأت.\n")

        # ====== إدخال الرسالة ======
        entry_frame = tk.Frame(root, bg="#111111")
        entry_frame.pack(fill=tk.X, padx=10, pady=5)

        self.entry = tk.Entry(entry_frame, font=("Segoe UI", 14), bg="#222222", fg="#00ff6a")
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        send_btn = tk.Button(entry_frame, text="إرسال / Send", font=("Segoe UI", 12), bg="#00cc55", fg="white", command=self.send_message_thread)
        send_btn.pack(side=tk.RIGHT, padx=5)

        # زر نسخ آخر رد
        copy_btn = tk.Button(entry_frame, text="📋 نسخ آخر رد", font=("Segoe UI", 12), bg="#444444", fg="white", command=self.copy_last_message)
        copy_btn.pack(side=tk.RIGHT, padx=5)

    # تشغيل إرسال الرسالة في Thread لتجنب تعليق الواجهة
    def send_message_thread(self):
        threading.Thread(target=self.process_message).start()

    def copy_last_message(self):
        try:
            text = self.chat_box.get("end-3l", "end-1l")  # آخر سطرين تقريباً
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            print("Copied:", text)
        except:
            pass

    def process_message(self):
        message = self.entry.get().strip()
        if not message:
            return

        lang = self.language.get()

        if lang == "ar":
            self.chat_box.insert(tk.END, f"\n🧑 المستخدم: {message}\n", "user")
        else:
            self.chat_box.insert(tk.END, f"\n🧑 You: {message}\n", "user")

        self.entry.delete(0, tk.END)

        data = send_message(message, self.extra_data)

        # تحديث الجلسة
        if "extra_data" in data and data["extra_data"]:
            self.extra_data = data["extra_data"]
            save_session(self.extra_data)

        # الرد
        response_text = data.get("response", "No Response")

        if lang == "ar":
            self.chat_box.insert(tk.END, f"🤖 جروك: {response_text}\n", "bot")
        else:
            self.chat_box.insert(tk.END, f"🤖 Grok: {response_text}\n", "bot")

        self.chat_box.see(tk.END)

# ==================== تشغيل البرنامج ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = GrokGUI(root)
    root.mainloop()