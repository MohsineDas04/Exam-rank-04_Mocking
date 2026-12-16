#!/usr/bin/env python3
"""42 School Rank 04 Python Mock Exam Shell."""

import argparse
import datetime
import json
import os
import random
import shutil
import sys
import time
from typing import Dict, Any, Optional

BASE_DIR = os.path.dirname(os.path.realpath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from subjects import SUBJECTS, Subject, subjects_by_level, get_subject_by_name
from grader import grade_submission

STATE_FILE = os.path.join(BASE_DIR, ".exam_state.json")
RENDU_DIR = os.path.join(BASE_DIR, "rendu")
TRACES_DIR = os.path.join(BASE_DIR, "traces")
SUBJECT_TXT = os.path.join(BASE_DIR, "subject.txt")
EXAM_DURATION_SECONDS = 3 * 3600  # 3 hours, standard 42 exam duration


class C:
    """ANSI color helpers."""
    ENABLED = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
    RESET = "\033[0m" if ENABLED else ""
    BOLD = "\033[1m" if ENABLED else ""
    DIM = "\033[2m" if ENABLED else ""
    RED = "\033[91m" if ENABLED else ""
    GREEN = "\033[92m" if ENABLED else ""
    YELLOW = "\033[93m" if ENABLED else ""
    BLUE = "\033[94m" if ENABLED else ""
    MAGENTA = "\033[95m" if ENABLED else ""
    CYAN = "\033[96m" if ENABLED else ""


def format_duration(seconds: int) -> str:
    seconds = max(0, int(seconds))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}h {m:02d}m {s:02d}s"


def load_state() -> Optional[Dict[str, Any]]:
    if not os.path.isfile(STATE_FILE):
        return None
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state: Dict[str, Any]) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def get_total_steps(state: Dict[str, Any]) -> int:
    return int(state.get("total_levels", len(state.get("selected", {})) or 4))


def get_score(state: Dict[str, Any]) -> int:
    total = get_total_steps(state)
    completed = min(max(0, int(state["current_level"]) - 1), total)
    return round((completed / total) * 100) if total > 0 else 0


def remaining_seconds(state: Dict[str, Any]) -> Optional[int]:
    duration = state.get("duration_seconds")
    if duration is None:
        return None
    elapsed = time.time() - state["started_at"]
    return max(0, int(duration - elapsed))


def time_display(state: Dict[str, Any]) -> str:
    rem = remaining_seconds(state)
    if rem is None:
        elapsed = int(time.time() - state["started_at"])
        return f"Unlimited (Elapsed: {format_duration(elapsed)})"
    return format_duration(rem)


def write_subject_file(subject: Subject, step: int, total_steps: int) -> None:
    lines = [
        "=" * 72,
        f"Assignment name  : {subject.name}",
        f"Progress         : {step} / {total_steps}  (Rank Level {subject.level} | Difficulty: {subject.difficulty.upper()})",
        f"Expected file    : {RENDU_DIR}/{subject.file}",
        "=" * 72,
        "",
        subject.description,
        "",
        "Function signature:",
        f"  {subject.signature}",
        "",
        "Examples:",
    ]
    for ex in subject.examples:
        lines.append(f"  >>> {ex['input']}")
        lines.append(f"  {ex['output']}")
    lines.append("")
    lines.append("=" * 72)
    with open(SUBJECT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def ensure_stub_file(subject: Subject) -> str:
    os.makedirs(RENDU_DIR, exist_ok=True)
    target = os.path.join(RENDU_DIR, subject.file)
    if not os.path.isfile(target):
        with open(target, "w", encoding="utf-8") as f:
            f.write(
                f"# 42 Exam Rank 04 - Level {subject.level}: {subject.name}\n\n"
                f"{subject.signature}\n"
                f"    pass\n"
            )
    return target


MODE_BANNER_SUBTITLES = {
    "standard": "MOCK EXAM ENVIRONMENT",
    "complete_run": "COMPLETE RUN — ALL EXERCISES (NO TIME LIMIT)",
    "single": "SINGLE ASSIGNMENT PRACTICE (NO TIME LIMIT)",
}

MODE_STATUS_LABELS = {
    "standard": "Standard Exam (4 Levels)",
    "complete_run": "Complete Run (Untimed)",
    "single": "Single Assignment (Untimed)",
}

MODE_WIN_TITLES = {
    "standard": "EXAM PASSED! — FINAL GRADE: 100 / 100",
    "complete_run": "COMPLETE RUN PASSED! — FINAL GRADE: 100 / 100",
    "single": "ASSIGNMENT PASSED! — FINAL GRADE: 100 / 100",
}


def print_banner(mode: str = "standard") -> None:
    subtitle = MODE_BANNER_SUBTITLES.get(mode, MODE_BANNER_SUBTITLES["standard"])
    print(f"{C.CYAN}{C.BOLD}")
    print("  ╔══════════════════════════════════════════════════════════════╗")
    print("  ║             42 SCHOOL — EXAM RANK 04 (PYTHON)                ║")
    print(f"  ║{subtitle:^62}║")
    print("  ╚══════════════════════════════════════════════════════════════╝")
    print(f"{C.RESET}")


def print_subject(subject: Subject, state: Dict[str, Any]) -> None:
    step = state["current_level"]
    total = get_total_steps(state)
    score = get_score(state)
    rem = remaining_seconds(state)
    mode = state.get("mode", "standard")
    is_exercise_mode = mode in ("complete_run", "single")
    time_label = "Time:" if rem is None else "Time Left:"
    step_label = "Exercise:" if is_exercise_mode else "Level:"
    rank_info = f" (Rank Level {subject.level})" if is_exercise_mode else ""

    print(f"{C.BOLD}{C.BLUE}────────────────────────────────────────────────────────────────────{C.RESET}")
    print(
        f"  {C.BOLD}{step_label}{C.RESET} {C.YELLOW}{step}/{total}{C.RESET}{rank_info}   "
        f"{C.BOLD}Score:{C.RESET} {C.GREEN}{score}/100{C.RESET}   "
        f"{C.BOLD}{time_label}{C.RESET} {C.CYAN}{time_display(state)}{C.RESET}"
    )
    print(f"  {C.BOLD}Assignment:{C.RESET} {subject.name} ({subject.difficulty})")
    print(f"  {C.BOLD}Turn in:{C.RESET}    {C.MAGENTA}{os.path.join(RENDU_DIR, subject.file)}{C.RESET}")
    print(f"  {C.BOLD}Subject:{C.RESET}    {SUBJECT_TXT}")
    print(f"{C.BOLD}{C.BLUE}────────────────────────────────────────────────────────────────────{C.RESET}\n")
    print(subject.description)
    print(f"\n{C.BOLD}Function signature:{C.RESET}")
    print(f"  {C.CYAN}{subject.signature}{C.RESET}")
    print(f"\n{C.BOLD}Examples:{C.RESET}")
    for ex in subject.examples:
        print(f"  {C.DIM}>>>{C.RESET} {ex['input']}")
        print(f"  {C.GREEN}{ex['output']}{C.RESET}")
    print(f"\n{C.DIM}When ready, run: {C.BOLD}grademe{C.RESET}")


def _init_session(selected: Dict[str, str], mode: str, duration_seconds: Optional[int]) -> int:
    if os.path.isdir(RENDU_DIR):
        shutil.rmtree(RENDU_DIR)
    os.makedirs(RENDU_DIR, exist_ok=True)
    os.makedirs(TRACES_DIR, exist_ok=True)

    total = len(selected)
    state: Dict[str, Any] = {
        "session_id": datetime.datetime.now().strftime("%Y%m%d_%H%M%S"),
        "mode": mode,
        "started_at": time.time(),
        "duration_seconds": duration_seconds,
        "total_levels": total,
        "selected": selected,
        "current_level": 1,
        "attempts": {str(i): 0 for i in range(1, total + 1)},
        "status": "in_progress",
    }
    save_state(state)

    first_subject = get_subject_by_name(selected["1"])
    write_subject_file(first_subject, 1, total)
    ensure_stub_file(first_subject)

    print_banner(mode)
    if mode == "complete_run":
        print(f"{C.GREEN}Complete Run started!{C.RESET} ({total} exercises, all Rank 04 subjects in order)")
        print(f"{C.DIM}Session ID: {state['session_id']} | Time Limit: Unlimited{C.RESET}\n")
    elif mode == "single":
        print(f"{C.GREEN}Single assignment session started!{C.RESET} ({first_subject.name})")
        print(f"{C.DIM}Session ID: {state['session_id']} | Time Limit: Unlimited{C.RESET}\n")
    else:
        print(f"{C.GREEN}New exam session started!{C.RESET} (4 levels, 1 random subject per level)")
        print(f"{C.DIM}Session ID: {state['session_id']} | Duration: 03h 00m 00s{C.RESET}\n")
    print_subject(first_subject, state)
    return 0


def _ordered_subjects() -> list[Subject]:
    return sorted(SUBJECTS, key=lambda s: (s.level, s.id))


def _resolve_subject_choice(raw: str, ordered: list[Subject]) -> Optional[Subject]:
    choice = raw.strip()
    if not choice:
        return None
    if choice.isdigit():
        idx = int(choice)
        if 1 <= idx <= len(ordered):
            return ordered[idx - 1]
        return None
    lowered = choice.lower()
    for subj in ordered:
        if subj.name.lower() == lowered or subj.file.lower() == lowered:
            return subj
    return None


def cmd_start_exam() -> int:
    grouped = subjects_by_level()
    selected = {}
    for lvl in (1, 2, 3, 4):
        chosen = random.choice(grouped[lvl])
        selected[str(lvl)] = chosen.name
    return _init_session(selected, mode="standard", duration_seconds=EXAM_DURATION_SECONDS)


def cmd_complete_run() -> int:
    ordered = _ordered_subjects()
    selected = {str(idx): subj.name for idx, subj in enumerate(ordered, 1)}
    return _init_session(selected, mode="complete_run", duration_seconds=None)


def cmd_choose_specific(choice: Optional[str] = None) -> int:
    """Start a single-assignment untimed session for a user-chosen subject."""
    ordered = _ordered_subjects()
    if choice is not None:
        subj = _resolve_subject_choice(choice, ordered)
        if subj is None:
            print(f"{C.RED}Unknown assignment:{C.RESET} {choice}")
            print(f"Choose a number from 1-{len(ordered)} or a valid assignment name.")
            return 1
        return _init_session({"1": subj.name}, mode="single", duration_seconds=None)

    print(f"\n{C.BOLD}{C.CYAN}Available Rank 04 Assignments:{C.RESET}")
    for idx, subj in enumerate(ordered, 1):
        print(
            f"  {C.YELLOW}[{idx}]{C.RESET} Level {subj.level} | "
            f"{subj.difficulty.capitalize():<6} | {C.BOLD}{subj.name}{C.RESET}"
        )
    print()

    while True:
        try:
            raw = input(f"Choose an assignment [1-{len(ordered)}] (or 'q' to cancel): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nCancelled.")
            return 1
        if not raw:
            continue
        if raw.lower() in ("q", "quit", "exit", "cancel"):
            print("Selection cancelled.")
            return 0
        subj = _resolve_subject_choice(raw, ordered)
        if subj is not None:
            return _init_session({"1": subj.name}, mode="single", duration_seconds=None)
        print(f"{C.RED}Invalid choice.{C.RESET} Enter a number (1-{len(ordered)}) or an assignment name.")


def cmd_grademe() -> int:
    state = load_state()
    if state is None:
        print(f"{C.RED}No active exam session found.{C.RESET} Run `exam --start_exam`, `exam --complete_run`, or `exam --choose-specific` first.")
        return 1

    if state["status"] == "passed":
        print(f"{C.GREEN}{C.BOLD}You have already passed this exam with 100/100!{C.RESET}")
        print("Run `exam --start_exam`, `exam --complete_run`, or `exam --choose-specific` to start a new session.")
        return 0

    if state["status"] == "failed":
        print(f"{C.RED}{C.BOLD}This exam session has already ended.{C.RESET}")
        print("Run `exam --start_exam`, `exam --complete_run`, or `exam --choose-specific` to start a new session.")
        return 1

    rem = remaining_seconds(state)
    if rem is not None and rem <= 0:
        state["status"] = "failed"
        save_state(state)
        score = get_score(state)
        print(f"{C.RED}{C.BOLD}TIME EXPIRED!{C.RESET} Final grade: {score}/100.")
        return 1

    lvl = state["current_level"]
    total = get_total_steps(state)
    subj_name = state["selected"][str(lvl)]
    subject = get_subject_by_name(subj_name)
    student_file = os.path.join(RENDU_DIR, subject.file)

    state["attempts"][str(lvl)] = state["attempts"].get(str(lvl), 0) + 1
    attempt_num = state["attempts"][str(lvl)]
    save_state(state)

    mode = state.get("mode", "standard")
    is_exercise_mode = mode in ("complete_run", "single")
    step_tag = f"Exercise {lvl}/{total} (Level {subject.level})" if is_exercise_mode else f"Level {lvl}/{total}"
    print(f"\n{C.CYAN}{C.BOLD}>>> MOULINETTE GRADING — {step_tag}: {subject.name} (Attempt #{attempt_num}){C.RESET}")
    for msg in ("Checking file...", "Compiling & loading module...", "Running test suite..."):
        print(f"  {C.DIM}{msg}{C.RESET}", flush=True)
        time.sleep(0.25)

    result = grade_submission(subject, student_file)

    os.makedirs(TRACES_DIR, exist_ok=True)
    trace_path = os.path.join(TRACES_DIR, f"trace_lvl{lvl}_attempt{attempt_num}_{subject.name}.txt")
    with open(trace_path, "w", encoding="utf-8") as tf:
        tf.write(
            f"Session: {state['session_id']}\n"
            f"Mode:    {state.get('mode', 'standard')}\n"
            f"Step:    {lvl}/{total} ({subject.name})\n"
            f"Attempt: #{attempt_num}\n"
            f"Result:  {'PASS' if result.passed else 'FAIL'}\n"
            f"Summary: {result.summary}\n"
            f"{'-' * 60}\n"
            f"{result.trace}\n"
        )

    if result.passed:
        print(f"\n  {C.GREEN}{C.BOLD}========= PASS ========={C.RESET}")
        print(f"  {C.GREEN}{result.summary}{C.RESET}")
        print(f"  {C.DIM}Trace saved: {trace_path}{C.RESET}\n")

        if lvl == total:
            state["current_level"] = total + 1
            state["status"] = "passed"
            save_state(state)
            elapsed_total = int(time.time() - state["started_at"])
            win_title = MODE_WIN_TITLES.get(mode, MODE_WIN_TITLES["standard"])
            print(f"{C.GREEN}{C.BOLD}╔══════════════════════════════════════════════════════════════╗{C.RESET}")
            print(f"{C.GREEN}{C.BOLD}║{win_title:^62}║{C.RESET}")
            print(f"{C.GREEN}{C.BOLD}╚══════════════════════════════════════════════════════════════╝{C.RESET}")
            print(f"  Total time : {format_duration(elapsed_total)}")
            for i in range(1, total + 1):
                key = str(i)
                print(f"  #{i:<2}        : {state['selected'][key]} ({state['attempts'].get(key, 0)} attempt(s))")
            print()
            return 0
        else:
            next_lvl = lvl + 1
            state["current_level"] = next_lvl
            save_state(state)
            next_subj = get_subject_by_name(state["selected"][str(next_lvl)])
            write_subject_file(next_subj, next_lvl, total)
            ensure_stub_file(next_subj)
            next_label = f"Exercise {next_lvl}/{total}" if is_exercise_mode else f"Level {next_lvl}/{total}"
            print(f"{C.YELLOW}Advancing to {next_label}...{C.RESET}\n")
            print_subject(next_subj, state)
            return 0
    else:
        print(f"\n  {C.RED}{C.BOLD}========= FAIL ========={C.RESET}")
        print(f"  {C.RED}{result.summary}{C.RESET}\n")
        for line in result.trace.splitlines():
            if line.startswith("[FAIL]") or line.startswith("  "):
                print(f"  {line}")
        print(f"\n  {C.DIM}Full trace saved: {trace_path}{C.RESET}")
        print(f"  {C.YELLOW}Fix your code in {student_file} and run `grademe` again.{C.RESET}\n")
        return 1


def cmd_status() -> int:
    state = load_state()
    if state is None:
        print("No active exam session. Run `exam --start_exam`, `exam --complete_run`, or `exam --choose-specific` to begin.")
        return 0

    total = get_total_steps(state)
    lvl = min(state["current_level"], total)
    score = get_score(state)
    mode = state.get("mode", "standard")
    mode_label = MODE_STATUS_LABELS.get(mode, MODE_STATUS_LABELS["standard"])

    print(f"\n{C.BOLD}Exam Session:{C.RESET} {state['session_id']}  |  {C.BOLD}Mode:{C.RESET} {mode_label}  |  {C.BOLD}Status:{C.RESET} {state['status']}")
    print(f"{C.BOLD}Score:{C.RESET} {score}/100  |  {C.BOLD}Time:{C.RESET} {time_display(state)}\n")
    for l in range(1, total + 1):
        s_name = state["selected"][str(l)]
        subj = get_subject_by_name(s_name)
        att = state["attempts"].get(str(l), 0)
        if l < state["current_level"]:
            mark = f"{C.GREEN}[PASS]{C.RESET}"
        elif l == state["current_level"] and state["status"] == "in_progress":
            mark = f"{C.YELLOW}[CURR]{C.RESET}"
        else:
            mark = f"{C.DIM}[LOCK]{C.RESET}"
        label = f"#{l} (L{subj.level})" if mode in ("complete_run", "single") else f"Level {l}"
        print(f"  {label:<8}: {mark} {s_name:<32} (attempts: {att})")
    if state["status"] == "in_progress":
        curr_subj = get_subject_by_name(state["selected"][str(lvl)])
        print(f"\n  Active file: {os.path.join(RENDU_DIR, curr_subj.file)}")
    print()
    return 0


def cmd_subject() -> int:
    state = load_state()
    if state is None or state["status"] != "in_progress":
        print("No active exam level. Run `exam --start_exam`, `exam --complete_run`, or `exam --choose-specific` to start.")
        return 1
    lvl = state["current_level"]
    subject = get_subject_by_name(state["selected"][str(lvl)])
    print_subject(subject, state)
    return 0


def cmd_finish() -> int:
    state = load_state()
    if state is None:
        print("No active exam session.")
        return 0
    if state["status"] == "in_progress":
        state["status"] = "failed"
        save_state(state)
    score = get_score(state)
    print(f"Exam finished. Final score: {score}/100.")
    return 0


def interactive_shell() -> int:
    state = load_state()
    if state is None:
        print_banner()
        print(f"{C.BOLD}Choose a mode or run a command:{C.RESET}")
        print("  start_exam      - Standard 4-level exam (1 random per level, 3h timer)")
        print(f"  complete run    - All {len(SUBJECTS)} Rank 04 exercises in one run (no time limit)")
        print("  choose-specific - Pick a single assignment from the list to solve\n")
    else:
        cmd_status()

    print(f"{C.DIM}Type 'help' for commands (start_exam, complete run, choose-specific, grademe, status, subject, finish, exit).{C.RESET}")
    while True:
        try:
            raw = input(f"{C.BOLD}examshell>{C.RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not raw:
            continue
        cmd = " ".join(raw.lower().split())
        if cmd in ("exit", "quit", "q"):
            break
        elif cmd == "grademe":
            cmd_grademe()
        elif cmd == "status":
            cmd_status()
        elif cmd == "subject":
            cmd_subject()
        elif cmd == "start_exam":
            cmd_start_exam()
        elif cmd in ("complete run", "complete_run", "complete-run"):
            cmd_complete_run()
        elif cmd in ("choose-specific", "choose_specific", "choose specific"):
            cmd_choose_specific()
        elif cmd == "finish":
            cmd_finish()
            break
        elif cmd == "help":
            print("  start_exam      - Reset and start a new 4-level timed exam")
            print(f"  complete run    - Start an untimed run of all {len(SUBJECTS)} Rank 04 exercises")
            print("  choose-specific - Choose one specific assignment for a single-assignment session")
            print("  grademe         - Grade the current submission")
            print("  subject         - Display current assignment")
            print("  status          - Show exam progress, score, and time")
            print("  finish          - End current exam session")
            print("  exit            - Leave examshell (session stays saved)")
        else:
            print(f"Unknown command: {raw}. Type 'help' for available commands.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="exam",
        description="42 School Rank 04 Python Mock Exam",
    )
    parser.add_argument("--start_exam", "-start_exam", action="store_true", help="Start a new 4-level mock exam (3h timer)")
    parser.add_argument(
        "--complete_run", "--complete-run", "-complete_run",
        action="store_true",
        help=f"Start a complete run through all {len(SUBJECTS)} exercises with no time limit",
    )
    parser.add_argument(
        "--choose-specific", "--choose_specific", "-choose-specific", "-choose_specific",
        action="store_true",
        help="Choose a specific assignment from a list for a single-assignment session",
    )
    parser.add_argument("--grademe", action="store_true", help="Grade current level submission")
    parser.add_argument("--status", action="store_true", help="Show current exam status")
    parser.add_argument("--subject", action="store_true", help="Show current level subject")
    parser.add_argument("--finish", action="store_true", help="End current exam session")
    parser.add_argument(
        "action",
        nargs="*",
        help="Optional subcommand: start_exam | complete run | complete_run | choose-specific | grademe | status | subject | finish",
    )

    args = parser.parse_args()
    joined_action = "_".join(a.lower() for a in args.action).replace("-", "_") if args.action else ""

    if args.start_exam or joined_action == "start_exam":
        return cmd_start_exam()
    if args.complete_run or joined_action == "complete_run":
        return cmd_complete_run()
    if args.choose_specific:
        if len(args.action) > 1:
            parser.error("Expected at most one assignment choice with --choose-specific")
        return cmd_choose_specific(args.action[0] if args.action else None)
    if joined_action == "choose_specific":
        return cmd_choose_specific()
    if args.grademe or joined_action == "grademe":
        return cmd_grademe()
    if args.status or joined_action == "status":
        return cmd_status()
    if args.subject or joined_action == "subject":
        return cmd_subject()
    if args.finish or joined_action == "finish":
        return cmd_finish()
    if joined_action:
        parser.error(f"Unknown action: {' '.join(args.action)}")

    return interactive_shell()


if __name__ == "__main__":
    sys.exit(main())
