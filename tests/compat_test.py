"""בדיקת תאימות לאחור: שום דבר שעבד בגרסה קודמת לא נשבר.
  1. כל שם ציבורי (פונקציה, קבוע) מכל קובץ tests/api_X.Y.Z.json עדיין קיים, מאותו סוג.
  2. לכל פונקציה: כל הפרמטרים הישנים קיימים, באותו סדר, מאותו סוג ועם אותה ברירת מחדל.
     פרמטר חדש מותר רק אם יש לו ברירת מחדל (כדי שקריאה ישנה תמשיך לעבוד).
  3. התנהגות בסיסית שתוכנות סומכות עליה (טקסט בלי עברית לא משתנה, clean מחזיר את המקור וכו'),
     בכל אחד מארבעת המצבים.
כשמוציאים גרסה חדשה: python tests/compat_test.py --snapshot  (שומר את ה-API שלה כ-tests/api_<גרסה>.json)
"""
import glob
import inspect
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))


def current_api(h):
    api = {}
    for n in sorted(dir(h)):
        if n.startswith("_"):
            continue
        o = getattr(h, n)
        if inspect.ismodule(o):
            continue
        if callable(o):
            try:
                sig = inspect.signature(o)
            except ValueError:
                api[n] = {"kind": "callable"}
                continue
            api[n] = {"kind": "function", "params": [
                [p.name, p.kind.name, None if p.default is inspect.Parameter.empty else repr(p.default)]
                for p in sig.parameters.values()]}
        else:
            api[n] = {"kind": "value", "type": type(o).__name__}
    return api


def check_api(h):
    errors = []
    now = current_api(h)
    for path in sorted(glob.glob(os.path.join(HERE, "api_*.json"))):
        old = json.load(open(path, encoding="utf-8"))
        tag = os.path.basename(path)
        for name, o in old.items():
            n = now.get(name)
            if n is None:
                errors.append(f"{tag}: '{name}' was removed")
                continue
            if n["kind"] != o["kind"]:
                errors.append(f"{tag}: '{name}' changed kind {o['kind']} -> {n['kind']}")
                continue
            if o["kind"] != "function":
                continue
            new_params = n["params"]
            for i, (pname, pkind, pdef) in enumerate(o["params"]):
                if i >= len(new_params) or new_params[i][0] != pname:
                    errors.append(f"{tag}: {name}(): parameter '{pname}' is missing or moved")
                    break
                if new_params[i][1] != pkind or new_params[i][2] != pdef:
                    errors.append(f"{tag}: {name}(): parameter '{pname}' changed kind/default")
            for pname, pkind, pdef in new_params[len(o["params"]):]:
                if pdef is None and pkind not in ("VAR_POSITIONAL", "VAR_KEYWORD"):
                    errors.append(f"{tag}: {name}(): new parameter '{pname}' has no default (old calls break)")
    return errors


SAMPLES = ["Hello world", "12:30", "", "line1\nline2", "שלום עולם", "זריחה: 04:54:11",
           "(Y-DNA + mtDNA יחד)", "מיקום ה-SNP (ברצף) 12:30", "שורה\nLine\nשורה 2"]


def check_behaviour(h):
    errors = []
    for s in SAMPLES:
        p = h.prepare(s)
        if not h.has_hebrew(s) and p != s:
            errors.append(f"prepare changed a text without Hebrew: {s!r}")
        if p.count("\n") != s.count("\n"):
            errors.append(f"prepare changed the number of lines: {s!r}")
        if h.MODE in ("native", "embed") and h.clean(p) != s:
            errors.append(f"clean(prepare(x)) != x in mode {h.MODE}: {s!r}")
        if h.MODE == "visual" and sorted(h.clean(p).replace("\n", "")) != sorted(
                s.translate(str.maketrans("()[]{}<>", ")(][}{><")).replace("\n", "")) and \
                sorted(h.clean(p).replace("\n", "")) != sorted(s.replace("\n", "")):
            errors.append(f"visual lost or added characters: {s!r}")
        if h.prepare(["a", s]) != ["a", p]:
            errors.append("prepare(list) is not prepare of each item")
    if h.reverse is not h.prepare:
        errors.append("reverse is no longer prepare")
    if h.clean(h.RLE + "x" + h.PDF + h.RLM + h.LRM) != "x":
        errors.append("clean does not remove direction marks")
    if not h.has_hebrew("א") or h.has_hebrew("abc 123"):
        errors.append("has_hebrew changed")
    for k in ("tk_hebrew_fix", "mode", "tk_version", "platform"):
        if k not in h.info():
            errors.append(f"info() lost '{k}'")
    return errors


def main():
    if "--mode" in sys.argv:  # תהליך-בן: בדיקה במצב אחד
        os.environ["TK_HEBREW_FIX_MODE"] = sys.argv[sys.argv.index("--mode") + 1]
        import tk_hebrew_fix as h
        errs = check_behaviour(h) + check_api(h)
        print("\n".join(f"[{h.MODE}] {e}" for e in errs))
        sys.exit(1 if errs else 0)
    import tk_hebrew_fix as h
    if "--snapshot" in sys.argv:
        path = os.path.join(HERE, f"api_{h.__version__}.json")
        json.dump(current_api(h), open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("saved", path)
        return
    failed = False
    for mode in h.MODES:
        r = subprocess.run([sys.executable, __file__, "--mode", mode], capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip()
        print(f"{mode}: {'OK' if r.returncode == 0 else 'FAILED'}" + (f"\n{out}" if out else ""))
        failed |= r.returncode != 0
    if failed:
        print("\nBACKWARD COMPATIBILITY BROKEN - see CLAUDE.md / README (תאימות לאחור)")
        sys.exit(1)


if __name__ == "__main__":
    main()
