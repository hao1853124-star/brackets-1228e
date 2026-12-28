"""For each input line, print true when its brackets balance.

Only the six ASCII bracket bytes count; every other byte of the line
is ignored.  A line ends at an LF and nowhere else, so the file is
split on LF bytes alone and a trailing empty line is kept.
"""

import os

OPENING_TO_CLOSING = {40: 41, 91: 93, 123: 125}  # ( ) [ ] { }
CLOSING_BYTES = frozenset(OPENING_TO_CLOSING.values())
# Deleting every byte that is neither a bracket nor an LF, in one
# C-speed translate pass, leaves exactly the bytes the checker reads.
# UTF-8 continuation bytes are all >= 128, so no multibyte character
# can be mistaken for an ASCII bracket.
DELETE_NON_BRACKETS = bytes(
    byte for byte in range(256) if byte not in b"()[]{}" and byte != 10
)


def line_is_balanced(line):
    # ``line`` holds brackets only.  An odd count can never balance.
    if len(line) % 2:
        return False
    # Repeatedly deleting neighbouring matched pairs (C-speed replace)
    # empties exactly the balanced lines; deep nests shrink from the
    # middle each pass and never touch the Python stack.  A pass that
    # deletes nothing while bytes remain proves the line unbalanced,
    # so fall through to the explicit stack only for short leftovers
    # where it is cheaper than another replace sweep.
    while len(line) > 64:
        reduced = (
            line.replace(b"()", b"").replace(b"[]", b"").replace(b"{}", b"")
        )
        if len(reduced) == len(line):
            return False
        line = reduced
        if len(line) % 2:
            return False
    waiting_for = []
    for byte in line:
        closing = OPENING_TO_CLOSING.get(byte)
        if closing is not None:
            waiting_for.append(closing)
        elif byte in CLOSING_BYTES:
            if not waiting_for or waiting_for.pop() != byte:
                return False
    return not waiting_for


def split_lines(data):
    if not data:
        return []
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        lines.pop()
    return lines


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(name for name in os.listdir(input_dir) if name.endswith(".in"))
    if not names:
        raise SystemExit("no input file found")
    case_name = names[0]
    with open(os.path.join(input_dir, case_name), "rb") as handle:
        data = handle.read()
    # A file that is only a final LF still holds one empty line, and a
    # file ending in two LFs ends with an empty line: filtering first
    # and splitting second keeps both, because LFs survive the filter.
    filtered = data.translate(None, DELETE_NON_BRACKETS)
    answers = [
        b"true" if line_is_balanced(line) else b"false"
        for line in split_lines(filtered)
    ]
    os.makedirs(output_dir, exist_ok=True)
    output_name = case_name[:-3] + ".out"
    with open(os.path.join(output_dir, output_name), "wb") as handle:
        if answers:
            handle.write(b"\n".join(answers) + b"\n")


if __name__ == "__main__":
    main()
