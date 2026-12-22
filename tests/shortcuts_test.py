"""בדיקת fix_shortcuts: מתי מתערבים ומתי לא (בלי חלון - רק ההחלטה עצמה).

העתקה / הדבקה / גזירה / בחירת הכל צריכות לעבוד גם כשהמקלדת בעברית, ושום דבר אחר לא ישתנה.
   python tests/shortcuts_test.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

import tk_hebrew_fix as htk  # noqa: E402

WIN = htk._KEYCODES["Windows"]
LINUX = htk._KEYCODES["Linux"]
CTRL, SHIFT, ALT_LINUX, ALTGR = 4, 1, 8, 0x20000

# (תיאור, קוד המקש, האות שהמקש נתן, מצב המקשים, מה צריך לקרות, הטבלה)
CASES = [
    # המקרה שבגללו נכתבה הפונקצייה: המקלדת בעברית, והמקש נתן אות שאינה אנגלית
    ("Windows Hebrew Ctrl+V", 86, "??", CTRL, "<<Paste>>", WIN),
    ("Windows Hebrew Ctrl+C", 67, "??", CTRL, "<<Copy>>", WIN),
    ("Windows Hebrew Ctrl+X", 88, "??", CTRL, "<<Cut>>", WIN),
    ("Windows Hebrew Ctrl+A", 65, "??", CTRL, "<<SelectAll>>", WIN),
    ("Windows Hebrew Ctrl+Shift+V", 86, "??", CTRL | SHIFT, "<<Paste>>", WIN),
    ("Linux Hebrew Ctrl+V", 55, "??", CTRL, "<<Paste>>", LINUX),
    ("Linux Hebrew Ctrl+C", 54, "??", CTRL, "<<Copy>>", LINUX),
    # מקלדת אנגלית: Tk מזהה את הקיצור בעצמו, ואסור לעשות את הפעולה פעמיים
    ("English Ctrl+v", 86, "v", CTRL, None, WIN),
    ("English Ctrl+Shift+V", 86, "V", CTRL | SHIFT, None, WIN),
    ("English Ctrl+c", 67, "c", CTRL, None, WIN),
    ("Linux English Ctrl+v", 55, "v", CTRL, None, LINUX),
    # בלי Ctrl: הקלדה רגילה של האות
    ("Hebrew letter, no Ctrl", 86, "??", 0, None, WIN),
    ("Shift only", 86, "??", SHIFT, None, WIN),
    # Alt / AltGr: סימנים מיוחדים (למשל ₪), ותפריטים - לא נוגעים
    ("Ctrl+Alt (AltGr) Windows", 86, "??", CTRL | ALTGR, None, WIN),
    ("Ctrl+Alt Linux", 55, "??", CTRL | ALT_LINUX, None, LINUX),
    # מקשים אחרים: לא מתערבים בכלל
    ("Ctrl + another key", 75, "??", CTRL, None, WIN),
    ("Ctrl+Z Hebrew (not in the table)", 90, "??", CTRL, None, WIN),
    ("Ctrl+F5", 116, "F5", CTRL, None, WIN),
    ("Ctrl+Home", 36, "Home", CTRL, None, WIN),
]


def window_check():
    """
    חלון אמיתי: מקש עם Ctrl שלא נתן אות אנגלית (כמו מקלדת עברית בווינדוס) מדביק פעם אחת,
    ומקש אנגלי ממשיך לעבוד בדיוק כמו קודם - פעם אחת בלבד, מ-Tk עצמו.
    אירוע מדומה עם keysym עברי מקבל קוד מקש 8, ולכן הוא זה שנרשם כאן כהדבקה (actions).
    בלי תצוגה (בנייה בשרת) מדלגים.
    """
    import tkinter as tk
    try:
        root = tk.Tk()
    except tk.TclError:
        print("no display - the window check was skipped")
        return 0
    bad = 0
    htk.fix_shortcuts(root, actions={8: "<<Paste>>"})
    root.clipboard_clear()
    root.clipboard_append("XY")
    hebrew = {"keysym": "hebrew_he"}
    for make in (tk.Entry, tk.Text):
        widget = make(root)
        widget.pack()
        root.update()
        widget.focus_force()
        root.update()
        for name, options, want in (
                ("Hebrew key with Ctrl", dict(hebrew, state=CTRL), "XY"),              # התיקון הדביק
                ("Hebrew key with Ctrl+Alt", dict(hebrew, state=CTRL | ALT_LINUX), "XY"),   # ולא שוב
                ("Hebrew key alone", dict(hebrew, state=0), "XY"),                     # ולא בלי Ctrl
                ("English Ctrl+v", {"keycode": 55, "state": CTRL}, "XYXY")):           # Tk עצמו, פעם אחת
            widget.event_generate("<Key>", **options)
            root.update()
            got = widget.get() if make is tk.Entry else widget.get("1.0", "end-1c")
            print(("ok    " if got == want else "FAIL  ") + f"{make.__name__}: {name} -> {got!r}")
            bad += got != want
    root.destroy()
    return bad


def main():
    bad = 0
    for name, keycode, keysym, state, want, table in CASES:
        got = htk._shortcut_event(keycode, keysym, state, table)
        if got != want:
            bad += 1
            print(f"FAIL  {name}: got {got!r}, expected {want!r}")
        else:
            print(f"ok    {name}: {got!r}")
    bad += window_check()
    print("\nall passed" if not bad else f"\n{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
