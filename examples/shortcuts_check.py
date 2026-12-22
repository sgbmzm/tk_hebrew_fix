"""בדיקה ידנית של fix_shortcuts: האם העתקה / הדבקה / גזירה / בחירת הכל עובדות כשהמקלדת בעברית.

להריץ בווינדוס (למשל ב-Thonny):   python examples/shortcuts_check.py
הקובץ משתמש ב-tk_hebrew_fix שבתיקייה שמעליו, ולכן אפשר לבדוק גם בלי להתקין גרסה חדשה.

מה לעשות בחלון:
  1. להקליד או להדביק טקסט בשדה ובחלון הטקסט.
  2. לעבור למקלדת עברית, ולנסות Ctrl+C, Ctrl+V, Ctrl+X, Ctrl+A.
  3. לכבות את התיקון (התיבה למעלה) ולנסות שוב: שם זה לא אמור לעבוד - כך רואים שהתיקון הוא שעשה את זה.
  4. לחזור למקלדת אנגלית ולבדוק שהכל עובד כרגיל, ושום פעולה לא קורית פעמיים.

השורה התחתונה מראה כל לחיצה עם Ctrl: קוד המקש, האות שהתקבלה, ומה התיקון החליט.
"""
import os
import sys
import tkinter as tk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tk_hebrew_fix as htk  # noqa: E402

htk.install()

root = tk.Tk()
root.title(htk.prepare_title("בדיקת קיצורי מקלדת בעברית"))
root.geometry("640x420")

FONT = ("Arial", 12)
state = {"on": True}

top = tk.Frame(root, padx=12, pady=10)
top.pack(fill="x")
label = tk.Label(top, text=htk.prepare(f"tk_hebrew_fix {htk.__version__}  ·  {htk.MODE}  ·  Tk {htk.info()['tk_version']}"), font=("Arial", 9),
                 fg="gray30")
label.pack(anchor="e")

on = tk.BooleanVar(value=True)
htk.checkbutton(top, "התיקון פועל (אפשר לכבות ולהשוות)", variable=on,
                command=lambda: state.update(on=on.get())).pack(anchor="e", pady=4)

tk.Label(root, text=htk.prepare("שדה הקלדה:"), font=FONT).pack(anchor="e", padx=12)
entry = tk.Entry(root, width=40, font=FONT)
entry.pack(anchor="e", padx=12, pady=(0, 8))
entry.insert(0, "שלום Hello 123")

tk.Label(root, text=htk.prepare("חלון טקסט:"), font=FONT).pack(anchor="e", padx=12)
text = tk.Text(root, height=7, font=FONT, padx=8, pady=6)
text.pack(fill="both", expand=True, padx=12)
htk.text_insert(text, "end", "שורה ראשונה עם מספר 42\nשורה שנייה\n")

status = tk.Label(root, text="", font=("Arial", 10), fg="navy", anchor="e")
status.pack(fill="x", padx=12, pady=8)

# התיקון עצמו. הדגל state["on"] הוא רק לבדיקה הזו - בתוכנה אמיתית קוראים לפונקצייה פעם אחת וזהו.
htk.fix_shortcuts(root)
_original = htk._shortcut_event


def switchable(keycode, keysym, modifiers, table=None):
    return _original(keycode, keysym, modifiers, table) if state["on"] else None


htk._shortcut_event = switchable


def show(event):
    if not (event.state & 4):
        return
    name = _original(event.keycode, event.keysym, event.state)
    did = (name or "—") if state["on"] else "— (התיקון כבוי)"
    status.config(text=htk.prepare(f"קוד המקש: {event.keycode}   ·   האות: {event.keysym}   ·   "
                                   f"מצב: {event.state}   ·   הפעולה: {did}"))


root.bind_all("<Key>", show, add="+")
entry.focus_set()
root.mainloop()
