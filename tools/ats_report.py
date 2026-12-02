"""Score each extractor's text output for ATS-relevant problems.

Args: <dir with *.txt> <comma-separated keywords (from PDF metadata)> <cv .tex>
"""
import re
import sys
import unicodedata
from pathlib import Path

out_dir, keywords_arg, tex_path = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
keywords = [k.strip() for k in keywords_arg.split(",") if k.strip()]

# Expected skill lines come from the \skill{level}{name} macros in the source.
YEARS = {"1": "3", "2": "5", "3": "10", "4": "20"}
skills = [
    f"{(full or name).replace(chr(92) + '&', '&')} ({YEARS[lvl]}+ years)"
    for full, lvl, name in re.findall(r"\\skill(?:\[([^\]]*)\])?\{(\d)\}\{([^}]*)\}", tex_path.read_text())
]

m = re.search(r"\\newcommand\{\\cvreleaseurl\}\{([^}]*)\}", tex_path.read_text())
release_url = m.group(1) if m else None

ALLOWED_NON_ASCII = set("äöüÄÖÜßéèáàíóúñç’‘“”–—•◦…·")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def junk_chars(text: str) -> list[str]:
    bad = []
    for ch in text:
        if ch.isascii() and (ch.isprintable() or ch in "\n\t\f\r"):
            continue
        if ch in ALLOWED_NON_ASCII:
            continue
        cat = unicodedata.category(ch)
        if cat.startswith("Z"):  # odd spaces are harmless
            continue
        bad.append(ch)
    return bad


rows = []
problems = 0
details = []
for f in sorted(out_dir.glob("*.txt")):
    text = f.read_text(errors="replace")
    flat = norm(text)
    if not flat:
        rows.append((f.stem, "FAILED", "", "", "", "", "", "", ""))
        problems += 1
        continue
    junk = junk_chars(text) + re.findall(r"\(cid:\d+\)", text)
    skills_ok = sum(norm(s) in flat for s in skills)
    missing_kw = [k for k in keywords if norm(k) not in flat]
    url_ok = release_url is None or release_url in text  # must survive unbroken, on one line
    glued = re.findall(r"[A-Za-z]{25,}", text)  # words run together (missing spaces)
    hyphen_breaks = re.findall(r"(\w+)-\n\s*([a-z]\w*)", text)
    i_exp = flat.find("experience")
    i_skill = flat.find("language")  # page-1 sidebar heading
    if i_exp < 0 or i_skill < 0:
        order = "?"
    else:
        order = "sidebar first" if i_skill < i_exp else "main first"
    rows.append((
        f.stem,
        "ok" if not junk else f"{len(junk)} junk",
        str(len(glued)),
        "ok" if url_ok else "BROKEN",
        f"{skills_ok}/{len(skills)}",
        f"{len(keywords) - len(missing_kw)}/{len(keywords)}",
        str(len(hyphen_breaks)),
        order,
        "yes" if flat.startswith("andrea rutledge") else "no",
    ))
    problems += bool(junk or hyphen_breaks or glued or not url_ok)
    if junk or missing_kw or hyphen_breaks or glued:
        d = [f"[{f.stem}]"]
        if junk:
            d.append("  junk: " + " ".join(sorted({f"U+{ord(c):04X}" if len(c) == 1 else c for c in junk})))
        if glued:
            d.append(f"  glued words ({len(glued)}), e.g.: " + ", ".join(g[:40] for g in glued[:3]))
        if missing_kw:
            d.append("  metadata keywords not in visible text: " + ", ".join(missing_kw))
        if hyphen_breaks:
            d.append("  hyphen-split words: " + ", ".join(sorted({f"{a}-{b}" for a, b in hyphen_breaks})))
        details.append("\n".join(d))

head = ("extractor", "chars", "glued words", "release url", "skill yrs", "kw in text", "hyph.splits", "column order", "name 1st")
widths = [max(len(str(r[i])) for r in rows + [head]) for i in range(len(head))]
fmt = "  ".join(f"{{:<{w}}}" for w in widths)
print(fmt.format(*head))
print(fmt.format(*("-" * w for w in widths)))
for r in rows:
    print(fmt.format(*r))
if details:
    print()
    print("\n".join(details))
print(f"\nFull text per extractor: {out_dir}/<extractor>.txt")
sys.exit(1 if problems else 0)
