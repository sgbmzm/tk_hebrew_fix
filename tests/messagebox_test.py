"""בדיקת הודעות בווינדוס: tkinter.messagebox הרגיל (עם prepare_dialog) מול htk.askyesno / htk.showinfo.
מצלם כל חלון הודעה, סוגר אותו, ושומר את סגנונות החלון (האם הוא מימין לשמאל).
שימוש:  python messagebox_test.py <out_dir>
"""
import ctypes
import json
import os
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tk_hebrew_fix as htk  # noqa: E402
from PIL import ImageGrab  # noqa: E402

TITLE = "פרמטרים מתקדמים"
MSG = ("לא כדאי לשנות את הפרמטרים האלה אם אינך בטוח במה שאתה עושה.\n"
       "ערכי ברירת המחדל מתאימים לרוב המקרים (Primer1, SNP 501).\n\n"
       "לאפשר בכל זאת לשנות אותם?")
INFO = "הקובץ נשמר ב-C:\\Temp\\primer1.txt (גרסה 1.2)."

user32 = ctypes.windll.user32
user32.FindWindowW.restype = ctypes.c_void_p
out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)
res = {"info": htk.info(), "log": []}


def log(msg):
    res["log"].append(f"{time.time() - T0:.1f} {msg}")
    with open(os.path.join(out_dir, "messagebox.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=True, indent=1)


T0 = time.time()


def watchdog():
    time.sleep(90)
    log("WATCHDOG: timeout")
    os._exit(2)


threading.Thread(target=watchdog, daemon=True).start()


class RECT(ctypes.Structure):
    _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long), ("r", ctypes.c_long), ("b", ctypes.c_long)]


def find_dialog():
    """חלון הודעה (#32770) גלוי של התהליך הזה."""
    found = []
    pid = os.getpid()
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(hwnd, _):
        p = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(ctypes.c_void_p(hwnd), ctypes.byref(p))
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(ctypes.c_void_p(hwnd), cls, 64)
        if p.value == pid and cls.value == "#32770" and user32.IsWindowVisible(ctypes.c_void_p(hwnd)):
            found.append(hwnd)
        return True
    user32.EnumWindows(proto(cb), 0)
    return found[0] if found else None


def shoot_and_close(name, titles, button_id):
    """בתהליכון: מחכה שהחלון יופיע, מצלם, שומר סגנונות ולוחץ על כפתור (WM_COMMAND)."""
    def run():
        hwnd = None
        for _ in range(100):
            hwnd = find_dialog()
            if hwnd:
                break
            time.sleep(0.1)
        log(f"{name}: hwnd={hwnd}")
        if not hwnd:
            res[name] = {"found": False}
            return
        time.sleep(0.8)
        r = RECT()
        user32.GetWindowRect(ctypes.c_void_p(hwnd), ctypes.byref(r))
        ImageGrab.grab((r.l, r.t, r.r, r.b)).save(os.path.join(out_dir, name + ".png"))
        buf = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(ctypes.c_void_p(hwnd), buf, 256)
        ex = user32.GetWindowLongW(ctypes.c_void_p(hwnd), -20)
        res[name] = {"found": True, "title": buf.value, "exstyle": hex(ex & 0xFFFFFFFF),
                     "layout_rtl": bool(ex & 0x400000), "rtl_reading": bool(ex & 0x2000),
                     "right": bool(ex & 0x1000)}
        log(f"{name}: shot {res[name]}")
        if button_id == 1:      # הודעה עם כפתור "אישור" בלבד נסגרת ב-WM_CLOSE
            user32.PostMessageW(ctypes.c_void_p(hwnd), 0x0010, 0, 0)
        else:
            user32.PostMessageW(ctypes.c_void_p(hwnd), 0x0111, button_id, 0)   # WM_COMMAND
        log(f"{name}: posted")
    threading.Thread(target=run, daemon=True).start()


def main():
    root = tk.Tk()
    root.geometry("500x200+100+100")
    tk.Label(root, text=htk.prepare("חלון ראשי"), font=("Arial", 16)).pack(expand=True)
    root.update()
    log("root up")

    shoot_and_close("old_askyesno", [htk.prepare_title(TITLE), TITLE], 7)          # IDNO
    res["old_askyesno_result"] = messagebox.askyesno(htk.prepare_title(TITLE), htk.prepare_dialog(MSG),
                                                     icon="warning", default="no")
    shoot_and_close("new_askyesno", [TITLE], 7)
    res["new_askyesno_result"] = htk.askyesno(TITLE, MSG, icon="warning", default="no")
    shoot_and_close("new_askyesno_yes", [TITLE], 6)                                  # IDYES
    res["new_askyesno_yes_result"] = htk.askyesno(TITLE, MSG, icon="warning", default="no")
    shoot_and_close("new_showinfo", ["נשמר"], 1)                                     # IDOK
    res["new_showinfo_result"] = htk.showinfo("נשמר", INFO)
    shoot_and_close("new_english", ["Saved"], 1)
    res["new_english_result"] = htk.showinfo("Saved", "English text stays as before.")
    root.destroy()

    ok = (res["new_askyesno_result"] is False and res["new_askyesno_yes_result"] is True
          and res["new_showinfo_result"] == "ok" and res.get("new_askyesno", {}).get("found"))
    res["ok"] = bool(ok)
    with open(os.path.join(out_dir, "messagebox.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=True, indent=1)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
