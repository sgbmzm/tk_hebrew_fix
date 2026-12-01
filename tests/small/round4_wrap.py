"""סבב 4א - Tk 8.6 עם rtl_text: שבירת שורות ארוכות, והעתקה שמחזירה את השורה המקורית.

שלושה חלונות טקסט צרים עם אותה פסקה ארוכה:
  1. סידור מראש של כל הפסקה + wrap="word" (Tk שובר לבד)
  2. שבירה ידנית לפי רוחב החלון, ואז סידור מראש של כל שורה בנפרד
  3. כמו 2, ובנוסף העתקה שמחזירה את השורות המקוריות (בחירת שורות שלמות)
שימוש:  python round4_wrap.py <out.png>
"""
import json
import os
import platform
import subprocess
import sys
import tkinter as tk
import tkinter.font as tkfont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl_text  # noqa: E402

PARA = "השקיעה היום בשעה 16:39:12 והזריחה מחר בשעה 06:21:05 (לפי שעון ישראל), וגובה המקום 750 מטר מעל פני הים."
WIDTH_CH = 22


def wrap_logical(text, font, width_px):
    """שבירה של טקסט לוגי (בסדר הכתיבה) לשורות לפי רוחב בפיקסלים, במילים שלמות."""
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if cur and font.measure(test) > width_px:
            lines.append(cur)
            cur = word
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def main():
    out = sys.argv[1]
    res = {"tk": None}
    root = tk.Tk()
    root.geometry("+0+0")
    res["tk"] = root.tk.call("info", "patchlevel")
    fnt = tkfont.Font(family="DejaVu Sans", size=13)
    tk.Label(root, text=f"round4 wrap/copy | Tk {res['tk']} | {platform.machine()}",
             font=("Courier", 10, "bold"), fg="blue").grid(row=0, column=0, columnspan=3)
    titles = ["1: visual + wrap=word", "2: manual wrap, then visual", "3: like 2 + copy original"]
    texts = []
    for i, ttl in enumerate(titles):
        tk.Label(root, text=ttl, fg="gray").grid(row=1, column=i)
        t = tk.Text(root, width=WIDTH_CH, height=6, font=fnt, wrap="word" if i == 0 else "none",
                    bd=1, relief="solid")
        t.tag_configure("r", justify="right")
        t.grid(row=2, column=i, padx=5, pady=4, sticky="n")
        texts.append(t)
    root.update()
    width_px = texts[1].winfo_width() - 16

    texts[0].insert("1.0", rtl_text.visual(PARA), "r")
    logical = wrap_logical(PARA, fnt, width_px)
    for t in texts[1:]:
        t.insert("1.0", "\n".join(rtl_text.visual(x) for x in logical), "r")
    res["logical_lines"] = logical

    # 3: בחירת שורות שלמות, וההעתקה מחזירה את השורות המקוריות
    t3 = texts[2]
    t3._orig = logical

    def line_at(e):
        return int(t3.index(f"@{e.x},{e.y}").split(".")[0])

    def press(e):
        t3._a = line_at(e)
        t3.tag_remove("sel", "1.0", "end")
        return "break"

    def motion(e):
        a, b = sorted((t3._a, line_at(e)))
        t3.tag_remove("sel", "1.0", "end")
        t3.tag_add("sel", f"{a}.0", f"{b}.end")
        return "break"

    def copy(e=None):
        try:
            a = int(t3.index("sel.first").split(".")[0])
            b = int(t3.index("sel.last").split(".")[0])
        except tk.TclError:
            return "break"
        root.clipboard_clear()
        root.clipboard_append("\n".join(t3._orig[a - 1:b]))
        return "break"

    t3.bind("<Button-1>", press)
    t3.bind("<B1-Motion>", motion)
    t3.bind("<<Copy>>", copy)

    def run():
        for idx, t in ((1, texts[1]), (2, t3)):
            x, y, wd, h, _ = t.dlineinfo("1.0")
            x2, y2, wd2, h2, _ = t.dlineinfo("2.0")
            t.event_generate("<ButtonPress-1>", x=x + wd - 3, y=y + h // 2, time=1000 * idx)
            t.event_generate("<B1-Motion>", x=x2 + 3, y=y2 + h2 // 2, state=0x100)
            t.event_generate("<ButtonRelease-1>", x=x2 + 3, y=y2 + h2 // 2, time=1000 * idx + 300, state=0x100)
            root.update()
            t.event_generate("<<Copy>>")
            root.update()
            try:
                res[f"copy_{idx + 1}"] = root.clipboard_get()
            except tk.TclError:
                res[f"copy_{idx + 1}"] = None
        root.update()
        x, y = root.winfo_rootx(), root.winfo_rooty()
        w, h = root.winfo_width(), root.winfo_height()
        subprocess.run(["import", "-window", "root", "-crop", f"{w}x{h}+{x}+{y}", out], check=True)
        with open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
        root.destroy()

    root.after(1000, run)
    root.mainloop()


if __name__ == "__main__":
    main()
