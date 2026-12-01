import re
def reverse(text, for_title = False):
    BRACKETS_MAP = str.maketrans({
        '(': ')', ')': '(', 
        '[': ']', ']': '[', 
        '{': '}', '}': '{', 
        '<': '>', '>': '<'
    })

    if False:
        return text

    if isinstance(text, (list, tuple)):
        return [reverse(item) for item in text]

    if not isinstance(text, str):
        return text

    # מספרים שלמים/עשרוניים, מילים באנגלית עם נקודות או קווים
    pattern = re.compile(r'\d+(\.\d+)?|[A-Za-z0-9]+(?:[.\-][A-Za-z0-9]+)*')
    lines = text.splitlines(keepends=True)
    result_lines = []

    for line in lines:
        has_newline = line.endswith("\n")
        line_content = line.rstrip("\n")
        segments = []
        idx = 0

        while idx < len(line_content):
            match = pattern.match(line_content, idx)
            if match:
                segments.append(match.group())
                idx = match.end()
            else:
                char = line_content[idx]
                if char == " ":
                    segments.append(char)
                else:
                    segments.append(char.translate(BRACKETS_MAP))
                idx += 1

        # הפוך רק רצפים של עברית/סימנים
        new_segments = []
        buffer = ""
        for seg in segments:
            if re.fullmatch(r'[A-Za-z0-9.\- ]+', seg):
                if buffer:
                    new_segments.append(buffer[::-1])
                    buffer = ""
                new_segments.append(seg)
            else:
                buffer += seg
        if buffer:
            new_segments.append(buffer[::-1])

        # הפוך את סדר הרצפים של rtl בלבד
        new_line = "".join(reversed(new_segments))
        if has_newline:
            new_line += "\n"
        result_lines.append(new_line)

    return "".join(result_lines)
