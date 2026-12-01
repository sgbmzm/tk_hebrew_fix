"""תוכנת דוגמה קטנה: איך משתמשים ב-tk_hebrew_fix בתוכנה אמיתית. נארזת ונבדקת ב-.github/workflows/package_example.yml."""
import tkinter as tk

import tk_hebrew_fix as htk

print(htk.info())                                        # מה זוהה (מופיע בטרמינל)

LINES = ["זריחה: 04:54:11", "תאריך: 30/11/2026", "מיקום ה-SNP (ברצף) 12:30", "שלום world 2026"]

root = tk.Tk()
root.title(htk.prepare_title("דוגמה לעברית"))    # כותרת: prepare_title
tk.Label(root, text=htk.prepare(f"tk_hebrew_fix {htk.__version__} | מצב: {htk.MODE}"), fg="blue").pack()

for s in LINES:                                          # תוויות
    tk.Label(root, text=htk.prepare(s), anchor="e", width=34, font=("Arial", 13)).pack()

t = tk.Text(root, width=34, height=4, font=("Arial", 13), wrap="none")
t.tag_configure("r", justify="right")
htk.text_insert(t, "1.0", "\n".join(LINES), "r")         # במקום t.insert
htk.fix_text_widget(t)                                   # בחירה והעתקה בלי "קפיצה"
t.pack(padx=8, pady=4)

e = tk.Entry(root, width=34, font=("Arial", 13), justify="right")
htk.fix_entry(e)                                         # הקלדה מעורבת בווינדוס
e.insert("end", "שלום 12:30 world")
e.pack(padx=8, pady=4)


def show():
    out.configure(text=htk.prepare("הוקלד: " + htk.entry_get(e)))


tk.Button(root, text=htk.prepare("הצג"), command=show).pack()
out = tk.Label(root, text="")
out.pack(pady=4)
root.mainloop()
