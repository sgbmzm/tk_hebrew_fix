"""בדיקה: שורה עברית בחלון טקסט לא נחתכת כשהעכבר עובר מעליה, יוצא ממנה (למשל אל פס הגלילה) וגוללים.
Tk מזיז לבד את הסימן "current" אל המקום שמתחת לעכבר. סימן באמצע שורה חותך אותה לשני חלקים,
ובווינדוס (Tk 8.6) כל חלק מצויר לבד - השורה "קופצת". fix_text_widget מחזיר את הסימן לתחילת השורה.
שימוש: python hover_test.py <out.png>  (נכתב גם out.json; קוד יציאה 1 אם שורה נחתכה)"""
import json
import os
import sys
import tkinter as tk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tk_hebrew_fix as htk  # noqa: E402

out = sys.argv[1]
root = tk.Tk()
root.geometry("640x260+0+0")
t = tk.Text(root, wrap="none", font=("Arial", 12))
bar = tk.Scrollbar(root, command=t.yview)
t.config(yscrollcommand=bar.set)
bar.pack(side="right", fill="y")
t.pack(fill="both", expand=True)
t.tag_configure("r", justify="right")
for i in range(40):
    htk.text_insert(t, "end", f"שורה {i}: לעתים רחוקות, למישהו מענף קרוב (K1a1a5) יש מוטציה פרטית,\n", ("r",))
t.config(state="disabled")
htk.fix_text_widget(t)
res = {"info": htk.info(), "steps": []}


def split_lines():
    n = int(t.index("end").split(".")[0])
    return [i for i in range(1, n) if len(t.dump(f"{i}.0", f"{i}.end", text=True)) > 1]


def step(name, fn):
    fn()
    root.update()
    res["steps"].append({"step": name, "current": t.index("current"), "split_lines": split_lines()})


def run():
    w = t.winfo_width()
    step("hover near right edge", lambda: t.event_generate("<Motion>", x=w - 4, y=12))
    step("leave to the scrollbar", lambda: t.event_generate("<Leave>", x=w - 1, y=12))
    step("scroll from python", lambda: t.yview_scroll(2, "units"))
    step("scroll from the scrollbar (Tcl)", lambda: root.tk.eval(f"{bar} set 0 1; {t} yview scroll 2 units"))
    step("hover in the middle", lambda: t.event_generate("<Motion>", x=w // 2, y=40))
    step("mouse wheel", lambda: t.event_generate("<MouseWheel>", x=w // 2, y=40, delta=-120))
    res["ok"] = all(not s["split_lines"] for s in res["steps"])
    try:
        from PIL import ImageGrab
        x, y = root.winfo_rootx(), root.winfo_rooty()
        ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height())).save(out)
    except Exception as e:
        res["screenshot"] = str(e)
    with open(out[:-4] + ".json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    root.destroy()
    sys.exit(0 if res["ok"] else 1)


root.after(800, run)
root.mainloop()
