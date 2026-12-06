"""בדיקה של fix_entry_visual (0.7.0): שדה הקלדה עברי בלינוקס עם Tk 8.6 (מצב visual).
  בודק: מה שהתוכנה קוראת מהמשתנה (סדר ההקלדה), מה שמוצג בשדה, ומקום הסמן -
  בהקלדה, מחיקה, חיצים, Home/End, הדבקה, ניקוי מהקוד, מספרים, סוגריים ואנגלית.
  בצילום: משמאל Entry רגיל (העברית הפוכה ב-Tk 8.6), מימין fix_entry_visual.
  בשאר המצבים: בודק רק שהמשתנה מחובר לשדה ומחזיר את מה שהוקלד (בלי שינוי התנהגות).
שימוש: python entry_visual_test.py <out.png>"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tkinter as tk  # noqa: E402
import tk_hebrew_fix as htk  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "entry_visual.png"
root = tk.Tk()
root.geometry("560x330+0+0")
res = {"mode": htk.MODE, "version": htk.__version__, "checks": []}
fails = 0


class Ev:
    def __init__(self, keysym="", char="", state=0):
        self.keysym, self.char, self.state = keysym, char, state


if htk.MODE != "visual":
    e = tk.Entry(root)
    e.pack()
    var = htk.fix_entry_visual(e)
    e.insert(0, "שלום 12")
    ok = var.get() == "שלום 12"
    res["checks"].append({"name": "not visual: variable is the entry's textvariable", "ok": ok})
    fails += not ok
else:
    e = tk.Entry(root, width=40)
    e.pack()
    var = htk.fix_entry_visual(e)
    root.update()

    def type_(text):
        for ch in text:
            e._htk_key(Ev("x", ch))

    def key(name, state=0):
        e._htk_key(Ev(name, "", state))

    def check(label, logical, shown, cursor):
        global fails
        got = [var.get(), e.get(), e.index("insert")]
        ok = got == [logical, shown, cursor]
        fails += not ok
        res["checks"].append({"name": label, "ok": ok, "got": got, "expected": [logical, shown, cursor]})

    type_("ירושלים")
    check("hebrew typing", "ירושלים", "םילשורי", 0)
    key("BackSpace")
    check("backspace", "ירושלי", "ילשורי", 0)
    type_("ם 2")
    check("hebrew + number (cursor right of the digit)", "ירושלים 2", "2 םילשורי", 1)
    key("Home")
    check("home", "ירושלים 2", "2 םילשורי", 9)
    key("Left")
    check("left arrow from the start", "ירושלים 2", "2 םילשורי", 8)
    type_("ב")
    check("typing in the middle", "יברושלים 2", "2 םילשורבי", 8)
    key("End")
    key("BackSpace")
    key("BackSpace")
    type_(" (תל אביב)")
    check("brackets", "יברושלים (תל אביב)", "(ביבא לת) םילשורבי", 0)
    var.set("")
    root.update()
    check("cleared by the program", "", "", 0)
    type_("abc")
    check("english only (unchanged)", "abc", "abc", 3)
    var.set("")
    root.clipboard_clear()
    root.clipboard_append("בית שמש")
    key("v", state=0x4)
    check("paste", "בית שמש", "שמש תיב", 0)
    key("Delete")
    check("delete at the end (nothing to delete)", "בית שמש", "שמש תיב", 0)
    key("Home")
    key("Delete")
    check("delete at the start", "ית שמש", "שמש תי", 6)
    e.pack_forget()

    # צילום: לפני (Entry רגיל) ואחרי (fix_entry_visual)
    rows = ["ירושלים", "בית שמש 2", "ירושלים (תל אביב)", "Tel Aviv תל אביב"]
    frame = tk.Frame(root)
    frame.pack(pady=10)
    tk.Label(frame, text="Entry").grid(row=0, column=0)
    tk.Label(frame, text="fix_entry_visual").grid(row=0, column=1)
    for i, txt in enumerate(rows, 1):
        a = tk.Entry(frame, width=20, font=("DejaVu Sans", 15), justify="center")
        a.grid(row=i, column=0, padx=6, pady=6)
        a.insert(0, txt)
        b = tk.Entry(frame, width=20, font=("DejaVu Sans", 15), justify="center")
        b.grid(row=i, column=1, padx=6, pady=6)
        v = htk.fix_entry_visual(b)
        for ch in txt:
            b._htk_key(Ev("x", ch))
        ok = v.get() == txt
        fails += not ok
        res["checks"].append({"name": f"screenshot row {i}: variable keeps typing order", "ok": ok})

root.update()
root.after(300)
root.update()
if sys.platform != "win32":
    os.system(f"import -window root {out}")
root.destroy()

res["fails"] = fails
with open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=True, indent=1)
print(json.dumps({k: res[k] for k in ("mode", "version", "fails")}, ensure_ascii=True))
for c in res["checks"]:
    if not c["ok"]:
        print("FAIL", json.dumps(c, ensure_ascii=False))
sys.exit(1 if fails else 0)
