"""Write each `expr` in the cel-conformance simple tests to its own file.

Usage: extract-conformance.py TESTDATA_DIR OUT_DIR

Expressions containing a NUL byte are skipped: tree-sitter's lexer never
matches NUL inside a token, so they cannot parse.
"""

import codecs
import pathlib
import re
import sys
import warnings

# Text-format escapes that Python lacks (\U, \?) are kept as written; CEL
# reads them the same way.
warnings.simplefilter("ignore", DeprecationWarning)

LITERAL = r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\''
EXPR = re.compile(r"^\s*expr:\s*((?:(?:%s)\s*)+)" % LITERAL, re.M)

src, out = map(pathlib.Path, sys.argv[1:3])
out.mkdir(parents=True, exist_ok=True)
written = skipped = 0
for path in sorted(src.glob("*.textproto")):
    for i, match in enumerate(EXPR.finditer(path.read_text())):
        parts = re.findall(LITERAL, match.group(1))
        expr = b"".join(codecs.escape_decode(p[1:-1].encode())[0] for p in parts)
        if b"\0" in expr:
            skipped += 1
            continue
        (out / f"{path.stem}_{i:04d}.cel").write_bytes(expr)
        written += 1
print(f"wrote {written} expressions, skipped {skipped} with NUL", file=sys.stderr)
