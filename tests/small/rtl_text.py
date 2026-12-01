"""
rtl_text.py - show Hebrew (right-to-left) text correctly in tkinter on Windows.

Tk 9.1 on Windows shapes Hebrew letters, but when a line mixes Hebrew with
English words, numbers or brackets, the parts come out in the wrong order.
(On Linux Tk 9.1 already does this correctly.)

What Tk 9.1 on Windows does: it splits the line into pieces (Hebrew words,
English words, numbers, punctuation), draws every Hebrew piece right-to-left
(letters reversed), but puts the pieces one after the other from left to
right, in the order they are written.

The fix here: find the final visual order of the line ourselves (a small
version of the Unicode Bidirectional Algorithm, for a right-to-left line),
then give Tk the runs in that visual order, each Hebrew run in its normal
(logical) order and fenced by LRM marks, so Tk reverses exactly that run and
nothing else.

    for_tk(text)      -> text for a Tk widget (label, button, frame title)
    for_native(text)  -> text for a native Windows window (title, message box):
                         Windows handles the order itself, it only needs to be
                         told that the line is right-to-left (RLE ... PDF)
    visual(text)      -> the visual order of one right-to-left line (for tests)
"""

import sys

LRM, RLE, PDF = "\u200e", "\u202b", "\u202c"

_MIRROR = {"(": ")", ")": "(", "[": "]", "]": "[", "{": "}", "}": "{",
           "<": ">", ">": "<", "«": "»", "»": "«"}


def _bidi_class(c):
    o = ord(c)
    if 0x0590 <= o <= 0x05FF or 0xFB1D <= o <= 0xFB4F or c == "‏":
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
    if c.isalpha() or c == "‎":
        return "L"
    return "ON"


def visual(line):
    """Visual (left-to-right display) order of one right-to-left line."""
    n = len(line)
    if n == 0:
        return line
    t = [_bidi_class(c) for c in line]

    # W4: a single ES between two EN, or a single CS between two EN -> EN
    for i in range(1, n - 1):
        if t[i] in ("ES", "CS") and t[i - 1] == "EN" and t[i + 1] == "EN":
            t[i] = "EN"
    # W5: a sequence of ET next to EN -> EN
    i = 0
    while i < n:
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
    # W6: what is left of ES, ET, CS -> other neutral
    t = ["ON" if x in ("ES", "ET", "CS") else x for x in t]
    # W7: EN after a left-to-right letter (start of line counts as R) -> L
    last_strong = "R"
    for i in range(n):
        if t[i] in ("L", "R"):
            last_strong = t[i]
        elif t[i] == "EN" and last_strong == "L":
            t[i] = "L"
    # N1/N2: neutrals take the direction around them (EN counts as R), else R
    def strong(x):
        return "R" if x in ("R", "EN") else ("L" if x == "L" else None)
    i = 0
    while i < n:
        if t[i] in ("WS", "ON"):
            j = i
            while j < n and t[j] in ("WS", "ON"):
                j += 1
            before = strong(t[i - 1]) if i > 0 else "R"
            after = strong(t[j]) if j < n else "R"
            d = before if before == after else "R"
            for k in range(i, j):
                t[k] = d
            i = j
        else:
            i += 1
    # I2: levels on a right-to-left line: R -> 1, L and EN -> 2
    levels = [1 if x == "R" else 2 for x in t]
    chars = list(line)
    # L4: mirror brackets that end up right-to-left
    for i in range(n):
        if levels[i] == 1 and chars[i] in _MIRROR:
            chars[i] = _MIRROR[chars[i]]
    # L2: reverse runs of level 2, then the whole line
    i = 0
    while i < n:
        if levels[i] == 2:
            j = i
            while j < n and levels[j] == 2:
                j += 1
            chars[i:j] = chars[i:j][::-1]
            i = j
        else:
            i += 1
    return "".join(chars[::-1])


def _has_rtl(s):
    return any(_bidi_class(c) == "R" for c in s)


def tk_windows_line(line):
    """One line prepared for Tk 9.1 on Windows (see the explanation above)."""
    v = visual(line)
    out = []
    i, n = 0, len(v)
    while i < n:
        if _bidi_class(v[i]) == "R":
            # a Hebrew run in the visual line: Hebrew letters, and spaces between them.
            # (Tk on Windows draws punctuation such as - ( ) , as separate pieces,
            # so punctuation always stays outside the run.)
            j = i + 1
            last_r = i
            while j < n:
                c = _bidi_class(v[j])
                if c == "R":
                    last_r = j
                elif c != "WS":
                    break
                j += 1
            run = v[i:last_r + 1]
            # back to logical order; Tk will reverse it again
            run = run[::-1]
            out.append(LRM + run + LRM)
            i = last_r + 1
        else:
            out.append(v[i])
            i += 1
    return "".join(out)


def for_tk(text, tk_version=9.1, platform=None):
    """Text for a Tk widget. Changed only on Windows, and only lines with Hebrew.
    Tk 9.1 and later: the method above. Older Tk (8.6): Windows itself orders
    the line, it only needs RLE ... PDF to know that the line is right-to-left."""
    if (platform or sys.platform) != "win32":
        return text
    if tk_version < 9.1:
        return for_native(text, platform="win32")
    return "\n".join(tk_windows_line(x) if _has_rtl(x) else x for x in text.split("\n"))


def for_native(text, platform=None):
    """Text for a native Windows window (window title, message box)."""
    if (platform or sys.platform) != "win32":
        return text
    return "\n".join(RLE + x + PDF if _has_rtl(x) else x for x in text.split("\n"))
