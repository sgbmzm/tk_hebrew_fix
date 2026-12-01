"""בדיקת עשן קטנה: האם tkinter של הפייתון הזה עובד מול ה-Tk הטעון (ווידג'טים נפוצים)."""
import json
import sys
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

res = {"python": sys.version.split()[0], "tkinter_file": tk.__file__}
import _tkinter  # noqa: E402
res["_tkinter_file"] = _tkinter.__file__
ok, errors = [], {}
root = tk.Tk()
res["tk"] = root.tk.call("info", "patchlevel")


def check(name, fn):
    try:
        fn()
        ok.append(name)
    except Exception as e:  # noqa: BLE001
        errors[name] = f"{type(e).__name__}: {e}"


check("label_button_entry", lambda: [tk.Label(root, text="שלום").pack(), tk.Button(root, text="כפתור").pack(),
                                     tk.Entry(root).pack()])
check("text_tags", lambda: (lambda t: (t.insert("1.0", "שורה", "x"), t.tag_configure("x", foreground="red"),
                                       t.search("שורה", "1.0")))(tk.Text(root)))
check("listbox", lambda: tk.Listbox(root).insert("end", "א", "ב"))
check("canvas", lambda: (lambda c: (c.create_text(10, 10, text="כ"), c.create_line(0, 0, 5, 5), c.bbox("all")))(tk.Canvas(root)))
check("menu", lambda: (lambda m: m.add_command(label="קובץ"))(tk.Menu(root)))
check("spinbox_scale", lambda: (tk.Spinbox(root, from_=0, to=5), tk.Scale(root)))
check("ttk_combobox", lambda: ttk.Combobox(root, values=["א", "ב"]).current(0))
check("ttk_treeview", lambda: (lambda tv: tv.insert("", "end", text="שורה", values=("1",)))(ttk.Treeview(root, columns=("a",))))
check("ttk_notebook", lambda: (lambda nb: nb.add(ttk.Frame(nb), text="לשונית"))(ttk.Notebook(root)))
check("ttk_style", lambda: ttk.Style().theme_names())
check("photoimage", lambda: tk.PhotoImage(width=4, height=4).put("red", (0, 0)))
check("font_families", lambda: tkfont.families())
check("variables_trace", lambda: (lambda v: (v.trace_add("write", lambda *a: None), v.set("x")))(tk.StringVar()))
check("clipboard", lambda: (root.clipboard_clear(), root.clipboard_append("העתקה"), root.clipboard_get()))
check("wm_title_geometry", lambda: (root.title("כותרת"), root.geometry("300x200")))
check("after_update", lambda: (root.after(10, lambda: None), root.update()))
res["ok"] = ok
res["errors"] = errors
root.destroy()
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
