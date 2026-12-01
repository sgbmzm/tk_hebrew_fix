"""סבב 2 - חלון קטן אחד, שלושה חלקים:
 א. בחירה והעתקה בעכבר (לחיצה כפולה על מילה, גרירה חלקית, גרירה של כל השורה, העתקה).
 ב. הקלדה בשדה (Entry) ובחלון טקסט, תו אחר תו, כמו משתמש.
 ג. מירכוז בחלון טקסט (שורות שנכנסו לפני הצגת החלון ואחריה).

שימוש:  python round2.py <mode> <out.png>    (וגם נכתב out.json עם המדידות)
"""
import json
import os
import platform
import subprocess
import sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import big_reverse  # noqa: E402
import rtl_text  # noqa: E402

RLM, RLE, PDF = "‏", "‫", "‬"


def has_heb(s):
    return any("֐" <= c <= "׿" for c in s)


T = {
    "none": lambda s: s,
    "big_reverse": big_reverse.reverse,
    "rtl_visual": lambda s: rtl_text.visual(s) if has_heb(s) else s,
    "rle": lambda s: RLE + s + PDF if has_heb(s) else s,
    "rlm": lambda s: RLM + s if has_heb(s) else s,
    "rtl_win91": lambda s: rtl_text.tk_windows_line(s) if has_heb(s) else s,
}
# mode -> (הכנת טקסט, תיקון מירכוז)
MODES = {
    "none": ("none", None),
    "lower": ("none", "lower"),     # tag_lower על התג האוטומטי של Tk 9.1
    "rlm": ("rlm", None),
    "big_reverse": ("big_reverse", None),
    "rtl_visual": ("rtl_visual", None),
    "rle": ("rle", None),
    "rtl_win91": ("rtl_win91", None),
}

SEL_LINES = ["זריחה: 04:54:11", "מיקום ה-SNP (ברצף)", "שלום world"]
TYPED = "שלום 12:30 world (בדיקה)"
CENTER_BEFORE = ["ראש השנה: שבת", "1 ראש השנה: שבת", "חנוכה (נר א׳): שבת", "Rosh Hashana: Shabbat"]
CENTER_AFTER = ["ראש השנה: שבת", "זריחה: 04:54:11"]


def main():
    mode, out = sys.argv[1], sys.argv[2]
    tname, center_fix = MODES[mode]
    f = T[tname]
    res = {"mode": mode, "system": platform.system(), "machine": platform.machine(),
           "python": platform.python_version()}

    root = tk.Tk()
    root.geometry("+0+0")
    res["tk"] = root.tk.call("info", "patchlevel")
    font = ("Arial", 13) if platform.system() == "Windows" else ("DejaVu Sans", 13)
    tk.Label(root, text=f"round2 {mode} | Tk {res['tk']} | {platform.system()} {platform.machine()}",
             font=("Courier", 11, "bold"), fg="blue").pack()

    # א. בחירה
    tk.Label(root, text="A: selection (last: partial drag on line 2)", fg="gray").pack()
    sel_t = tk.Text(root, width=36, height=3, font=font, wrap="none", bd=1, relief="solid")
    sel_t.tag_configure("r", justify="right")
    sel_t.insert("1.0", "\n".join(f(s) for s in SEL_LINES), "r")
    sel_t.pack(padx=6, pady=2)

    # ב. הקלדה
    tk.Label(root, text="B: typing (Entry justify=right, then Text)", fg="gray").pack()
    ent = tk.Entry(root, width=36, font=font, justify="right")
    ent.pack(padx=6, pady=2)
    typ_t = tk.Text(root, width=36, height=1, font=font, wrap="none", bd=1, relief="solid")
    typ_t.tag_configure("r", justify="right")
    typ_t.pack(padx=6, pady=2)

    # ג. מירכוז
    tk.Label(root, text="C: centered text (4 lines before map, 2 after)", fg="gray").pack()
    cen_t = tk.Text(root, width=36, height=6, font=font, wrap="none", bd=1, relief="solid")
    if center_fix == "lower":
        # יוצרים מראש את התג של Tk ומורידים אותו לתחתית, כך שתג המירכוז שלנו גובר
        cen_t.tag_configure("tk_rtl_right", justify="right")
        cen_t.tag_lower("tk_rtl_right")
    cen_t.tag_configure("c", justify="center")
    cen_t.insert("1.0", "\n".join(f(s) for s in CENTER_BEFORE) + "\n", "c")
    cen_t.pack(padx=6, pady=4)

    def line_geom(w, n):
        x, y, wd, h, _ = w.dlineinfo(f"{n}.0")
        return x, y + h // 2, wd

    def click(w, x, y, t):
        w.event_generate("<ButtonPress-1>", x=x, y=y, time=t)
        w.event_generate("<ButtonRelease-1>", x=x, y=y, time=t + 1)

    def drag(w, x1, x2, y):
        w.event_generate("<ButtonPress-1>", x=x1, y=y, time=1000)
        w.event_generate("<B1-Motion>", x=(x1 + x2) // 2, y=y, state=0x100)
        w.event_generate("<B1-Motion>", x=x2, y=y, state=0x100)
        w.event_generate("<ButtonRelease-1>", x=x2, y=y, time=1300, state=0x100)
        root.update()

    def sel_text(w):
        try:
            return w.get("sel.first", "sel.last")
        except tk.TclError:
            return ""

    def step1():
        cen_t.insert("end", "\n".join(f(s) for s in CENTER_AFTER), "c")
        root.update()
        # --- בחירה ---
        sel = []
        t0 = 5000
        for n, orig in enumerate(SEL_LINES, 1):
            x, y, wd = line_geom(sel_t, n)
            right, left, mid = x + wd - 4, x + 3, x + wd // 2
            r = {"line": orig, "stored": sel_t.get(f"{n}.0", f"{n}.end")}
            t0 += 2000
            click(sel_t, right, y, t0)
            click(sel_t, right, y, t0 + 50)           # לחיצה כפולה על המילה הימנית
            root.update()
            r["double_click_right_word"] = sel_text(sel_t)
            drag(sel_t, right, left, y)                # כל השורה
            sel_t.event_generate("<<Copy>>")
            root.update()
            try:
                r["copy_full_line"] = root.clipboard_get()
            except tk.TclError:
                r["copy_full_line"] = None
            drag(sel_t, right, mid, y)                 # חצי ימני
            r["drag_right_half"] = sel_text(sel_t)
            sel.append(r)
        res["selection"] = sel
        # --- הקלדה ---
        ent.focus_set()
        for ch in TYPED:
            ent.insert("insert", ch)
            root.update()
        typ_t.focus_set()
        for ch in TYPED:
            typ_t.insert("insert", ch, "r")
            root.update()
        res["typed_entry"] = ent.get()
        res["typed_text"] = typ_t.get("1.0", "end-1c")
        # --- מירכוז ---
        names = cen_t.tag_names()
        res["center_auto_tag"] = "tk_rtl_right" in names
        res["center_auto_tag_ranges"] = [str(i) for i in cen_t.tag_ranges("tk_rtl_right")] if "tk_rtl_right" in names else []
        res["center_tag_order"] = list(names)
        # החצי הימני של שורה 2 נשאר מסומן לצילום
        x, y, wd = line_geom(sel_t, 2)
        drag(sel_t, x + wd - 4, x + wd // 2, y)
        root.after(400, shoot)

    def shoot():
        root.update()
        x, y = root.winfo_rootx(), root.winfo_rooty()
        w, h = root.winfo_width(), root.winfo_height()
        if platform.system() == "Windows":
            from PIL import ImageGrab
            ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(out)
        else:
            subprocess.run(["import", "-window", "root", "-crop", f"{w}x{h}+{x}+{y}", out], check=True)
        with open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
        root.destroy()

    root.after(1200, step1)
    root.mainloop()


if __name__ == "__main__":
    main()
