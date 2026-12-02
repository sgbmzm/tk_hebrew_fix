"""בדיקה של checkbutton ו-text_fill (0.6.0): צילום, ובדיקות בקוד.
  checkbutton: בעברית התיבה מימין לטקסט, באנגלית משמאל; לחיצה על הטקסט משנה את המשתנה ומפעילה command.
  text_fill: השורות נשברות לפי רוחב החלון ונשברות מחדש כשהוא משתנה; כל שורה מתאימה לציור (line_fits);
             ההעתקה מחזירה את השורות המקוריות.
שימוש: python rtl_widgets_test.py <out.png>"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tkinter as tk  # noqa: E402
import tk_hebrew_fix as htk  # noqa: E402

out = sys.argv[1]
root = tk.Tk()
root.geometry("760x520+0+0")
res = {"mode": htk.MODE, "version": htk.__version__}
calls = []
v_he, v_en = tk.BooleanVar(), tk.BooleanVar()
cb_he = htk.checkbutton(root, "הצג פרמטרים מתקדמים (לא מומלץ אם אין סיבה מיוחדת)", v_he,
                        command=lambda: calls.append("he"), fg="darkred")
cb_he.pack(anchor="e", padx=10, pady=5)
cb_en = htk.checkbutton(root, "Show the advanced parameters", v_en, command=lambda: calls.append("en"))
cb_en.pack(anchor="w", padx=10, pady=5)
t = tk.Text(root, height=14, font=("Arial", 12), padx=8)
t.pack(fill="both", expand=True, padx=10, pady=10)
t.tag_configure("p", justify="right")
t.tag_configure("h", justify="right", font=("Arial", 14, "bold"))
htk.fix_text_widget(t)
para = ("זה טקסט עברי ארוך עם אנגלית (Primer1, SNP 501) ומספרים 1,000 שצריך להישבר לשורות לפי הרוחב של החלון, "
        "ולהישבר מחדש כשמשנים את הגודל, בלי שאף שורה תהיה ארוכה מ-200 בתים בווינדוס. ") * 3
htk.text_fill(t, [("כותרת לדוגמה", "h"), (para, "p"), ("", "p"), ("English line stays as it is.", None)])
for _ in range(30):
    root.update(); time.sleep(0.03)
for _ in range(5):
    root.update()


def lines():
    return [t.get(f"{i}.0", f"{i}.end") for i in range(1, int(t.index("end-1c").split(".")[0]) + 1)]


res["lines_wide"] = len(lines())
x_cb, x_lbl = cb_he.checkbutton.winfo_x(), cb_he.label.winfo_x()
res["he_box_right_of_text"] = x_cb > x_lbl
res["en_box_left_of_text"] = cb_en.checkbutton.winfo_x() < cb_en.label.winfo_x()
cb_he.label.event_generate("<Button-1>")
cb_en.label.event_generate("<Button-1>")
root.update()
res["click_label_he"] = bool(v_he.get()) and "he" in calls
res["click_label_en"] = bool(v_en.get()) and "en" in calls
res["all_fit"] = all(htk.line_fits(htk.clean(x)) for x in lines())
res["brackets_not_split"] = all(htk.clean(x).count("(") == htk.clean(x).count(")") for x in lines())
t.tag_add("sel", "2.0", "4.end")
copied = t.event_generate("<<Copy>>") or root.clipboard_get()
res["copy_has_no_marks"] = htk.clean(copied) == copied
if os.environ.get("CI") or True:
    try:
        from PIL import ImageGrab
        ImageGrab.grab((root.winfo_rootx(), root.winfo_rooty(),
                        root.winfo_rootx() + root.winfo_width(), root.winfo_rooty() + root.winfo_height())).save(out)
    except Exception as e:
        os.system(f"import -window root {out}") if sys.platform != "win32" else None
        res["shot"] = str(e)[:80]
t.tag_remove("sel", "1.0", "end")
root.geometry("520x520")
for _ in range(40):
    root.update(); time.sleep(0.03)
res["lines_narrow"] = len(lines())
res["rewraps_on_resize"] = res["lines_narrow"] > res["lines_wide"]
ok = all(res[k] for k in ("he_box_right_of_text", "en_box_left_of_text", "click_label_he", "click_label_en",
                          "all_fit", "brackets_not_split", "copy_has_no_marks", "rewraps_on_resize"))
res["ok"] = ok
with open(os.path.splitext(out)[0] + ".json", "w") as f:
    json.dump(res, f, ensure_ascii=True, indent=1)
print(json.dumps(res, ensure_ascii=True))
root.destroy()
sys.exit(0 if ok else 1)
