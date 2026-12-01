"""סבב 3 - "קפיצת" הטקסט בלחיצה ובבחירה, ותו כיוון בתחילת שדה הקלדה.

שימוש:  python round3.py <text>,<sel>,<entry> <out_prefix>
  text : none | rle | rtl_visual   - איך מכינים את השורות בחלון הטקסט
  sel  : default | lines | lines2 (גם כתיבה מחדש של השורות)          - בחירה רגילה של Tk, או בחירה של שורות שלמות בלבד
  entry: none | rlm | rle          - תו כיוון בתחילת שדה ההקלדה
מצלם 4 מצבים: התחלה, אחרי לחיצה באמצע שורה 2, אחרי גרירה חלקית בשורה 2, אחרי לחיצה בשורה 3.
"""
import json
import os
import platform
import subprocess
import sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl_text  # noqa: E402

RLM, RLE, PDF = "‏", "‫", "‬"
LINES = ["זריחה: 04:54:11", "מיקום ה-SNP (ברצף) 12:30", "שלום world 2026"]
TYPED = "שלום 12:30 world (בדיקה)"


def has_heb(s):
    return any("֐" <= c <= "׿" for c in s)


T = {"none": lambda s: s,
     "rle": lambda s: RLE + s + PDF if has_heb(s) else s,
     "rtl_visual": lambda s: rtl_text.visual(s) if has_heb(s) else s}
PREFIX = {"none": "", "rlm": RLM, "rle": RLE}


def refresh_lines(t):
    """כותב מחדש כל שורה (אותו טקסט ואותם תגים), כדי לאחד את החלקים שנחתכו בה."""
    last = int(t.index("end-1c").split(".")[0])
    for n in range(1, last + 1):
        content = t.get(f"{n}.0", f"{n}.end")
        tags = tuple(x for x in t.tag_names(f"{n}.0") if x != "sel")
        t.delete(f"{n}.0", f"{n}.end")
        t.insert(f"{n}.0", content, tags)


def whole_lines_selection(t, refresh=False):
    """בחירה של שורות שלמות בלבד, וסמן ההקלדה תמיד בתחילת שורה.
    כך השורה לא נחתכת לחלקים, ולכן לא 'קופצת'. refresh: גם כותב מחדש את השורות."""
    def line_at(e):
        return int(t.index(f"@{e.x},{e.y}").split(".")[0])

    def press(e):
        t._anchor = line_at(e)
        t.tag_remove("sel", "1.0", "end")
        if refresh:
            refresh_lines(t)
        t.mark_set("insert", f"{t._anchor}.0")
        t.focus_set()
        return "break"

    def motion(e):
        a, b = sorted((t._anchor, line_at(e)))
        t.tag_remove("sel", "1.0", "end")
        if refresh:
            refresh_lines(t)
        t.tag_add("sel", f"{a}.0", f"{b}.end")
        return "break"

    def double(e):
        n = line_at(e)
        t.tag_remove("sel", "1.0", "end")
        t.tag_add("sel", f"{n}.0", f"{n}.end")
        return "break"

    for seq, fn in (("<Button-1>", press), ("<B1-Motion>", motion),
                    ("<Double-1>", double), ("<Triple-1>", double)):
        t.bind(seq, fn)


def main():
    tname, sel, ename = sys.argv[1].split(",")
    prefix = sys.argv[2]
    f = T[tname]
    res = {"mode": sys.argv[1], "system": platform.system(), "machine": platform.machine()}
    root = tk.Tk()
    root.geometry("+0+0")
    res["tk"] = root.tk.call("info", "patchlevel")
    font = ("Arial", 14) if platform.system() == "Windows" else ("DejaVu Sans", 14)
    tk.Label(root, text=f"{sys.argv[1]} | Tk {res['tk']} | {platform.system()}",
             font=("Courier", 10, "bold"), fg="blue").pack()
    t = tk.Text(root, width=30, height=3, font=font, wrap="none", bd=1, relief="solid")
    t.tag_configure("r", justify="right")
    t.insert("1.0", "\n".join(f(s) for s in LINES), "r")
    t.pack(padx=6, pady=3)
    if sel in ("lines", "lines2"):
        whole_lines_selection(t, refresh=(sel == "lines2"))
    ent = tk.Entry(root, width=30, font=font, justify="right")
    ent.pack(padx=6, pady=3)
    state = {"n": 0}

    def shot():
        root.update()
        x, y = root.winfo_rootx(), root.winfo_rooty()
        w, h = root.winfo_width(), root.winfo_height()
        out = f"{prefix}_s{state['n']}.png"
        if platform.system() == "Windows":
            from PIL import ImageGrab
            ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(out)
        else:
            subprocess.run(["import", "-window", "root", "-crop", f"{w}x{h}+{x}+{y}", out], check=True)
        state["n"] += 1

    def geom(n):
        x, y, wd, h, _ = t.dlineinfo(f"{n}.0")
        return x, y + h // 2, wd

    def run():
        shot()                                          # s0: התחלה
        x, y, wd = geom(2)
        t.event_generate("<ButtonPress-1>", x=x + wd // 2, y=y, time=1000)
        t.event_generate("<ButtonRelease-1>", x=x + wd // 2, y=y, time=1010)
        root.update()
        res["insert_after_click"] = t.index("insert")
        shot()                                          # s1: אחרי לחיצה באמצע שורה 2
        t.event_generate("<ButtonPress-1>", x=x + wd - 4, y=y, time=3000)
        t.event_generate("<B1-Motion>", x=x + wd // 2, y=y, state=0x100)
        t.event_generate("<ButtonRelease-1>", x=x + wd // 2, y=y, time=3300, state=0x100)
        root.update()
        try:
            res["selected"] = t.get("sel.first", "sel.last")
        except tk.TclError:
            res["selected"] = ""
        shot()                                          # s2: אחרי גרירה בשורה 2
        x3, y3, wd3 = geom(3)
        t.event_generate("<ButtonPress-1>", x=x3 + wd3 - 4, y=y3, time=6000)
        t.event_generate("<ButtonRelease-1>", x=x3 + wd3 - 4, y=y3, time=6010)
        root.update()
        # הקלדה בשדה, אחרי תו הכיוון (אם יש)
        ent.insert(0, PREFIX[ename])
        ent.focus_set()
        ent.icursor("end")
        for ch in TYPED:
            ent.insert("insert", ch)
            root.update()
        res["entry_raw"] = ent.get()
        res["line2_pieces"] = [v for k, v, i in t.dump("2.0", "2.end", text=True)]
        shot()                                          # s3: אחרי לחיצה בשורה 3 + ההקלדה
        with open(prefix + ".json", "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
        root.destroy()

    root.after(1200, run)
    root.mainloop()


if __name__ == "__main__":
    main()
