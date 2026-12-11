"""Build the 4 word lists: src/<lang>.txt -> words/<lang>.json

Each line: word|pos|gloss|tag  (tag = keep-apart group: words sharing a tag never land on the same day)
Keeps the first occurrence of each word and trims to 1000 by cutting the rarest words of each word type in proportion.
"""
import json, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
TARGET = 1000

DROP = {}   # word -> skip, per language: {"es": {"..."}}
FIX = {}    # (lang, word) -> [word, pos, gloss, tag]

FN = {"prep", "conj", "det", "pron", "part", "int"}

# Opposites go in one keep-apart group too (viable / inviable, rise / decline):
# research found opposites learned on the same day get mixed up like synonyms.
OPPOSITE = {
    "impossible": "possible", "unimportant": "important", "decline": "rise",
    "reduce": "increase", "decrease": "increase", "weak": "strong", "bad": "good",
    "unclear": "clear", "hidden": "clear", "hide": "show", "slow": "fast",
    "small": "big", "short": "long", "unfair": "fair", "certain": "doubt",
    "disagree": "agree", "rare": "common", "old": "new", "stop": "start",
    "finish": "start", "hard": "easy", "shallow": "thorough", "loose": "strict",
    "lazy": "effort", "contradiction": "logic", "wrong": "right", "lack": "many",
    "risk": "careful", "worse": "improve", "differ": "same", "ignore": "care",
    "refuse": "accept", "omit": "include", "remove": "include", "distort": "honest",
    "cheat": "honest", "complex": "simple",
}


def bucket(pos):
    # same word types as the app's daily picker
    if pos in FN:
        return "fn"
    if pos.startswith("n") and pos != "num":
        return "n"
    return pos if pos in ("v", "adj", "adv", "phr") else "other"


def trim(rows, target):
    """Cut to target by dropping the last (rarest) words of every word type in proportion,
    so the mix of verbs, nouns, adjectives and phrases stays as written."""
    extra = len(rows) - target
    if extra <= 0:
        return rows
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(bucket(r[1]), []).append(i)
    cut = {b: int(extra * len(ix) / len(rows)) for b, ix in groups.items()}
    left = extra - sum(cut.values())
    for b in sorted(groups, key=lambda b: -len(groups[b]))[:left]:
        cut[b] += 1
    drop = set()
    for b, ix in groups.items():
        drop.update(ix[len(ix) - cut[b]:] if cut[b] else [])
    return [r for i, r in enumerate(rows) if i not in drop]


def key(word):
    # compare without Arabic vowel marks / case, so the same word written twice is caught
    w = unicodedata.normalize("NFC", word).lower()
    return "".join(ch for ch in w if not ("ً" <= ch <= "ْ" or ch == "ٰ"))


def build(lang):
    seen, out, dups = set(), [], []
    for raw in (ROOT / "src" / f"{lang}.txt").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        parts += [""] * (4 - len(parts))
        word, pos, gloss, tag = parts[:4]
        if (lang, word) in FIX:
            word, pos, gloss, tag = FIX[(lang, word)]
        if word in DROP.get(lang, set()):
            continue
        k = (key(word), bucket(pos))   # a verb and its noun can share letters (تَصَوَّرَ / تَصَوُّر)
        if k in seen:
            dups.append(word)
            continue
        seen.add(k)
        out.append([word, pos, gloss, OPPOSITE.get(tag, tag)])
    return out, dups


def main():
    (ROOT / "words").mkdir(exist_ok=True)
    ok = True
    for lang in ("de", "en", "es", "ar"):
        rows, dups = build(lang)
        n = len(rows)
        status = "OK" if n >= TARGET else f"SHORT by {TARGET - n}"
        if n < TARGET:
            ok = False
        print(f"{lang}: {n} unique ({len(dups)} duplicates removed) -> {status}")
        rows = trim(rows, TARGET)
        (ROOT / "words" / f"{lang}.json").write_text(
            "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", encoding="utf-8")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
