#!/usr/bin/env python3
"""Rep through the ComNet question bank (accepted questions only).

Usage:
  python3 quiz.py                 # all questions, shuffled
  python3 quiz.py -c 3 4          # only chapters 3 and 4
  python3 quiz.py -n 20           # 20 random questions
  python3 quiz.py --missed        # only questions you've gotten wrong before
  python3 quiz.py --in-order      # don't shuffle
  python3 quiz.py --no-shuffle-options
  python3 quiz.py --reset-stats

While answering: type the letter(s) (e.g. "b" or "cd" for select-all),
"s" to skip, "q" to quit.
"""
import argparse
import json
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUESTIONS = HERE / "questions.json"
STATS = HERE / "quiz_stats.json"

if os.name == "nt":
    os.system("")  # turns on ANSI color support in the Windows console
try:
    sys.stdout.reconfigure(errors="replace")  # don't crash on characters the console can't show
except AttributeError:
    pass

GREEN, RED, DIM, BOLD, RESET = "\033[32m", "\033[31m", "\033[2m", "\033[1m", "\033[0m"


def load_stats():
    try:
        return json.loads(STATS.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_stats(stats):
    STATS.write_text(json.dumps(stats, indent=2), encoding="utf-8")


def ask(q, shuffle_options):
    letters = "ABCD"
    orig = list(q["options"].items())  # [(orig_letter, text)]
    if shuffle_options:
        random.shuffle(orig)
    # map displayed letter -> original letter
    shown = {letters[i]: o for i, (o, _) in enumerate(orig)}
    correct = {d for d, o in shown.items() if o in q["answer"]}

    print(f"\n{DIM}[{q['id']}]{RESET} {BOLD}{q['question']}{RESET}")
    for i, (_, text) in enumerate(orig):
        print(f"  {letters[i]}) {text}")
    multi = len(correct) > 1 or "select all" in q["question"].lower()
    prompt = "Answer (letters, e.g. 'cd')" if multi else "Answer"

    while True:
        raw = input(f"{prompt} [s=skip, q=quit]: ").strip().upper().replace(",", "").replace(" ", "")
        if raw == "Q":
            return "quit"
        if raw == "S":
            print(f"{DIM}Answer: {', '.join(sorted(correct))}{RESET}")
            if q.get("explanation"):
                print(f"{DIM}{q['explanation']}{RESET}")
            return "skip"
        if raw and set(raw) <= set(letters):
            break
        print("Enter A-D.")

    ok = set(raw) == correct
    if ok:
        print(f"{GREEN}Correct!{RESET}")
    else:
        print(f"{RED}Wrong.{RESET} Correct answer: {', '.join(f'{c}) {dict(orig)[shown[c]]}' for c in sorted(correct))}")
    if q.get("explanation"):
        print(f"{DIM}{q['explanation']}{RESET}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--chapters", nargs="+", help="chapter numbers to include, e.g. 1 3 8")
    ap.add_argument("-n", "--num", type=int, help="number of questions")
    ap.add_argument("--missed", action="store_true", help="only questions you've missed before")
    ap.add_argument("--in-order", action="store_true", help="don't shuffle question order")
    ap.add_argument("--no-shuffle-options", action="store_true", help="keep A-D in original order")
    ap.add_argument("--reset-stats", action="store_true", help="clear saved history")
    args = ap.parse_args()

    if args.reset_stats:
        STATS.unlink(missing_ok=True)
        print("Stats cleared.")
        return

    qs = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    stats = load_stats()

    if args.chapters:
        want = {f"Chapter {c}" for c in args.chapters}
        qs = [q for q in qs if q["chapter"] in want]
    if args.missed:
        qs = [q for q in qs if stats.get(q["id"], {}).get("wrong", 0) > stats.get(q["id"], {}).get("right_streak", 0)]
    if not args.in_order:
        random.shuffle(qs)
    if args.num:
        qs = qs[: args.num]
    if not qs:
        print("No questions match.")
        return

    print(f"{len(qs)} questions. Good luck!")
    right = answered = 0
    missed = []
    try:
        for i, q in enumerate(qs, 1):
            print(f"\n{DIM}--- {i}/{len(qs)} ---{RESET}")
            res = ask(q, not args.no_shuffle_options)
            if res == "quit":
                break
            if res == "skip":
                continue
            answered += 1
            s = stats.setdefault(q["id"], {"right": 0, "wrong": 0, "right_streak": 0})
            if res:
                right += 1
                s["right"] += 1
                s["right_streak"] += 1
            else:
                s["wrong"] += 1
                s["right_streak"] = 0
                missed.append(q["id"])
            save_stats(stats)
    except (KeyboardInterrupt, EOFError):
        print()

    if answered:
        print(f"\n{BOLD}Score: {right}/{answered} ({100 * right / answered:.0f}%){RESET}")
    if missed:
        print("Missed: " + ", ".join(missed))
        print("Run with --missed to drill these.")


if __name__ == "__main__":
    main()
