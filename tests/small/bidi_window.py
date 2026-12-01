"""חלון בדיקה קטן: אותן שורות (עברית, אנגלית, מעורב) בשיטת הכנה אחת, בתווית ובחלון טקסט.

שימוש:  python bidi_window.py <method> <out.png>
השיטות מוגדרות ב-METHODS למטה. הסקריפט מצלם את החלון ויוצא.
"""
import json
import os
import platform
import subprocess
import sys
import tkinter as tk
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cases import CASES  # noqa: E402
import big_reverse  # noqa: E402
import rtl_text  # noqa: E402

RLM, RLE, PDF, RLI, PDI = "‏", "‫", "‬", "⁧", "⁩"


def has_heb(s):
    return any("֐" <= c <= "׿" for c in s)


def nikud_fix(v):
    """אחרי היפוך, סימני ניקוד באים לפני האות שלהם. מחזיר אותם אחריה."""
    out, marks = [], []
    for c in v:
        if unicodedata.category(c) == "Mn":
            marks.append(c)
        else:
            out.append(c)
            out.extend(marks)
            marks = []
    out.extend(marks)
    return "".join(out)


def pybidi(s):
    from bidi import get_display
    return get_display(s)


METHODS = {
    "none": lambda s: s,
    "big_reverse": big_reverse.reverse,
    "rtl_visual": lambda s: rtl_text.visual(s) if has_heb(s) else s,
    "rtl_visual_nikud": lambda s: nikud_fix(rtl_text.visual(s)) if has_heb(s) else s,
    "pybidi": pybidi,
    "rle": lambda s: RLE + s + PDF if has_heb(s) else s,
    "rli": lambda s: RLI + s + PDI if has_heb(s) else s,
    "rlm": lambda s: RLM + s if has_heb(s) else s,
    "rtl_win91": lambda s: rtl_text.tk_windows_line(s) if has_heb(s) else s,
}


def main():
    method, out = sys.argv[1], sys.argv[2]
    f = METHODS[method]
    lines = [f(s) for s in CASES]

    root = tk.Tk()
    root.geometry("+0+0")
    font = ("Arial", 13) if platform.system() == "Windows" else ("DejaVu Sans", 13)
    title = f"{method} | Tk {root.tk.call('info', 'patchlevel')} | {platform.system()} {platform.machine()}"
    root.title(title)
    tk.Label(root, text=title, font=("Courier", 11, "bold"), fg="blue").grid(row=0, column=0, columnspan=2)
    tk.Label(root, text="Text widget", fg="gray").grid(row=1, column=0)
    tk.Label(root, text="Labels", fg="gray").grid(row=1, column=1)

    txt = tk.Text(root, width=38, height=len(lines), font=font, wrap="none", bd=1, relief="solid")
    txt.tag_configure("r", justify="right")
    txt.insert("1.0", "\n".join(lines), "r")
    txt.grid(row=2, column=0, sticky="n", padx=6, pady=4)

    fr = tk.Frame(root, bd=1, relief="solid")
    fr.grid(row=2, column=1, sticky="n", padx=6, pady=4)
    for i, s in enumerate(lines):
        tk.Label(fr, text=s, font=font, anchor="e", width=34).grid(row=i, column=0, sticky="e")

    def shoot():
        root.update()
        x, y = root.winfo_rootx(), root.winfo_rooty()
        w, h = root.winfo_width(), root.winfo_height()
        if platform.system() == "Windows":
            from PIL import ImageGrab
            ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(out)
        else:
            subprocess.run(["import", "-window", "root", "-crop", f"{w}x{h}+{x}+{y}", out], check=True)
        info = {"method": method, "tk": root.tk.call("info", "patchlevel"),
                "system": platform.system(), "machine": platform.machine(),
                "python": platform.python_version()}
        with open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8") as fh:
            json.dump(info, fh, ensure_ascii=False)
        root.destroy()

    root.after(1500, shoot)
    root.mainloop()


if __name__ == "__main__":
    main()
