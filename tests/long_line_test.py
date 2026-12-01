"""בדיקה: שורה עברית ארוכה (יותר מ-200 בתים) בווינדוס עם Tk 8.6.
Tk מצייר טקסט בחלקים של עד 200 בתים, וכל חלק מסודר לבד - השורה "קופצת" גם בלי עכבר.
למעלה (באפור): השורה כמו שהיא. למטה: אותה שורה אחרי wrap_lines (נשברת לפי DRAW_LIMIT_BYTES).
שימוש: python long_line_test.py <out.png>  (נכתב גם out.json)"""
import json
import os
import sys
import tkinter as tk
import tkinter.font as tkfont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tk_hebrew_fix as htk  # noqa: E402

LINES = ["למה לא ודאי: הבדיקה חלקית. K1a9 נשען על T195C! (הופיעה 151 פעמים בעץ), A16524G (הופיעה 12 פעמים בעץ). לעתים רחוקות,",
         "כל מי שבענף חולק איתך אם משותפת רק בגיל של הענף - בענף עתיק, לפני אלפי שנים. להיות בענף שיש בו יהודים לא אומר שאתה יהודי,"]
out = sys.argv[1]
root = tk.Tk()
root.geometry("1200x330+0+0")
font = ("Arial", 11)
t = tk.Text(root, wrap="none", font=font)
t.pack(fill="both", expand=True)
t.tag_configure("r", justify="right")
t.tag_configure("old", justify="right", foreground="gray45")
res = {"info": htk.info(), "limit": htk.DRAW_LIMIT_BYTES, "lines": []}
for ln in LINES:
    htk.text_insert(t, "end", ln + "\n", ("old",))
t.insert("end", "\n")
f = tkfont.Font(font=font)
for ln in LINES:
    parts = htk.wrap_lines(ln, f, 5000)
    res["lines"].append({"bytes": len(htk.prepare(ln).encode("utf-8")), "fits": htk.line_fits(ln),
                         "wrapped_bytes": [len(htk.prepare(p).encode("utf-8")) for p in parts]})
    htk.text_insert(t, "end", "\n".join(parts) + "\n", ("r",))
lbl = tk.Label(root, text=htk.prepare(LINES[1]), font=font, anchor="e", fg="gray45")
lbl.pack(fill="x")
t.config(state="disabled")


def shot():
    root.update()
    try:
        from PIL import ImageGrab
        x, y = root.winfo_rootx(), root.winfo_rooty()
        ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height())).save(out)
    except Exception as e:
        res["screenshot"] = str(e)
    with open(out[:-4] + ".json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))
    root.destroy()


root.after(800, shot)
root.mainloop()
