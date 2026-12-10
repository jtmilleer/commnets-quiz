# CommNets Quiz

Terminal quiz for ECE:3540.

## Usage

```bash
python3 quiz.py                 # all questions, shuffled
python3 quiz.py -c 3 4 -n 20    # 20 questions from chapters 3 and 4
python3 quiz.py --missed        # drill questions you've gotten wrong
python3 quiz.py --in-order --no-shuffle-options
python3 quiz.py --reset-stats
```

Type a letter (or several, e.g. `cd`, for select-all), `s` to skip, `q` to quit.
Progress is saved to `quiz_stats.json` (git-ignored).
