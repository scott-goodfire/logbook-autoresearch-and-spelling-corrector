"""Spelling corrector — editable.

Originally from http://norvig.com/spell-correct.html
Copyright (c) 2007-2016 Peter Norvig
MIT license: www.opensource.org/licenses/mit-license.php

This file is the one the agent edits. Everything is fair game: change the
candidate generator, the scoring function, the corpus, etc. The harness
imports `correction` and `WORDS` from this module.
"""

import re
import math
from collections import Counter

def words(text): return re.findall(r'\w+', text.lower())

WORDS = Counter(words(open('big.txt').read()))

EXTRA = set()  # supplemental vocab — only used when big.txt has no candidate
try:
    with open('/usr/share/dict/words') as _f:
        for _w in _f:
            _w = _w.strip().lower()
            if _w.isalpha() and _w not in WORDS:
                EXTRA.add(_w)
except FileNotFoundError:
    pass

def P(word, N=sum(WORDS.values())):
    "Probability of `word`."
    return WORDS[word] / N

DELETE_PENALTY = 4.0   # candidate shorter than input
INSERT_BONUS   = 1.5   # candidate longer than input (typos usually drop letters)
DIST_PENALTY   = 1.0   # log-prob cost per unit of edit distance

def length_score(orig_len, cand_len):
    if cand_len < orig_len: return -DELETE_PENALTY
    if cand_len > orig_len: return  INSERT_BONUS
    return 0.0

def correction(word):
    "Most probable spelling correction for word."
    n = len(word)
    pool = {}
    if word in WORDS: pool[word] = 0
    for w in edits1(word):
        if w in WORDS and w not in pool: pool[w] = 1
    if not pool:
        for w in edits2(word):
            if w in WORDS: pool[w] = 2
    if not pool:
        # fall back to supplemental vocab (lower confidence)
        if word in EXTRA: return word
        e1_extra = [w for w in edits1(word) if w in EXTRA]
        if e1_extra: return e1_extra[0]
        for w in edits2(word):
            if w in EXTRA: return w
        return word
    return max(pool.items(),
               key=lambda kv: math.log(WORDS[kv[0]]) + length_score(n, len(kv[0])) - DIST_PENALTY * kv[1])[0]

def candidates(word):
    "Generate possible spelling corrections for word."
    return (known([word]) or known(edits1(word)) or known(edits2(word)) or [word])

def known(words):
    "The subset of `words` that appear in the dictionary of WORDS."
    return set(w for w in words if w in WORDS)

def edits1(word):
    "All edits that are one edit away from `word`."
    letters    = 'abcdefghijklmnopqrstuvwxyz'
    splits     = [(word[:i], word[i:])    for i in range(len(word) + 1)]
    deletes    = [L + R[1:]               for L, R in splits if R]
    transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R)>1]
    replaces   = [L + c + R[1:]           for L, R in splits if R for c in letters]
    inserts    = [L + c + R               for L, R in splits for c in letters]
    return set(deletes + transposes + replaces + inserts)

def edits2(word):
    "All edits that are two edits away from `word`."
    return (e2 for e1 in edits1(word) for e2 in edits1(e1))
