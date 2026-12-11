# Daily words

A small vocabulary trainer for **German, English, Spanish and Arabic at C1**. Every day it gives you a few new words, shows each one in a sentence with its meaning, usage and common word pairs, and brings older words back for review just before you would forget them.

Every card also comes with a short **Point → Reason → Example → back to the Point** model, so you practise explaining ideas simply with the new word, not only recognising it.

**Open it:** https://elwazzandar-dev.github.io/daily-words/

No account, no login, no tracking. It runs fully in the browser and works offline once it has been opened.

## Put it on your iPhone

1. Open the link above in **Safari**.
2. Tap **Share**, then **Add to Home Screen**, then **Add**.
3. Open it from the home screen. It starts like an app and works offline.

To get a daily reminder, go to **Settings → Daily reminder → Add to my calendar**. That saves a repeating calendar event with an alert, which links back to the app.

## Your progress

Progress is stored **on your device only** (browser storage). Nothing is sent anywhere. Use **Settings → Save a backup** now and then; the backup file also moves your progress to another device (**Restore a backup**).

## How it works

- **Which words:** for each language, a list of about 1,000 C1 words and phrases that are useful at work and in conversation: verbs, nouns, adjectives, connectors and set phrases, more common ones first.
- **How many:** 5 new words per language per day by default (Off, 3, 5, 8 or 10 in Settings).
- **Order:** word types take turns, and synonyms, opposites and word families are kept apart on different days, because learning them together causes mix-ups.
- **Reviews:** words come back on a schedule set by [FSRS](https://github.com/open-spaced-repetition/fsrs4anki), with a 90% recall target by default.
- **Cards** are explained in the language you are learning (C1). The translation line is English for German words and German for the other three.

The research behind these choices is summarised in [`source/RESEARCH.md`](source/RESEARCH.md).

## Cards

Full cards are pre-written and stored in `cards/<language>.json`. The first month of words (about 175 per language) is written so far; more are added over time. A word without a written card yet still appears with its meaning and the practice task.

Cards are written as plain text in `source/cards/*.txt` and checked and converted with `source/build_cards.py`:

```
#<index> <word>
f: grammar line
m: meaning (in the target language)
t: translation
c: word pair — translation | word pair — translation | ...
e: example sentence
x: example translation
a: the exact word form used in the example (becomes the gap in reviews)
u: how to use it: register, near-synonyms, differences
p: point | reason | example | back to the point
```

## Files

| Path | What it is |
| --- | --- |
| `index.html` | the whole app |
| `words/*.json` | the word lists |
| `cards/*.json` | the pre-written cards |
| `sw.js`, `manifest.webmanifest`, `icon-*.png` | offline use and home-screen install |
| `source/` | the list and card sources, build scripts and research notes |

## Licence

MIT, see [LICENSE](LICENSE).
