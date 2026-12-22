"""
tk_hebrew_fix - עברית תקינה בתוכנות tkinter, בכל מערכת. קובץ אחד, בלי התקנה.

!!! תאימות לאחור - חובה !!!
כל שינוי בקובץ הזה חייב להיות שיפור בלבד. אסור לשבור שום דבר שעבד בגרסה קודמת:
אסור למחוק או לשנות שם, פרמטר, סדר פרמטרים, ברירת מחדל או ערך מוחזר של שום שם ציבורי (בלי _ בהתחלה),
ואסור לשנות התנהגות שתוכנות סומכות עליה. מותר להוסיף (פונקציה, קבוע, פרמטר עם ברירת מחדל) ולתקן תצוגה.
התוכנות מתקינות tk-hebrew-fix>=0.5 בלי גבול עליון, ולכן כל גרסה נכנסת אליהן אוטומטית.
לפני כל שינוי: python tests/compat_test.py. כל הכללים: CLAUDE.md במאגר.

!!! גופן בווינדוס - חובה !!!
בווינדוס המודול מוסיף לשורות עבריות תווי כיוון בלתי נראים (RLE, PDF, RLM, LRM). טקסט עברי מעורב (עם אנגלית,
מספרים או סוגריים) חייב להיות בגופן שיש בו את התווים האלה, אחרת השורה "קופצת" והמודול לא יכול לתקן את זה.
אסור: Courier / Courier New, David (וכנראה עוד גופנים עבריים ישנים). מותר: Arial, Tahoma, Segoe UI, Times New Roman.
מאגר: https://github.com/sgbmzm/tk_hebrew_fix  (בעבר: hebrew_tk במאגר python-tk91-hebrew)

שימוש בסיסי, בראש התוכנה:

    import tkinter as tk
    import tk_hebrew_fix as htk

    tk.Label(root, text=htk.prepare("זריחה: 04:54:11"))       # כל טקסט ש-Tk מצייר
    root.title(htk.prepare_title("כוכבים וזמנים"))              # כותרת חלון (מערכת ההפעלה מציירת)
    messagebox.showinfo(htk.prepare_dialog("נשמר"), htk.prepare_dialog("הקובץ נשמר"))   # הודעות
    htk.text_insert(text_widget, "end", "שורה\\nשורה")          # במקום text_widget.insert
    htk.fix_text_widget(text_widget)                            # חלון טקסט: בחירה והעתקה בלי "קפיצה"
    htk.fix_entry(entry); value = htk.entry_get(entry)          # שדה הקלדה

המודול מזהה לבד את המערכת ואת גרסת ה-Tk, ובוחר מצב (MODE). כל המצבים נבדקו בצילומים;
ראו tests/small/RESULTS.md ו-docs/OPTIONS.md.
עובד עם הפייתון הרגיל (Tk 8.6). Tk 9.1 לא נדרש; אם הוא קיים (לינוקס), המודול מזהה אותו לבד.

  native - לינוקס עם Tk 9.1 ומעלה (שנבנה עם תמיכה בכתיבה מימין לשמאל).
           Tk מסדר בעצמו. הטקסט לא משתנה. בחירה, העתקה והקלדה תקינות.
  visual - לינוקס עם Tk 8.6. Tk לא מסדר כלום, ולכן כל שורה מסודרת מראש בסדר התצוגה
           (האלגוריתם הדו-כיווני של יוניקוד, rtl_text מ-primer1_GUI; זהה ל-FriBidi בבדיקות).
           התצוגה תקינה. העתקה תקינה רק דרך fix_text_widget. הקלדת עברית מוצגת הפוכה (אין פתרון).
           שורות ארוכות: לשבור עם wrap_lines ולהציג עם wrap="none".
  embed  - ווינדוס עם Tk 8.6 (הפייתון הרגיל). כל שורה עברית עטופה ב-RLE...PDF (תווים בלתי נראים).
           הטקסט נשאר בסדר הכתיבה. בחלון טקסט צריך fix_text_widget נגד ה"קפיצה" בלחיצה,
           ובשדה הקלדה fix_entry.
  win91  - ווינדוס עם Tk 9.1. סידור מיוחד מראש (rtl_text). התצוגה תקינה, אבל בחירה, העתקה והקלדה
           שבורות. עדיף לא להשתמש ב-Tk 9.1 בווינדוס.

תיקון אוטומטי (בייבוא): ב-Tk 9.1 ומעלה, Tk מוסיף לשורות "עבריות נקיות" בחלון טקסט תג אוטומטי
(tk_rtl_right) שמיישר לימין וגובר על יישור שהתוכנה קבעה (למשל מירכוז). המודול יוצר את התג מראש
בכל חלון טקסט ומוריד אותו לעדיפות הנמוכה ביותר, כך שהיישור של התוכנה גובר.

לכפות מצב (לבדיקה): משתנה הסביבה TK_HEBREW_FIX_MODE=native/visual/embed/win91.
"""

import os
import platform
import re
import sys


def _frozen_tk_library():
    """בתוכנה ארוזה (PyInstaller): אם ספריית הסקריפטים של Tk/Tcl נארזה כתיקייה בשם tk9.* / tcl9.*
    (למשל --add-data "/opt/python-tk91/lib/tk9.1:tk9.1"), להפנות אליה את Tk.
    בלי זה, Tk 9.1 מחפש אותה בנתיב של מחשב הבנייה ולא נפתח במחשב אחר."""
    if not getattr(sys, "frozen", False):
        return
    roots = [getattr(sys, "_MEIPASS", ""), os.path.dirname(sys.executable)]
    for var, prefix, marker in (("TK_LIBRARY", "tk9", "tk.tcl"), ("TCL_LIBRARY", "tcl9", "init.tcl")):
        if os.environ.get(var):
            continue
        for root in roots:
            try:
                names = sorted(os.listdir(root)) if root else []
            except OSError:
                continue
            for name in names:
                path = os.path.join(root, name)
                if name.startswith(prefix) and os.path.isfile(os.path.join(path, marker)):
                    os.environ[var] = path
                    break
            if os.environ.get(var):
                break


_frozen_tk_library()

import tkinter  # noqa: E402

__version__ = "0.8.0"

RLE, PDF, RLM, LRM = "‫", "‬", "‏", "‎"
_CONTROLS = re.compile("[‎‏‪-‮⁦-⁩]")
_SYSTEM = platform.system()
_TK = float(tkinter.TkVersion)
MODES = ("native", "visual", "embed", "win91")


# ---------------------------------------------------------------------------
# זיהוי
# ---------------------------------------------------------------------------

def _linux_tk_has_bidi():
    """Tk 9.1 בלינוקס מסדר עברית רק אם נבנה עם HarfBuzz. הספרייה נטענת יחד עם Tk."""
    try:
        import _tkinter  # noqa: F401
        with open("/proc/self/maps", encoding="utf-8", errors="ignore") as maps:
            return "harfbuzz" in maps.read()
    except Exception:
        return False


def _detect_mode():
    forced = os.environ.get("TK_HEBREW_FIX_MODE") or os.environ.get("HEBREW_TK_MODE")
    if forced in MODES:
        return forced
    if _SYSTEM == "Windows":
        return "win91" if _TK >= 9.1 else "embed"
    if _SYSTEM == "Darwin":
        return "native"   # לא נבדק במק
    return "native" if (_TK >= 9.1 and _linux_tk_has_bidi()) else "visual"


MODE = _detect_mode()
NATIVE_BIDI = MODE == "native"
TK_SHOWS_HEBREW = MODE == "native"          # תאימות לגרסה 0.1: אין צורך בשום טיפול
TEXT_IS_LOGICAL = MODE in ("native", "embed")   # הטקסט בחלון בסדר הכתיבה (בחירה והעתקה רגילות)


# ---------------------------------------------------------------------------
# rtl_text - סידור לפי האלגוריתם הדו-כיווני של יוניקוד (UAX #9), לשורה מימין לשמאל.
# מקור: primer1_GUI (ענף test-build-windows). נבדק מול FriBidi.
# ---------------------------------------------------------------------------

_MIRROR = {"(": ")", ")": "(", "[": "]", "]": "[", "{": "}", "}": "{",
           "<": ">", ">": "<", "«": "»", "»": "«"}


def _bidi_class(c):
    o = ord(c)
    if 0x0590 <= o <= 0x05FF or 0xFB1D <= o <= 0xFB4F or c == RLM:
        return "R"
    if c.isdigit() and c.isascii():
        return "EN"
    if c in "+-":
        return "ES"
    if c in ",.:/":
        return "CS"
    if c in "%#$°±":
        return "ET"
    if c in " \t":
        return "WS"
    if c.isalpha() or c == LRM:
        return "L"
    return "ON"


_OPEN, _CLOSE = "([{", ")]}"


def _strong(x):
    """לכללי N: מספר (EN) נחשב כמו עברית"""
    return "R" if x in ("R", "EN") else ("L" if x == "L" else None)


def _resolve(line):
    """הסוג הסופי של כל תו בשורה מימין לשמאל: 'R', 'L' או 'EN' (מספר שנשאר מספר).
    כללי W, ואחריהם N0 (זוגות סוגריים, BD16) ו-N1/N2 של UAX #9."""
    n = len(line)
    t = [_bidi_class(c) for c in line]
    for i in range(1, n - 1):                                   # W4
        if t[i] in ("ES", "CS") and t[i - 1] == "EN" and t[i + 1] == "EN":
            t[i] = "EN"
    i = 0
    while i < n:                                                # W5
        if t[i] == "ET":
            j = i
            while j < n and t[j] == "ET":
                j += 1
            if (i > 0 and t[i - 1] == "EN") or (j < n and t[j] == "EN"):
                for k in range(i, j):
                    t[k] = "EN"
            i = j
        else:
            i += 1
    t = ["ON" if x in ("ES", "ET", "CS") else x for x in t]     # W6
    last_strong = "R"
    for i in range(n):                                          # W7
        if t[i] in ("L", "R"):
            last_strong = t[i]
        elif t[i] == "EN" and last_strong == "L":
            t[i] = "L"

    # N0: זוג סוגריים מקבל כיוון אחד. בלי זה, "(GenBank)" ליד עברית יוצא עם סוגריים הפוכים
    pairs, stack = [], []
    for i, c in enumerate(line):                                # BD16
        if t[i] != "ON":
            continue
        if c in _OPEN:
            if len(stack) >= 63:
                break
            stack.append((_CLOSE[_OPEN.index(c)], i))
        elif c in _CLOSE:
            for k in range(len(stack) - 1, -1, -1):
                if stack[k][0] == c:
                    pairs.append((stack[k][1], i))
                    del stack[k:]
                    break
    for o, c in sorted(pairs):
        inside = {_strong(x) for x in t[o + 1:c]} - {None}
        if "R" in inside:                                       # N0 b
            d = "R"
        elif "L" in inside:                                     # N0 c
            d = "R"
            for k in range(o - 1, -1, -1):
                if _strong(t[k]):
                    d = _strong(t[k])
                    break
        else:                                                   # N0 d
            continue
        t[o] = t[c] = d

    i = 0
    while i < n:                                                # N1/N2
        if t[i] in ("WS", "ON"):
            j = i
            while j < n and t[j] in ("WS", "ON"):
                j += 1
            before = _strong(t[i - 1]) if i > 0 else "R"
            after = _strong(t[j]) if j < n else "R"
            d = before if before == after else "R"
            for k in range(i, j):
                t[k] = d
            i = j
        else:
            i += 1
    return t


def visual(line):
    """סדר התצוגה (משמאל לימין) של שורה אחת מימין לשמאל."""
    n = len(line)
    if n == 0:
        return line
    levels = [1 if x == "R" else 2 for x in _resolve(line)]     # I2
    chars = list(line)
    for i in range(n):                                          # L4
        if levels[i] == 1 and chars[i] in _MIRROR:
            chars[i] = _MIRROR[chars[i]]
    i = 0
    while i < n:                                                # L2
        if levels[i] == 2:
            j = i
            while j < n and levels[j] == 2:
                j += 1
            chars[i:j] = chars[i:j][::-1]
            i = j
        else:
            i += 1
    return "".join(chars[::-1])


def _embed_line(line):
    """שורה לווינדוס עם Tk 8.6: RLE...PDF, ובנוסף RLM/LRM בלתי נראה בכל מקום שבו סימן ניטרלי
    (סוגריים, רווח, נקודתיים) צמוד לכיוון אחר מזה שהוא צריך לקבל לפי האלגוריתם המלא.
    כך גם ווינדוס (שלא מיישם את כלל הסוגריים N0) מציג "(GenBank)" או "(Y-DNA + mtDNA יחד)" נכון.
    RLM נוסף תמיד מיד אחרי ה-RLE: בלעדיו, סוגריים בתחילת השורה מוצגים הפוכים (נבדק בצילום בווינדוס)."""
    t = _resolve(line)
    kind = [_bidi_class(c) for c in line]
    neutral = [k in ("WS", "ON", "CS", "ES", "ET") and t[i] != "EN" for i, k in enumerate(kind)]
    out = []
    n = len(line)
    for i, c in enumerate(line):
        if not neutral[i]:
            out.append(c)
            continue
        d = _strong(t[i])
        mark = RLM if d == "R" else LRM
        if (_strong(t[i - 1]) if i else "R") != d:            # השכן מימין בכתיבה (או תחילת השורה)
            out.append(mark)
        out.append(c)
        if (_strong(t[i + 1]) if i < n - 1 else "R") != d:    # השכן הבא (או סוף השורה)
            out.append(mark)
    return RLE + RLM + "".join(out) + PDF


def _windows_tk91_line(line):
    """שורה ל-Tk 9.1 בווינדוס: חלקים בסדר התצוגה, כל רצף עברי בסדר הכתיבה ומגודר ב-LRM."""
    v = visual(line)
    out = []
    i, n = 0, len(v)
    while i < n:
        if _bidi_class(v[i]) == "R":
            j = i + 1
            last_r = i
            while j < n:
                c = _bidi_class(v[j])
                if c == "R":
                    last_r = j
                elif c != "WS":
                    break
                j += 1
            out.append(LRM + v[i:last_r + 1][::-1] + LRM)
            i = last_r + 1
        else:
            out.append(v[i])
            i += 1
    return "".join(out)


# ---------------------------------------------------------------------------
# הכנת טקסט
# ---------------------------------------------------------------------------

def has_hebrew(text):
    return any(_bidi_class(c) == "R" for c in text)


def _prepare_line(line):
    if MODE == "native" or not has_hebrew(line):
        return line
    if MODE == "visual":
        return visual(line)
    if MODE == "embed":
        return line if line.startswith(RLE) else _embed_line(line)
    return _windows_tk91_line(line)


def prepare(text):
    """מכין טקסט (או רשימה של טקסטים) להצגה ב-Tk לפי המצב. לקרוא פעם אחת בלבד לכל טקסט."""
    if isinstance(text, (list, tuple)):
        return type(text)(prepare(x) for x in text)
    if not isinstance(text, str):
        return text
    return "\n".join(_prepare_line(x) for x in text.split("\n"))


reverse = prepare      # תאימות לשם הישן (גרסה 0.1 ו-reverse של התוכנות)


def prepare_title(text):
    """לכותרת חלון (root.title) ולחלונות שמערכת ההפעלה מציירת, לא Tk.
    בלינוקס מנהל החלונות מסדר בעצמו, ולכן הטקסט לא משתנה. בווינדוס: RLE...PDF."""
    if _SYSTEM != "Windows" or not isinstance(text, str) or not has_hebrew(text):
        return text
    return "\n".join(_embed_line(x) if has_hebrew(x) else x for x in text.split("\n"))


def prepare_dialog(text):
    """לטקסט של הודעות (messagebox) וחלונות בחירת קובץ (filedialog).
    בווינדוס ובמק מערכת ההפעלה מציירת אותם, ובלינוקס Tk מצייר אותם, ולכן הטיפול שונה."""
    if not isinstance(text, str) or not has_hebrew(text):
        return text
    if _SYSTEM == "Windows":
        return "\n".join(_embed_line(x) if has_hebrew(x) else x for x in text.split("\n"))
    if _SYSTEM == "Darwin":
        return text
    if MODE == "visual":
        # Tk שובר בעצמו שורות ארוכות בהודעה (ברוחב 3 אינץ'), ואז סדר השורות מתהפך.
        # לכן שוברים כאן מראש לשורות קצרות מהרוחב הזה, ורק אז מסדרים.
        text = "\n".join(_wrap_for_tk_dialog(text))
    return prepare(text)


def _wrap_for_tk_dialog(text):
    try:
        import tkinter.font as tkfont
        root = tkinter._default_root
        font = tkfont.nametofont("TkCaptionFont")      # הגופן של ההודעה ב-tk_messageBox בלינוקס
        width = int(root.winfo_fpixels("3i")) - 12      # רוחב השבירה של tk_messageBox בלינוקס
    except Exception:
        return text.split("\n")
    out = []
    for para in text.split("\n"):
        out.extend(wrap_lines(para, font, width) if para else [""])
    return out


def clean(text):
    """מסיר את תווי הכיוון הבלתי נראים (RLE, PDF, RLM, LRM וכו')."""
    return _CONTROLS.sub("", text) if isinstance(text, str) else text


# Tk 8.6 בווינדוס מצייר טקסט בחלקים של עד 200 בתים (UTF-8) בכל פעם (MultiFontTextOut ב-tkWinFont.c),
# וכל חלק מסודר לבד. אות עברית היא 2 בתים, ולכן שורה עברית של כ-100 תווים ומעלה נחתכת ו"קופצת" -
# גם בלי עכבר. שורה שמוצגת (אחרי prepare) צריכה להיות עד DRAW_LIMIT_BYTES בתים. None: אין מגבלה.
DRAW_LIMIT_BYTES = 200 if MODE == "embed" else None


def line_fits(line):
    """האם שורה (טקסט רגיל, בסדר הכתיבה) תצויר בבת אחת. בווינדוס עם Tk 8.6: עד 200 בתים אחרי prepare.
    בשאר המצבים תמיד True."""
    if DRAW_LIMIT_BYTES is None or not has_hebrew(line):
        return True
    return len(_prepare_line(line).encode("utf-8")) <= DRAW_LIMIT_BYTES


def _keep_brackets(words, font, width_px):
    """מצרף מילים שבתוך סוגריים ליחידה אחת, כדי ששבירת שורה לא תחצה סוגריים: סוגר בלי בן-זוג בשורה
    עברית מוצג הפוך ובמקום הלא נכון. רק כשהיחידה כולה נכנסת בשורה אחת; אחרת המילים נשארות נפרדות."""
    out, i = [], 0
    while i < len(words):
        w = words[i]
        if w.count("(") > w.count(")"):
            close = None
            for j in range(i + 1, len(words)):
                if "(" in words[j]:
                    break
                if words[j].count(")") > words[j].count("("):
                    close = j
                    break
            if close is not None:
                unit = " ".join(words[i:close + 1])
                if font.measure(unit) <= width_px and line_fits(unit):
                    out.append(unit)
                    i = close + 1
                    continue
        out.append(w)
        i += 1
    return out


def wrap_lines(text, font, width_px):
    """שובר טקסט (בסדר הכתיבה) לשורות לפי רוחב בפיקסלים, במילים שלמות.
    במצב visual: לשבור כך ולהציג עם wrap="none", כי שבירה של Tk עצמו מהפכת את סדר השורות.
    בווינדוס (embed) שורה נשברת גם כשהיא ארוכה מדי לציור בבת אחת (DRAW_LIMIT_BYTES), גם אם היא צרה מספיק."""
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in _keep_brackets(para.split(" "), font, width_px):
            test = (cur + " " + word) if cur else word
            if cur and (font.measure(test) > width_px or not line_fits(test)):
                lines.append(cur)
                cur = word
            else:
                cur = test
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# חלון טקסט
# ---------------------------------------------------------------------------

def text_insert(widget, index, text, *tags):
    """כמו widget.insert, עם prepare, ושומר את השורות המקוריות כדי שההעתקה תחזיר אותן."""
    orig = getattr(widget, "_htk_orig", None)
    if orig is None:
        orig = widget._htk_orig = {}
    lines = text.split("\n")
    shown = [_prepare_line(x) for x in lines]
    for s, o in zip(shown, lines):
        if s != o:
            orig[s] = o
    return widget.insert(index, "\n".join(shown), *tags)


def _line_of(widget, index):
    return int(widget.index(index).split(".")[0])


def _refresh_lines(widget, first, last):
    """כותב מחדש שורות (אותו טקסט ואותם תגים), כדי לאחד חלקים שנחתכו בלחיצה.
    בווינדוס Tk 8.6 מצייר כל חלק לבד, ולכן שורה חתוכה 'קופצת'."""
    state = widget.cget("state")
    if state == "disabled":
        widget.configure(state="normal")
    try:
        last = min(last, _line_of(widget, "end-1c"))
        for n in range(max(first, 1), last + 1):
            start, end = f"{n}.0", f"{n}.end"
            content = widget.get(start, end)
            if not content:
                continue
            ranges = []
            for tag in widget.tag_names():
                if tag == "sel":
                    continue
                r = widget.tag_ranges(tag)
                for a, b in zip(r[0::2], r[1::2]):
                    a, b = str(a), str(b)
                    if widget.compare(b, "<=", start) or widget.compare(a, ">=", end):
                        continue
                    ca = 0 if widget.compare(a, "<", start) else int(a.split(".")[1])
                    cb = len(content) if widget.compare(b, ">", end) else int(b.split(".")[1])
                    ranges.append((tag, ca, cb))
            widget.delete(start, end)
            widget.insert(start, content)
            for tag, ca, cb in ranges:
                widget.tag_add(tag, f"{n}.{ca}", f"{n}.{cb}")
    finally:
        if state == "disabled":
            widget.configure(state="disabled")


def _selected_lines(widget):
    try:
        return _line_of(widget, "sel.first"), _line_of(widget, "sel.last")
    except tkinter.TclError:
        return None


_REDRAW_COMMANDS = {"insert", "delete", "replace", "yview", "xview", "see", "tag", "configure", "config",
                    "window", "image", "edit"}


def _keep_lines_whole(widget):
    """ווינדוס עם Tk 8.6: Tk מצייר כל חלק של שורה לבד, ושורה עברית שנחתכה "קופצת".
    מה שחותך שורה: סימן (mark) באמצע השורה - בעיקר "current", ש-Tk מזיז לבד אל המקום שמתחת לעכבר,
    גם כשהעכבר רק עובר מעל הטקסט או יוצא ממנו (למשל אל פס הגלילה שמימין, ואז החיתוך בסוף השורה),
    וגם אחרי כל גלילה. וגם "insert" ובחירה (sel) של חלק משורה, למשל מהמקלדת.
    כאן כל אלה מוחזרים מיד לתחילת השורה (או לשורות שלמות), לפני ש-Tk מצייר שוב.
    כשסימן זז, Tk מאחד מחדש את חלקי השורה בעצמו."""
    pending = [False]

    def park(*_):
        pending[0] = False
        try:
            if not widget.winfo_exists():
                return
            for mark in ("current", "insert"):
                line, col = widget.index(mark).split(".")
                if col != "0":
                    widget.mark_set(mark, f"{line}.0")
            try:
                a, b = widget.index("sel.first"), widget.index("sel.last")
            except tkinter.TclError:
                return
            a2 = a.split(".")[0] + ".0"
            b2 = widget.index(f"{b} lineend") if b.split(".")[1] != "0" else b
            if (a, b) != (a2, b2):
                widget.tag_add("sel", a2, b2)
        except tkinter.TclError:
            pass

    def later(e=None):
        park()
        if not pending[0]:
            pending[0] = True
            widget.after_idle(park)

    for seq in ("<Motion>", "<Enter>", "<Leave>", "<ButtonRelease-1>", "<MouseWheel>", "<Button-4>",
                "<Button-5>", "<KeyPress>", "<KeyRelease>", "<Configure>", "<Map>"):
        widget.bind(seq, later, add="+")

    # אחרי ציור מחדש (גלילה, גם מפס הגלילה, שינוי תוכן וכו') Tk מזיז את "current" שוב, בלי שום אירוע.
    # לכן הפקודה של החלון עוטפת (ב-Tcl) את הפקודה המקורית: כל פקודה שגורמת לציור מחדש מוסיפה בסופה
    # החזרה של הסימנים לתחילת השורה. התוצאה והשגיאות של הפקודה עוברות כמו שהן.
    if getattr(widget, "_htk_proxy", False):
        return
    name = str(widget)
    orig = name + "_htk_orig"
    park_cmd = widget.register(park)
    proc = "::htk_proxy" + park_cmd
    widget.tk.eval(
        "proc %s {args} {\n"
        "    set code [catch {uplevel 1 [linsert $args 0 %s]} res opts]\n"
        "    if {[lindex $args 0] in {%s}} {\n"
        "        after cancel %s\n"
        "        after idle %s\n"
        "    }\n"
        "    return -options $opts $res\n"
        "}" % (proc, orig, " ".join(sorted(_REDRAW_COMMANDS)), park_cmd, park_cmd))
    widget.tk.call("rename", name, orig)
    widget.tk.call("rename", proc, name)
    widget._tclCommands.append(name)
    widget._htk_proxy = True


def fix_text_widget(widget, whole_lines=None):
    """מתאים חלון טקסט לעברית לפי המצב:
      - whole_lines: בחירה בעכבר של שורות שלמות בלבד, והסמן תמיד בתחילת שורה.
        ברירת מחדל: בכל המצבים חוץ מ-native. נגד ה'קפיצה' בווינדוס ונגד העתקה הפוכה בלינוקס 8.6.
      - בווינדוס: אחרי כל לחיצה השורות שנגעו בהן נכתבות מחדש (שלא יישארו חתוכות), וסימנים ש-Tk מזיז לבד
        (העכבר מעל הטקסט, גלילה, מקלדת) מוחזרים תמיד לתחילת השורה, כדי ששום שורה לא תיחתך ו"תקפוץ".
      - העתקה (Ctrl+C): מחזירה את הטקסט המקורי בסדר הכתיבה, בלי תווים בלתי נראים.
    """
    if whole_lines is None:
        whole_lines = MODE != "native"
    if whole_lines:
        refresh = MODE in ("embed", "win91")
        state = {"anchor": 1, "touched": set()}

        def line_at(e):
            return _line_of(widget, f"@{e.x},{e.y}")

        def touch_and_refresh():
            if not refresh:
                return
            touched = state["touched"]
            sel = _selected_lines(widget)
            if sel:
                touched.update(range(sel[0], sel[1] + 1))
            touched.add(_line_of(widget, "insert"))
            widget.tag_remove("sel", "1.0", "end")
            for n in sorted(touched):
                _refresh_lines(widget, n, n)
            touched.clear()

        def press(e):
            state["anchor"] = line_at(e)
            touch_and_refresh()
            widget.tag_remove("sel", "1.0", "end")
            widget.mark_set("insert", f"{state['anchor']}.0")
            widget.focus_set()
            return "break"

        def motion(e):
            a, b = sorted((state["anchor"], line_at(e)))
            widget.tag_remove("sel", "1.0", "end")
            widget.tag_add("sel", f"{a}.0", f"{b}.end")
            return "break"

        def select_line(e):
            n = line_at(e)
            widget.tag_remove("sel", "1.0", "end")
            widget.tag_add("sel", f"{n}.0", f"{n}.end")
            return "break"

        for seq, fn in (("<Button-1>", press), ("<B1-Motion>", motion),
                        ("<Double-1>", select_line), ("<Triple-1>", select_line),
                        ("<Shift-Button-1>", motion)):
            widget.bind(seq, fn)
        if refresh:
            _keep_lines_whole(widget)

    def copy(e=None):
        try:
            sel = widget.get("sel.first", "sel.last")
        except tkinter.TclError:
            return "break"
        orig = getattr(widget, "_htk_orig", {})
        out = "\n".join(clean(orig.get(x, x)) for x in sel.split("\n"))
        widget.clipboard_clear()
        widget.clipboard_append(out)
        return "break"

    widget.bind("<<Copy>>", copy)
    return widget


# ---------------------------------------------------------------------------
# שדה הקלדה
# ---------------------------------------------------------------------------

def fix_entry(entry):
    """בווינדוס (מצב embed): RLE בלתי נראה בתחילת השדה, כך שהקלדה מעורבת (עברית, מספרים, אנגלית)
    מוצגת נכון. נשמר גם אחרי מחיקה. לקרוא את הערך עם entry_get. בשאר המצבים לא עושה כלום."""
    if MODE != "embed":
        return entry

    def ensure(e=None):
        if not entry.get().startswith(RLE):
            entry.insert(0, RLE)
            if e is not None and entry.index("insert") == 0:
                entry.icursor(1)

    ensure()
    entry.bind("<KeyRelease>", ensure, add="+")
    entry.bind("<FocusIn>", ensure, add="+")
    return entry


def entry_get(entry):
    """הערך של שדה הקלדה, בלי תווי כיוון."""
    return clean(entry.get())


# ---------------------------------------------------------------------------
# קיצורי מקלדת כשהמקלדת בעברית - חדש ב-0.8.0
# ---------------------------------------------------------------------------
# Tk מזהה קיצור לפי האות שהמקש נתן, ולא לפי המקש עצמו. כשהמקלדת בעברית, Ctrl+V נותן "ה",
# ולכן Tk לא מזהה הדבקה - בעוד שבוורד ובשאר התוכנות של ווינדוס זה עובד (שם הולכים לפי המקש).
# כאן מתרגמים בחזרה: כשמקש מוחזק עם Ctrl ולא נתן אות אנגלית, בודקים איזה מקש פיזי זה
# ומפעילים את הפעולה המתאימה של Tk עצמו (העתקה, הדבקה, גזירה, בחירת הכל).
# ההדבקה עצמה נעשית בידי Tk, ולכן התוצאה זהה בדיוק למקלדת באנגלית.

# מספרי המקשים הפיזיים. ווינדוס: קודי VK. לינוקס (X11): הקודים של מקלדת רגילה.
_KEYCODES = {"Windows": {67: "<<Copy>>", 86: "<<Paste>>", 88: "<<Cut>>", 65: "<<SelectAll>>"},
             "Linux": {54: "<<Copy>>", 55: "<<Paste>>", 53: "<<Cut>>", 38: "<<SelectAll>>"}}
_CTRL = 4
# Alt: בלינוקס הסיבית 8, ובווינדוס 0x20000. בווינדוס הסיבית 8 היא NumLock - אסור להתייחס אליה כ-Alt,
# אחרת הקיצורים לא יעבדו כש-NumLock דולק (tkWinPointer.c, TkWinGetModifierState).
_ALT = {"Windows": 0x20000, "Linux": 8}


def _shortcut_event(keycode, keysym, state, table=None, system=_SYSTEM):
    """איזה אירוע של Tk מתאים ללחיצה הזו, או None כשאין להתערב (אין Ctrl, יש Alt,
    Tk כבר מזהה את האות, או שזה לא אחד המקשים של העתקה / הדבקה / גזירה / בחירת הכל)."""
    if not (state & _CTRL) or (state & _ALT.get(system, 8 | 0x20000)):
        return None
    if len(keysym) == 1 and keysym.isascii() and keysym.isalpha():
        return None                      # המקש נתן אות אנגלית: Tk מזהה את הקיצור לבד
    if table is None:
        table = _KEYCODES.get(system, {})
    return table.get(keycode)


def fix_shortcuts(widget, actions=None):
    """‏העתקה (Ctrl+C), הדבקה (Ctrl+V), גזירה (Ctrl+X) ובחירת הכל (Ctrl+A) יעבדו גם כשהמקלדת בעברית.
    widget: חלון ראשי (או כל widget) - הטיפול חל על כל החלונות של התוכנה.
    actions: מילון נוסף {קוד המקש: שם האירוע}, להרחבה. פועלת בווינדוס ובלינוקס; במק לא עושה כלום.
    נקראת פעם אחת, אחרי יצירת החלון. לא משנה שום דבר כשהמקלדת באנגלית."""
    if _SYSTEM == "Darwin":
        return widget
    table = {**_KEYCODES.get(_SYSTEM, {}), **(actions or {})}
    if not table:
        return widget

    def key(event):
        name = _shortcut_event(event.keycode, event.keysym, event.state, table)
        if not name:
            return None
        target = event.widget
        # ttk.Entry (וגם Combobox ו-Spinbox של ttk) יורשים מ-tkinter.Entry, ולכן נכללים כאן
        if not isinstance(target, (tkinter.Entry, tkinter.Text, tkinter.Spinbox)):
            return None                  # רק שדות הקלדה וחלונות טקסט
        target.event_generate(name)
        return "break"

    widget.bind_all("<Key>", key, add="+")
    return widget


# ---------------------------------------------------------------------------
# שדה הקלדה בלינוקס עם Tk 8.6 (מצב visual) - חדש ב-0.7.0
# ב-Tk 8.6 בלינוקס אין סידור דו-כיווני, ולכן עברית שמקלידים בשדה מוצגת הפוך.
# הטקסט נשמר בסדר ההקלדה במשתנה, והשדה מציג אותו מסודר (visual) דרך משתנה תצוגה נפרד.
# ---------------------------------------------------------------------------

def _visual_positions(line):
    """לכל תו בסדר ההקלדה: המקום שלו בתצוגה (משמאל לימין), ו-True אם הוא נכתב מימין לשמאל.
    אותו חשבון כמו visual, אבל על המקומות במקום על התווים."""
    n = len(line)
    if n == 0:
        return [], []
    rtl = [x == "R" for x in _resolve(line)]
    order = list(range(n))
    i = 0
    while i < n:                                                # L2
        if not rtl[i]:
            j = i
            while j < n and not rtl[j]:
                j += 1
            order[i:j] = order[i:j][::-1]
            i = j
        else:
            i += 1
    order = order[::-1]
    pos = [0] * n
    for v, logical in enumerate(order):
        pos[logical] = v
    return pos, rtl


def _cursor_visual(line, c):
    """המקום של הסמן בתצוגה (0..n), כשהסמן בסדר ההקלדה לפני התו c."""
    n = len(line)
    if n == 0:
        return 0
    if not has_hebrew(line):
        return min(c, n)
    pos, rtl = _visual_positions(line)
    if c >= n:
        k = n - 1
        return pos[k] if rtl[k] else pos[k] + 1
    return pos[c] + 1 if rtl[c] else pos[c]


def fix_entry_visual(entry, variable=None):
    """שדה הקלדה שמציג עברית נכון בלינוקס עם Tk 8.6 (מצב visual): הקלדה, מחיקה, חיצים, Home/End,
    הדבקה, העתקה וגזירה, ולחיצה בעכבר. הסמן במקום הנכון גם בשורה מעורבת (עברית עם מספרים או אנגלית).
    variable = StringVar שהתוכנה קוראת ממנו. בו הטקסט תמיד בסדר ההקלדה. אם לא ניתן - נוצר חדש. מחזירה אותו.
    במצב visual השדה מקבל משתנה תצוגה נפרד, ולכן את הערך קוראים מהמשתנה ולא מ-entry.get().
    בשאר המצבים רק מחברת את המשתנה לשדה (textvariable). בווינדוס אפשר להוסיף fix_entry, ואז לקרוא עם entry_get."""
    if variable is None:
        variable = tkinter.StringVar(entry)
    if MODE != "visual":
        entry.configure(textvariable=variable)
        return variable

    shown = tkinter.StringVar(entry)
    entry.configure(textvariable=shown)
    entry._htk_logical, entry._htk_shown = variable, shown   # שלא ייאספו
    st = {"text": variable.get(), "cur": len(variable.get()), "busy": False}

    def render():
        s = st["text"]
        st["busy"] = True
        shown.set(visual(s) if has_hebrew(s) else s)
        if variable.get() != s:
            variable.set(s)
        st["busy"] = False
        entry.icursor(_cursor_visual(s, st["cur"]))
        entry.selection_clear()

    def from_variable(*_):          # התוכנה שינתה את המשתנה (למשל ניקוי): להציג מחדש
        if not st["busy"]:
            st["text"] = variable.get()
            st["cur"] = len(st["text"])
            render()

    def logical_from_visual(v):
        s = st["text"]
        if not has_hebrew(s):
            return min(v, len(s))
        return min(range(len(s) + 1), key=lambda c: (abs(_cursor_visual(s, c) - v), c))

    def selected_range():
        try:
            a, b = entry.index("sel.first"), entry.index("sel.last")
        except tkinter.TclError:
            return None
        s = st["text"]
        if not has_hebrew(s):
            return a, b
        pos, _ = _visual_positions(s)
        chosen = [i for i in range(len(s)) if a <= pos[i] < b]
        return (min(chosen), max(chosen) + 1) if chosen else None

    def delete_range(a, b):
        st["text"], st["cur"] = st["text"][:a] + st["text"][b:], a

    def insert_text(t):
        t = clean(t).replace("\n", " ")
        sel = selected_range()
        if sel:
            delete_range(*sel)
        s, c = st["text"], st["cur"]
        st["text"], st["cur"] = s[:c] + t + s[c:], c + len(t)
        render()

    def move_visual(step):
        s, c = st["text"], st["cur"]
        if not has_hebrew(s):
            st["cur"] = max(0, min(len(s), c + step))
        else:
            now = _cursor_visual(s, c)
            options = [k for k in range(len(s) + 1) if (_cursor_visual(s, k) - now) * step > 0]
            if options:
                st["cur"] = min(options, key=lambda k: (abs(_cursor_visual(s, k) - (now + step)), k))
        render()

    def paste(e=None):
        try:
            insert_text(entry.clipboard_get())
        except tkinter.TclError:
            pass
        return "break"

    def copy(e=None):
        sel = selected_range()
        if sel:
            entry.clipboard_clear()
            entry.clipboard_append(st["text"][sel[0]:sel[1]])
        return "break"

    def cut(e=None):
        sel = selected_range()
        if sel:
            copy()
            delete_range(*sel)
            render()
        return "break"

    def key(e):
        if str(entry.cget("state")) != "normal":
            return None
        s, c = st["text"], st["cur"]
        ctrl = bool(e.state & 0x4)
        sym = e.keysym
        if sym in ("BackSpace", "Delete"):
            sel = selected_range()
            if sel:
                delete_range(*sel)
            elif sym == "BackSpace" and c > 0:
                delete_range(c - 1, c)
            elif sym == "Delete" and c < len(s):
                delete_range(c, c + 1)
            render()
            return "break"
        if sym in ("Left", "Right"):
            move_visual(-1 if sym == "Left" else 1)
            return "break"
        if sym in ("Home", "KP_Home", "End", "KP_End"):
            st["cur"] = 0 if sym.endswith("Home") else len(s)
            render()
            return "break"
        if ctrl and sym.lower() == "v":
            return paste()
        if ctrl and sym.lower() == "c":
            return copy()
        if ctrl and sym.lower() == "x":
            return cut()
        if ctrl and sym.lower() == "a":
            entry.selection_range(0, "end")
            return "break"
        if e.char and e.char.isprintable() and not ctrl:
            insert_text(e.char)
            return "break"
        return None                 # Tab, Enter וכו' - כרגיל

    def click(e):                   # אחרי ש-Tk הציב את הסמן: לתרגם למקום בסדר ההקלדה
        if not entry.selection_present():
            st["cur"] = logical_from_visual(entry.index("insert"))

    entry._htk_key = key            # לבדיקות (tests/entry_visual_test.py)
    entry.bind("<Key>", key)
    entry.bind("<<Paste>>", paste)
    entry.bind("<<Copy>>", copy)
    entry.bind("<<Cut>>", cut)
    entry.bind("<ButtonRelease-1>", click, add="+")
    variable.trace_add("write", from_variable)
    render()
    return variable


# ---------------------------------------------------------------------------
# תיקון אוטומטי: מירכוז ויישור ב-Tk 9.1 ומעלה
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# הודעות (messagebox) - מקבלות את הטקסט המקורי, בלי prepare.
# בווינדוס, כשיש עברית: חלון ההודעות של ווינדוס עם MB_RTLREADING | MB_RIGHT
# (טקסט מיושר לימין, שבירת שורות נכונה). Tk עצמו לא מעביר את הדגלים האלה, ולכן
# tkinter.messagebox מציג עברית מיושרת לשמאל. בשאר המערכות: tkinter.messagebox עם prepare_dialog.
# ---------------------------------------------------------------------------

_MB_TYPES = {"ok": 0x0, "okcancel": 0x1, "abortretryignore": 0x2, "yesnocancel": 0x3,
             "yesno": 0x4, "retrycancel": 0x5}
_MB_BUTTONS = {"ok": ["ok"], "okcancel": ["ok", "cancel"], "abortretryignore": ["abort", "retry", "ignore"],
               "yesnocancel": ["yes", "no", "cancel"], "yesno": ["yes", "no"], "retrycancel": ["retry", "cancel"]}
_MB_ICONS = {"error": 0x10, "question": 0x20, "warning": 0x30, "info": 0x40}
_MB_RESULT = {1: "ok", 2: "cancel", 3: "abort", 4: "retry", 5: "ignore", 6: "yes", 7: "no"}
_MB_RIGHT, _MB_RTLREADING, _MB_TASKMODAL = 0x00080000, 0x00100000, 0x00002000


def _owner_hwnd(parent):
    try:
        w = parent or tkinter._default_root
        return int(w.winfo_toplevel().wm_frame(), 16), w
    except Exception:
        return 0, None


def _win_message(title, message, icon, type_, default, parent):
    import ctypes
    import threading
    flags = _MB_TYPES[type_] | _MB_ICONS.get(icon, 0x40) | _MB_RIGHT | _MB_RTLREADING
    buttons = _MB_BUTTONS[type_]
    if default in buttons:
        flags |= 0x100 * buttons.index(default)
    hwnd, widget = _owner_hwnd(parent)
    if not hwnd:
        flags |= _MB_TASKMODAL
    result = []

    def run():
        result.append(ctypes.windll.user32.MessageBoxW(hwnd, message, title, flags))

    # החלון נפתח בתהליכון נפרד, ובינתיים Tk ממשיך לצייר את החלון הראשי (כמו ב-tk_messageBox).
    t = threading.Thread(target=run, daemon=True)
    t.start()
    while t.is_alive():
        try:
            if widget is not None:
                widget.update()
        except Exception:
            pass
        t.join(0.02)
    return _MB_RESULT.get(result[0] if result else 2, "cancel")


def _message(title, message, icon, type_, default=None, parent=None, **options):
    title = "" if title is None else str(title)
    message = "" if message is None else str(message)
    if _SYSTEM == "Windows" and (has_hebrew(title) or has_hebrew(message)):
        try:
            return _win_message(title, message, icon, type_, default, parent)
        except Exception:
            pass
    from tkinter import messagebox as _mb
    opts = dict(icon=icon, type=type_, **options)
    if default:
        opts["default"] = default
    if parent is not None:
        opts["parent"] = parent
    return str(_mb.Message(title=prepare_title(title), message=prepare_dialog(message), **opts).show())


def showinfo(title=None, message=None, **options):
    return _message(title, message, options.pop("icon", "info"), "ok", **options)


def showwarning(title=None, message=None, **options):
    return _message(title, message, options.pop("icon", "warning"), "ok", **options)


def showerror(title=None, message=None, **options):
    return _message(title, message, options.pop("icon", "error"), "ok", **options)


def askquestion(title=None, message=None, **options):
    return _message(title, message, options.pop("icon", "question"), "yesno", **options)


def askyesno(title=None, message=None, **options):
    return askquestion(title, message, **options) == "yes"


def askokcancel(title=None, message=None, **options):
    return _message(title, message, options.pop("icon", "question"), "okcancel", **options) == "ok"


def askretrycancel(title=None, message=None, **options):
    return _message(title, message, options.pop("icon", "warning"), "retrycancel", **options) == "retry"


def askyesnocancel(title=None, message=None, **options):
    r = _message(title, message, options.pop("icon", "question"), "yesnocancel", **options)
    return None if r == "cancel" else r == "yes"


_installed = False


# ---------------------------------------------------------------------------
# תוספות 0.6.0: תיבת סימון בעברית, וחלון טקסט ארוך שנשבר לפי רוחב החלון
# ---------------------------------------------------------------------------

def checkbutton(parent, text, variable=None, command=None, **options):
    """תיבת סימון עם טקסט. ב-Tk התיבה תמיד משמאל לטקסט; כאן, כשיש בטקסט עברית, התיבה מימין
    והטקסט אחריה (משמאל לה), כמו בממשק עברי. לחיצה על הטקסט מסמנת גם היא.
    מחזיר Frame (למקם אותו עם pack/grid כרגיל), עם .checkbutton ו-.label.
    options: עוברים לתווית (למשל fg, font). טקסט ארוך: לשים לב ל-DRAW_LIMIT_BYTES (200 בתים בווינדוס)."""
    frame = tkinter.Frame(parent)
    side = "right" if has_hebrew(text) else "left"
    cb = tkinter.Checkbutton(frame, variable=variable, command=command)
    cb.pack(side=side)
    options.setdefault("cursor", "hand2")
    lbl = tkinter.Label(frame, text=prepare(text), **options)
    lbl.pack(side=side)

    def click(_event=None):
        if str(cb.cget("state")) != "disabled":
            cb.invoke()                 # כמו לחיצה על התיבה: משנה את המשתנה ומפעיל את command

    lbl.bind("<Button-1>", click)
    frame.checkbutton, frame.label = cb, lbl
    return frame


def text_fill(widget, text, margin_px=24):
    """ממלא חלון טקסט (tkinter.Text) בטקסט ארוך, שבור לשורות לפי הרוחב האמיתי של החלון,
    ושובר מחדש כשמשנים את גודל החלון. כך גם עברית ארוכה לא "קופצת" ולא מתהפכת.
    text: מחרוזת, או רשימה של (שורה, תג) - התג יכול לקבוע גופן, צבע או יישור (tag_configure).
    החלון מקבל wrap="none" (השבירה נעשית כאן, עם wrap_lines). ההעתקה מחזירה את הטקסט המקורי
    (בלי שבירות השורה). השורות נכנסות עם text_insert; מומלץ גם fix_text_widget על החלון."""
    import tkinter.font as tkfont
    if isinstance(text, str):
        items = [(line, None) for line in text.split("\n")]
    else:
        items = []
        for line, tag in text:
            items += [(x, tag) for x in line.split("\n")]
    widget._htk_fill = items
    widget.configure(wrap="none")

    def font_of(tag):
        f = widget.tag_cget(tag, "font") if tag else ""
        return tkfont.Font(root=widget, font=f or widget.cget("font"))

    def render(width_px):
        state = widget.cget("state")
        widget.configure(state="normal")
        top = widget.yview()[0]
        widget.delete("1.0", "end")
        fonts = {}
        for line, tag in widget._htk_fill:
            if tag not in fonts:
                fonts[tag] = font_of(tag)
            tags = (tag,) if tag else ()
            for part in (wrap_lines(line, fonts[tag], width_px) if line else [""]):
                text_insert(widget, "end", part + "\n", *tags)
        widget.configure(state=state)
        widget.yview_moveto(top)

    state = {"width": 0, "job": None}

    def rewrap():
        state["job"] = None
        try:
            pad = int(widget.cget("padx")) * 2 + int(widget.cget("borderwidth")) * 2
        except (tkinter.TclError, ValueError):
            pad = 0
        w = widget.winfo_width() - pad - margin_px
        if w > 100 and abs(w - state["width"]) > 15:
            state["width"] = w
            render(w)

    def on_configure(_event=None):
        if state["job"]:
            widget.after_cancel(state["job"])
        state["job"] = widget.after(150, rewrap)

    if not getattr(widget, "_htk_fill_bound", False):
        widget.bind("<Configure>", on_configure, add="+")
        widget._htk_fill_bound = True
    widget._htk_fill_state = state
    render(max(300, widget.winfo_width() - margin_px) if widget.winfo_width() > 1 else 600)
    on_configure()


def install():
    """נקרא אוטומטית בייבוא. ב-Tk 9.1 ומעלה: התג האוטומטי tk_rtl_right בעדיפות הנמוכה ביותר."""
    global _installed
    if _installed or _TK < 9.1:
        return
    original_init = tkinter.Text.__init__

    def __init__(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        try:
            self.tag_configure("tk_rtl_right", justify="right")
            self.tag_lower("tk_rtl_right")
        except tkinter.TclError:
            pass

    tkinter.Text.__init__ = __init__
    _installed = True


install()


def info():
    return {
        "tk_hebrew_fix": __version__,
        "mode": MODE,
        "tk_version": str(tkinter.TkVersion),
        "platform": _SYSTEM,
        "native_bidi": NATIVE_BIDI,
        "tk_shows_hebrew": TK_SHOWS_HEBREW,
        "text_is_logical": TEXT_IS_LOGICAL,
        "tk_library_env": os.environ.get("TK_LIBRARY"),
        "frozen": bool(getattr(sys, "frozen", False)),
    }


if __name__ == "__main__":
    print(info())
