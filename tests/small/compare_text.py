"""השוואת שיטות סידור טקסט מול FriBidi (הייחוס).
הפלט של כל שיטה הוא 'סדר תצוגה': התווים משמאל לימין כפי שיופיעו על המסך
כשה-Tk לא מסדר כלום (Tk 8.6 בלינוקס)."""
import ctypes, ctypes.util, sys
from cases import CASES
import big_reverse, rtl_text
from bidi import get_display

lib = ctypes.CDLL(ctypes.util.find_library("fribidi") or "libfribidi.so.0")
PAR = {"auto": 0x40, "rtl": 0x111}


def fribidi(s, base):
    n = len(s)
    src = (ctypes.c_uint32 * n)(*map(ord, s))
    out = (ctypes.c_uint32 * (n + 1))()
    pb = ctypes.c_uint32(PAR[base])
    lib.fribidi_log2vis(src, n, ctypes.byref(pb), out, None, None, None)
    return "".join(map(chr, out[:n]))


METHODS = {
    "reverse הגדול": big_reverse.reverse,
    "rtl_text.visual": rtl_text.visual,
    "python-bidi": lambda s: get_display(s),
    "python-bidi RTL": lambda s: get_display(s, base_dir="R"),
}

score = {m: [0, 0] for m in METHODS}  # [מול auto, מול rtl]
rows = []
for s in CASES:
    ref_a, ref_r = fribidi(s, "auto"), fribidi(s, "rtl")
    row = [s, ref_a, ref_r]
    for m, f in METHODS.items():
        v = f(s)
        a, r = v == ref_a, v == ref_r
        score[m][0] += a
        score[m][1] += r
        row.append((v, a, r))
    rows.append(row)

if "-v" in sys.argv:
    for row in rows:
        print("\nמקור:", row[0], "| FriBidi auto:", row[1], "| FriBidi RTL:", row[2])
        for m, (v, a, r) in zip(METHODS, row[3:]):
            mark = ("auto✓ " if a else "") + ("rtl✓" if r else "")
            print(f"   {m:16} {v}   {mark or '✗'}")
print(f"\nסה\"כ {len(CASES)} מחרוזות")
for m, (a, r) in score.items():
    print(f"{m:16}  זהה ל-FriBidi auto: {a:2}   זהה ל-FriBidi RTL: {r:2}")
