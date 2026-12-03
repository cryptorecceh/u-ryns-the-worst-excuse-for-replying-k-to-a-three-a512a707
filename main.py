#!/usr/bin/env python3
"""One-line excuse writer for the k-reply bounty on make.fun.

The excuse lives in sentence.txt next to this script. This program loads
that line, checks it against the bounty gate (UTF-8, exactly one line,
between 1 and 280 characters, more than blank space), and drops it into
/output/entry.txt for the judge to read.

Nothing here needs anything beyond the Python standard library, and the
program is deterministic: same sentence in, same bytes out, on every run.

Run it the way the grader does:
    python3 -P -s main.py
Or only validate, without writing anything:
    python3 main.py --check
"""

import os
import sys

LIMIT = 280


def sibling(name):
    """Resolve a file sitting next to this script, any cwd."""
    folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, name)


def load_raw():
    """Read sentence.txt as text; abort with a clear message on trouble."""
    path = sibling("sentence.txt")
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except UnicodeDecodeError:
        raise SystemExit("sentence.txt is not valid UTF-8")
    except OSError as exc:
        raise SystemExit("cannot read sentence.txt: %s" % exc)


def check_line(raw):
    """Apply the gate and return the single line, minus its newline.

    Anything off-spec ends the run with exit code 1 and a plain-language
    reason, so no bad line can ever leak into the output file.
    """
    if "\x00" in raw:
        raise SystemExit("sentence holds a NUL byte")
    # An editor's BOM or CRLF endings are framing, not content: strip
    # them before judging the line itself.
    text = raw[1:] if raw.startswith("\ufeff") else raw
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()  # the file's own trailing newline is not a 2nd line
    if len(parts) != 1:
        raise SystemExit(
            "sentence must hold exactly one line, found %d" % len(parts)
        )
    line = parts[0]
    if not line.strip():
        raise SystemExit("sentence is empty or only whitespace")
    if len(line) > LIMIT:
        raise SystemExit(
            "sentence is %d characters, over the 280 limit" % len(line)
        )
    return line


def emit(line):
    """Write the line to entry.txt and make it world-readable."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(folder, "entry.txt")
    os.makedirs(folder, exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    os.chmod(target, 0o644)  # the grader reads /output as another user
    return target


def run(argv):
    line = check_line(load_raw())
    if "--check" in argv:
        size = len(line.encode("utf-8"))
        print("OK: %d words, %d characters (%d bytes), 1 line"
              % (len(line.split()), len(line), size))
        print(line)
        return 0
    target = emit(line)
    print("wrote %s (%d characters)" % (target, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
