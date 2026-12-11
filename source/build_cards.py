"""Build pre-written cards: cards-src/<lang>-*.txt -> cards/<lang>.json

These cards let the app run on its own website, with no Claude login. Inside Claude the
app writes the cards live, so cards/ is only used by the open (GitHub Pages) version.

One card per block, blocks separated by a blank line:

    #560 schlüssig                      index in words/<lang>.json, then the headword as learned
    f: grammar line
    m: meaning (in the language itself, C1)
    t: translation (English for German, German for the others)
    c: combination — translation | combination — translation | combination — translation
    e: example sentence
    x: example translation
    a: the exact form of the word used in the example (it becomes the gap in the quiz)
    u: usage note
    p: point | reason | example | back to the point
"""
import json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
KEYS = {"f": "forms", "m": "meaning", "t": "translation", "c": "collocations", "e": "example",
        "x": "example_tr", "a": "answer", "u": "usage", "p": "prep"}
ARTICLES = re.compile(r"^(der|die|das|el|la|los|las|lo)\s+", re.I)


def bare(w):
    w = unicodedata.normalize("NFC", w).lower().strip()
    w = "".join(ch for ch in w if not ("ً" <= ch <= "ْ" or ch == "ٰ"))
    return ARTICLES.sub("", w)


def parse(lang, words):
    cards, problems = {}, []
    files = sorted((ROOT / "cards-src").glob(f"{lang}-*.txt"))
    for f in files:
        for block in re.split(r"\n\s*\n", f.read_text(encoding="utf-8").strip()):
            lines = [l.rstrip() for l in block.splitlines() if l.strip() and not l.startswith("//")]
            if not lines:
                continue
            m = re.match(r"#(\d+)\s+(.+)", lines[0])
            if not m:
                problems.append(f"{f.name}: block without '#index word': {lines[0][:40]}")
                continue
            i, head = int(m.group(1)), m.group(2).strip()
            where = f"{f.name} #{i} {head}"
            if i >= len(words):
                problems.append(f"{where}: index out of range")
                continue
            if bare(head) != bare(words[i][0]) and bare(words[i][0]) not in bare(head):
                problems.append(f"{where}: headword does not match list word '{words[i][0]}'")
            c = {"word": head}
            for line in lines[1:]:
                k, _, v = line.partition(":")
                k = k.strip()
                if k not in KEYS:
                    problems.append(f"{where}: unknown line '{line[:30]}'")
                    continue
                c[KEYS[k]] = v.strip()
            missing = [n for n in KEYS.values() if not c.get(n)]
            if missing:
                problems.append(f"{where}: missing {', '.join(missing)}")
                continue
            col = [x.strip() for x in c["collocations"].split(" | ") if x.strip()]
            prep = [x.strip() for x in c["prep"].split(" | ")]
            if len(col) < 2:
                problems.append(f"{where}: needs 3 combinations")
            if len(prep) != 4:
                problems.append(f"{where}: p needs 4 parts, has {len(prep)}")
                continue
            if c["answer"] not in c["example"]:
                problems.append(f"{where}: answer '{c['answer']}' not in example")
                continue
            c["collocations"] = col
            c["prep"] = dict(zip(("point", "reason", "example", "back"), prep))
            c["cloze"] = c["example"].replace(c["answer"], "___", 1)
            c["prep_tr"] = ""
            if i in cards:
                problems.append(f"{where}: written twice")
            cards[i] = c
    return cards, problems


def main():
    (ROOT / "cards").mkdir(exist_ok=True)
    bad = False
    for lang in ("de", "en", "es", "ar"):
        words = json.loads((ROOT / "words" / f"{lang}.json").read_text(encoding="utf-8"))
        cards, problems = parse(lang, words)
        for p in problems:
            print("  !", p)
        bad = bad or bool(problems)
        out = {str(i): cards[i] for i in sorted(cards)}
        (ROOT / "cards" / f"{lang}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{lang}: {len(cards)} cards")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
