"""בדיקה ידנית: האם העתקה / הדבקה / גזירה / בחירת הכל עובדות כשהמקלדת בעברית (fix_shortcuts).

להריץ בווינדוס, למשל ב-Thonny: לפתוח את הקובץ וללחוץ Run. לא צריך להתקין כלום -
הקובץ עומד בפני עצמו, ומשתמש ב-tk_hebrew_fix רק אם הוא מותקן (להצגה נכונה של העברית).

מה לעשות בחלון:
  1. להקליד טקסט בשדה ובחלון הטקסט.
  2. לעבור למקלדת עברית ולנסות Ctrl+C, Ctrl+V, Ctrl+X, Ctrl+A.
  3. לכבות את התיקון (התיבה למעלה) ולנסות שוב: בלי התיקון זה לא אמור לעבוד.
  4. לחזור למקלדת אנגלית ולבדוק שהכל עובד כרגיל, ושום פעולה לא קורית פעמיים.

השורה התחתונה מראה כל לחיצה עם Ctrl: קוד המקש, האות שהתקבלה, ומה הוחלט.
"""
import platform
import tkinter as tk

try:                       # רק להצגת העברית. בלעדיו הבדיקה עובדת בדיוק אותו דבר
    import tk_hebrew_fix as htk
    htk.install()
except ImportError:
    htk = None


def heb(text):
    return htk.prepare(text) if htk else text


# ----- הקוד שנבדק (זהה למה שיש במודול, tk_hebrew_fix.fix_shortcuts) -----
KEYCODES = {"Windows": {67: "<<Copy>>", 86: "<<Paste>>", 88: "<<Cut>>", 65: "<<SelectAll>>"},
            "Linux": {54: "<<Copy>>", 55: "<<Paste>>", 53: "<<Cut>>", 38: "<<SelectAll>>"}}
CTRL = 4
ALT = 0x20000 if platform.system() == "Windows" else 8   # בווינדוס 8 הוא NumLock, לא Alt
TABLE = KEYCODES.get(platform.system(), {})


def shortcut_event(keycode, keysym, state, table=TABLE):
    """איזו פעולה מתאימה ללחיצה הזו, או None כשאין להתערב"""
    if not (state & CTRL) or (state & ALT):
        return None
    if len(keysym) == 1 and keysym.isascii() and keysym.isalpha():
        return None                      # המקש נתן אות אנגלית: Tk מזהה את הקיצור לבד
    return table.get(keycode)


def fix_shortcuts(widget, enabled=lambda: True):
    def key(event):
        name = shortcut_event(event.keycode, event.keysym, event.state)
        if not name or not enabled():
            return None
        if not isinstance(event.widget, (tk.Entry, tk.Text, tk.Spinbox)):
            return None
        event.widget.event_generate(name)
        return "break"

    widget.bind_all("<Key>", key, add="+")
    return widget


# ----- החלון -----
root = tk.Tk()
root.title(htk.prepare_title("בדיקת קיצורי מקלדת בעברית") if htk else "Hebrew keyboard shortcuts")
root.geometry("660x430")
FONT = ("Arial", 12)

on = tk.BooleanVar(value=True)
top = tk.Frame(root, padx=12, pady=8)
top.pack(fill="x")
tk.Label(top, text=f"tk_hebrew_fix: {htk.__version__ if htk else '-'}   ·   Tk {tk.TkVersion}   ·   {platform.system()}",
         font=("Arial", 9), fg="gray30").pack(anchor="e")
tk.Checkbutton(top, text=heb("התיקון פועל"), variable=on, font=FONT).pack(anchor="e", pady=4)

tk.Label(root, text=heb("שדה הקלדה:"), font=FONT).pack(anchor="e", padx=12)
entry = tk.Entry(root, width=40, font=FONT)
entry.pack(anchor="e", padx=12, pady=(0, 8))
entry.insert(0, "שלום 123")

tk.Label(root, text=heb("חלון טקסט:"), font=FONT).pack(anchor="e", padx=12)
text = tk.Text(root, height=7, font=FONT, padx=8, pady=6)
text.pack(fill="both", expand=True, padx=12)
text.insert("end", "abc\nשורה בעברית\n")

status = tk.Label(root, text="", font=("Arial", 10), fg="navy", anchor="w")
status.pack(fill="x", padx=12, pady=8)

fix_shortcuts(root, enabled=on.get)


def show(event):
    if event.state & CTRL:
        did = shortcut_event(event.keycode, event.keysym, event.state) or "-"
        status.config(text=f"keycode {event.keycode}  ·  keysym {event.keysym}  ·  state {event.state}  ·  "
                           f"{did}{'' if on.get() else '  (OFF)'}")


root.bind_all("<Key>", show, add="+")
entry.focus_set()
root.mainloop()
