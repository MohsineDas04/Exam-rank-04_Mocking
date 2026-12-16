# 42 School — Exam Rank 04 (Python) Mock Shell

An offline, Moulinette-style mock exam environment for **42 School Rank 04 (Python)**, featuring both a timed 4-level randomized exam mode and an untimed **Complete Run** mode covering all Rank 04 subjects.

## Features

- **Standard Exam Mode (`--start_exam`)**: Picks 1 random subject from each of the 4 levels with a 3-hour timer and 25 points per level (`0` → `100`).
- **Complete Run Mode (`--complete_run`)**: Runs through all 7 Rank 04 subjects in order with **no time limit**.
- **Single Assignment Mode (`--choose-specific`)**: Lets you pick a specific assignment from the list and opens a direct single-assignment session with **no time limit**.
- **Isolated Grader (`grademe`)**: Evaluates your submission in an isolated Python subprocess with a 5-second timeout, checking official examples, edge cases, and performance/large-input cases.
- **Trace Logs**: Saves detailed Moulinette-style grading logs in `traces/` on every attempt.
- **Interactive Shell**: Run `exam` with no arguments for an interactive `examshell>` prompt.

## Project Structure

```text
exam_rank04/
├── exam.py       # Main CLI and interactive exam shell
├── subjects.py   # Definitions, briefs, signatures, and examples for all 7 subjects
├── grader.py     # Isolated Moulinette-style test runner
├── grademe       # Convenience wrapper for `exam.py --grademe`
├── .gitignore    # Excludes runtime files (rendu/, traces/, .exam_state.json, subject.txt)
└── README.md
```

## Setup

Clone the repository and make the commands available in your `PATH` (for example `~/.local/bin`):

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
chmod +x exam.py grademe
mkdir -p ~/.local/bin
ln -sf "$(pwd)/exam.py" ~/.local/bin/exam
ln -sf "$(pwd)/grademe" ~/.local/bin/grademe
```

*(Make sure `~/.local/bin` is in your `PATH`.)*

## Usage

### Start a standard 4-level timed exam (3 hours)
```bash
exam --start_exam
```

### Start an untimed Complete Run (all 7 exercises)
```bash
exam --complete_run
# or:
exam complete run
```

### Solve a single specific assignment
```bash
exam --choose-specific
# or pass a number or name directly:
exam --choose-specific 7
```

### Grade your current exercise
Write your solution in `rendu/<exercise_file>.py`, then run:
```bash
grademe
```

### Other commands
- `exam --status` — Show current progress, score, and time
- `exam --subject` — Re-print the current assignment brief
- `exam --finish` — End the current exam session
- `exam` — Launch the interactive `examshell>` prompt

## Included Subjects

| Level | Difficulty | Exercise | File |
|---|---|---|---|
| 1 | Easy | `py_array_rotation_detector` | `py_array_rotation_detector.py` |
| 1 | Medium | `py_constellation_mapper` | `py_constellation_mapper.py` |
| 2 | Easy | `py_list_intersection_finder` | `py_list_intersection_finder.py` |
| 2 | Medium | `py_merge_sorted_lists` | `py_merge_sorted_lists.py` |
| 3 | Hard | `py_palindrome_partitioner` | `py_palindrome_partitioner.py` |
| 3 | Hard | `py_package_dependency_resolver` | `py_package_dependency_resolver.py` |
| 4 | Hard | `py_sliding_window_maximum` | `py_sliding_window_maximum.py` |
