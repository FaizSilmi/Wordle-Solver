from flask import Flask, render_template, request, jsonify
from solver import (
    load_words_from_github,
    score_word_freq,
    filter_candidates,
    get_feedback,
    INITIAL_GUESS
)

app = Flask(__name__)

# State global sederhana
all_words = load_words_from_github()
candidates = all_words.copy()
step = 1
last_guess = INITIAL_GUESS

@app.route("/")
def home():
    global last_guess, candidates, step
    return render_template("index.html",
                           guess=last_guess.upper(),
                           candidates=len(candidates),
                           step=step)

@app.route("/guess", methods=["POST"])
def guess_api():
    global last_guess, candidates, step

    data = request.json
    pattern = data.get("pattern")  # e.g. "GYBBG"

    # Filter candidates
    candidates = filter_candidates(candidates, last_guess, pattern)

    if len(candidates) == 0:
        return jsonify({"error": "No candidates left!"})

    step += 1
    last_guess = score_word_freq(candidates, all_words)[0]

    return jsonify({
        "next_guess": last_guess.upper(),
        "candidates": len(candidates),
        "step": step
    })

@app.route("/notfound", methods=["POST"])
def remove_word():
    global candidates, last_guess

    if last_guess in candidates:
        candidates.remove(last_guess)

    if len(candidates) == 0:
        return jsonify({"error": "Candidates empty"})

    last_guess = score_word_freq(candidates, all_words)[0]

    return jsonify({
        "next_guess": last_guess.upper(),
        "candidates": len(candidates)
    })

@app.route("/reset", methods=["POST"])
def reset():
    global candidates, step, last_guess
    candidates = all_words.copy()
    step = 1
    last_guess = INITIAL_GUESS

    return jsonify({
        "next_guess": last_guess.upper(),
        "candidates": len(candidates),
        "step": step
    })


if __name__ == "__main__":
    app.run(debug=True)
