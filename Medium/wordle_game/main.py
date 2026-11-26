"""Terminal Wordle: coloured feedback with rich, streaks saved to JSON."""

import json
import random

from pathlib import Path
from rich.console import Console
from rich.text import Text


# CONSTANTS
WORDS_FILE = Path("words.txt")
STATS_FILE = Path("stats.json")

WORD_LENGTH = 5
MAX_GUESSES = 6

console = Console()


# 1. LOAD WORDS
def load_words(path):
    """Read the word file and return a list of valid 5-letter lowercase words."""

    if not path.exists():
        raise FileNotFoundError(f"Word list not found: {path}")

    words = []

    with path.open(encoding="utf-8") as handle:
        for line in handle:
            word = line.strip().lower()

            if len(word) == WORD_LENGTH and word.isalpha():
                words.append(word)

    return words


# 2. SCORE GUESS
def score_guess(guess, secret):
    """Return a list of green / yellow / grey, one entry per letter."""

    result = ["grey"] * WORD_LENGTH

    remaining = list(secret)

    # First pass: identify green letters
    for i in range(WORD_LENGTH):

        if guess[i] == secret[i]:
            result[i] = "green"
            remaining[i] = None

    # Second pass: identify yellow letters
    for i in range(WORD_LENGTH):

        if result[i] == "grey" and guess[i] in remaining:
            result[i] = "yellow"
            remaining[remaining.index(guess[i])] = None

    return result


# 3. COLOUR STYLES
STYLES = {
    "green": "bold white on green",
    "yellow": "bold black on yellow",
    "grey": "bold white on grey37",
}


# 4. RENDER GUESS
def render(guess, colours):
    """Print one row of coloured letter tiles."""

    row = Text()

    for letter, colour in zip(guess, colours):
        row.append(
            f" {letter.upper()} ",
            style=STYLES[colour]
        )

    console.print(row)


# 5. LOAD STATISTICS
def load_stats():
    """Load saved statistics or return fresh ones."""

    if STATS_FILE.exists():

        try:
            return json.loads(
                STATS_FILE.read_text(encoding="utf-8")
            )

        except json.JSONDecodeError:
            pass

    return {
        "played": 0,
        "won": 0,
        "streak": 0,
        "best_streak": 0
    }


# 6. SAVE STATISTICS
def save_stats(stats):
    """Save statistics to a JSON file."""

    STATS_FILE.write_text(
        json.dumps(stats, indent=2),
        encoding="utf-8"
    )


# 7. RECORD GAME RESULT
def record_result(stats, won):
    """Update statistics after a game."""

    stats["played"] += 1

    if won:
        stats["won"] += 1
        stats["streak"] += 1

        stats["best_streak"] = max(
            stats["best_streak"],
            stats["streak"]
        )

    else:
        stats["streak"] = 0


# 8. ASK FOR GUESS
def ask_guess(attempt, valid_words):
    """Keep asking until the player enters a valid word."""

    while True:

        guess = console.input(
            f"Guess {attempt}/{MAX_GUESSES}: "
        ).strip().lower()

        if len(guess) != WORD_LENGTH or not guess.isalpha():
            console.print("Enter exactly 5 letters.")

        elif guess not in valid_words:
            console.print("Not in the word list.")

        else:
            return guess


# 9. PLAY ONE ROUND
def play_round(words):
    """Play one complete game."""

    secret = random.choice(words)

    valid_words = set(words)

    for attempt in range(1, MAX_GUESSES + 1):

        guess = ask_guess(attempt, valid_words)

        render(
            guess,
            score_guess(guess, secret)
        )

        if guess == secret:
            return True

    console.print(
        f"The word was {secret.upper()}."
    )

    return False


# 10. MAIN FUNCTION
def main():

    words = load_words(WORDS_FILE)

    if not words:
        raise ValueError("The word list is empty or contains no valid words.")

    stats = load_stats()

    while True:

        won = play_round(words)

        record_result(stats, won)

        save_stats(stats)

        console.print(
            f"Played {stats['played']} "
            f"Won {stats['won']} "
            f"Streak {stats['streak']} "
            f"Best {stats['best_streak']}"
        )

        if console.input("Play again? (y/n): ").strip().lower() != "y":
            break


# PROGRAM ENTRY POINT
if __name__ == "__main__":
    main()