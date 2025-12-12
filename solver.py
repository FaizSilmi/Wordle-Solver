import requests
import sys
import collections

WORDLIST_URL = "https://raw.githubusercontent.com/tabatkins/wordle-list/main/words"
INITIAL_GUESS = "crane"


# 1. LOAD WORDLIST
def load_words_from_github():
    try:
        text = requests.get(WORDLIST_URL).text
        words = [
            w.strip().lower()
            for w in text.splitlines()
            if len(w.strip()) == 5
        ]
        return words
    except:
        print("Gagal mengambil wordlist dari GitHub.")
        sys.exit(1)


# 2. FEEDBACK WORDLE
def get_feedback(guess, target):
    guess = guess.lower()
    target = target.lower()
    pattern = [""] * 5

    target_chars = list(target)

    # GREEN
    for i in range(5):
        if guess[i] == target[i]:
            pattern[i] = "G"
            target_chars[i] = None

    # YELLOW / BLACK
    for i in range(5):
        if pattern[i] == "":
            g = guess[i]
            if g in target_chars:
                pattern[i] = "Y"
                idx = target_chars.index(g)
                target_chars[idx] = None
            else:
                pattern[i] = "B"

    return "".join(pattern)


# 3. FILTER KANDIDAT SESUAI FEEDBACK
def filter_candidates(candidates, guess, pattern):
    return [w for w in candidates if get_feedback(guess, w) == pattern]


# 4. HEURISTIC PEMILIHAN KATA TERBAIK
def score_word_freq(candidates, all_words):
    freq = collections.Counter()
    for w in candidates:
        for ch in set(w):
            freq[ch] += 1

    def score(word):
        s = 0
        used = set()
        for ch in word:
            if ch not in used:
                used.add(ch)
                s += freq[ch]
        return s

    return sorted(candidates, key=lambda w: (-score(w), w))

def backtracking_solve(candidates, all_words, target, path, max_depth=6):
    if len(candidates) == 1:
        return path + [candidates[0]]

    if len(path) >= max_depth:
        return None

    scored = score_word_freq(candidates, all_words)
    top_try = scored[:10]

    for guess in top_try:
        pattern = get_feedback(guess, target)
        new_candidates = filter_candidates(candidates, guess, pattern)
        if not new_candidates:
            continue

        result = backtracking_solve(
            new_candidates, all_words, target, path + [guess], max_depth
        )
        if result is not None:
            return result

    return None
