#!/usr/bin/env python3
"""The Worst Excuse for Replying k to a Three-Paragraph Message.

Reads the excuse (one line) from sentence.txt, shipped beside this file,
validates it against the competition gate, and writes it to
/output/entry.txt — one line and nothing else.

Pure Python standard library only. Deterministic: the same sentence goes
in, the same bytes come out, every run.

Usage (as the grader runs it):
    python3 -P -s main.py
Local check (validates without writing):
    python3 main.py --check
"""

import os
import sys

MAX_CHARS = 280


def here(*names):
    """Path beside this file, wherever the grader runs it from."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), *names)


def read_sentence():
    """Return the raw text of sentence.txt, or fail loudly."""
    path = here("sentence.txt")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = handle.read()
    except UnicodeDecodeError:
        raise SystemExit("sentence.txt is not valid UTF-8")
    except OSError as exc:
        raise SystemExit("cannot read sentence.txt: %s" % exc)
    return raw


def validate(raw):
    """Enforce the gate: UTF-8 text, exactly one line, 1-280 chars.

    Returns the line (without its trailing newline). Raises SystemExit
    with a plain message on any failure, so a bad sentence can never
    reach the output file.
    """
    if "\x00" in raw:
        raise SystemExit("sentence holds a NUL byte")
    # Tolerate a UTF-8 BOM or CRLF endings from an editor: the line the
    # judge reads is the text itself, not the file's framing.
    if raw.startswith("\ufeff"):
        raw = raw[1:]
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    lines = raw.split("\n")
    # A single trailing newline is the file's own ending, not a 2nd line.
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 1:
        raise SystemExit(
            "sentence must hold exactly one line, found %d" % len(lines)
        )
    line = lines[0]
    if not line.strip():
        raise SystemExit("sentence is empty or only whitespace")
    if len(line) > MAX_CHARS:
        raise SystemExit(
            "sentence is %d characters, over the 280 limit" % len(line)
        )
    return line


def write_entry(line):
    """Write the line to /output/entry.txt, readable by any user."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.txt")
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    # The grader reads /output as another user: 0644, always.
    os.chmod(out_path, 0o644)
    return out_path


def main(argv):
    raw = read_sentence()
    line = validate(raw)
    if "--check" in argv:
        words = len(line.split())
        nbytes = len(line.encode("utf-8"))
        print("OK: %d words, %d characters (%d bytes), 1 line"
              % (words, len(line), nbytes))
        print(line)
        return 0
    out_path = write_entry(line)
    print("wrote %s (%d characters)" % (out_path, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
