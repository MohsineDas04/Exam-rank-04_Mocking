"""Isolated Moulinette-style grader for Rank 04 Python exam exercises."""

import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from typing import List, Tuple

from subjects import Subject


@dataclass
class GradeResult:
    passed: bool
    summary: str
    passed_count: int
    total_count: int
    trace: str
    elapsed_ms: int


# Self-contained test runner script executed inside an isolated subprocess.
# Reads JSON payload from stdin: {"student_file": ..., "subject_name": ...}
# Outputs JSON result on stdout.
_RUNNER_CODE = r'''
import collections
import heapq
import importlib.util
import io
import json
import random
import sys
import time
import traceback
from contextlib import redirect_stdout, redirect_stderr

def load_student_module(path):
    spec = importlib.util.spec_from_file_location("student_submission", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def ref_array_rotation_detector(arr1, arr2):
    if len(arr1) != len(arr2):
        return False
    if not arr1:
        return True
    n = len(arr1)
    for i in range(n):
        if arr1[i:] + arr1[:i] == arr2:
            return True
    return False

def ref_constellation_mapper(stars, dim):
    if dim <= 0:
        return []
    grid = [["."] * dim for _ in range(dim)]
    for r, c in stars:
        if 0 <= r < dim and 0 <= c < dim:
            grid[r][c] = "*"
    return ["".join(row) for row in grid]

def ref_list_intersection_finder(lists):
    if not lists or any(len(lst) == 0 for lst in lists):
        return []
    common = set(lists[0])
    for lst in lists[1:]:
        common &= set(lst)
    return sorted(common)

def ref_merge_sorted_lists(lists):
    res = []
    for lst in lists:
        res.extend(lst)
    res.sort()
    return res

def ref_palindrome_partitioner(s):
    n = len(s)
    if n <= 1:
        return 0
    is_pal = [[False] * n for _ in range(n)]
    cuts = list(range(n))
    for end in range(n):
        min_cut = end
        for start in range(end + 1):
            if s[start] == s[end] and (end - start <= 2 or is_pal[start + 1][end - 1]):
                is_pal[start][end] = True
                min_cut = 0 if start == 0 else min(min_cut, cuts[start - 1] + 1)
        cuts[end] = min_cut
    return cuts[n - 1]

def ref_package_dependency_resolver(packages):
    if not packages:
        return []
    valid = set(packages.keys())
    in_degree = {pkg: 0 for pkg in valid}
    dependents = {pkg: [] for pkg in valid}
    for pkg, deps in packages.items():
        seen_deps = set()
        for d in deps:
            if d == pkg:
                return []
            if d in valid and d not in seen_deps:
                seen_deps.add(d)
                dependents[d].append(pkg)
                in_degree[pkg] += 1
    q = collections.deque(sorted([p for p, deg in in_degree.items() if deg == 0]))
    order = []
    while q:
        curr = q.popleft()
        order.append(curr)
        next_ready = []
        for dep_pkg in dependents[curr]:
            in_degree[dep_pkg] -= 1
            if in_degree[dep_pkg] == 0:
                next_ready.append(dep_pkg)
        for nxt in sorted(next_ready):
            q.append(nxt)
    return order if len(order) == len(valid) else []

def validate_topo_order(packages, got):
    if not isinstance(got, list):
        return False, f"Expected list, got {type(got).__name__}"
    expected_ref = ref_package_dependency_resolver(packages)
    if not expected_ref:
        if got == []:
            return True, ""
        return False, f"Expected [] (cycle or empty), got {got!r}"
    if len(got) != len(packages) or set(got) != set(packages.keys()):
        return False, f"Returned packages {got!r} do not match expected set {sorted(packages.keys())!r}"
    pos = {pkg: idx for idx, pkg in enumerate(got)}
    for pkg, deps in packages.items():
        for d in deps:
            if d in packages and pos[d] >= pos[pkg]:
                return False, f"Dependency {d!r} must appear before {pkg!r} in {got!r}"
    return True, ""

def ref_sliding_window_maximum(nums, k):
    if not nums or k <= 0 or k > len(nums):
        return []
    dq = collections.deque()
    res = []
    for i, val in enumerate(nums):
        while dq and dq[0] <= i - k:
            dq.popleft()
        while dq and nums[dq[-1]] <= val:
            dq.pop()
        dq.append(i)
        if i >= k - 1:
            res.append(nums[dq[0]])
    return res

def build_tests(subject_name):
    rng = random.Random(42)
    if subject_name == "py_array_rotation_detector":
        cases = [
            (([1, 2, 3, 4, 5], [4, 5, 1, 2, 3]), True, "example: right rotation by 2"),
            (([1, 2, 3, 4, 5], [5, 1, 2, 3, 4]), True, "example: right rotation by 1"),
            (([1, 2, 3], [3, 2, 1]), False, "example: reversed is not rotation"),
            (([1, 2], [1, 2, 3]), False, "example: different lengths"),
            (([], []), True, "example: empty lists"),
            (([42], [42]), True, "single element equal"),
            (([42], [99]), False, "single element different"),
            (([1, 2, 1, 2], [2, 1, 2, 1]), True, "duplicates rotation"),
            (([1, 1, 2, 3], [2, 3, 1, 1]), True, "duplicates shifted"),
            (([1, 1, 2, 2], [1, 2, 1, 2]), False, "same multiset not rotation"),
            ((["a", "b", "c", "d"], ["c", "d", "a", "b"]), True, "strings rotation"),
            ((list(range(200)), list(range(200))[73:] + list(range(200))[:73]), True, "large rotation"),
            ((list(range(200)), list(range(199)) + [999]), False, "large non-rotation"),
        ]
        return "array_rotation_detector", cases, None

    if subject_name == "py_constellation_mapper":
        cases = [
            (([(0, 0), (1, 1), (2, 2)], 3), ['*..', '.*.', '..*'], "example: diagonal"),
            (([(1, 1), (0, 1), (2, 1), (1, 0), (1, 2)], 3), ['.*.', '***', '.*.'], "example: cross"),
            (([], 2), ['..', '..'], "example: empty stars"),
            (([(0, 0), (0, 0), (1, 1)], 2), ['*.', '.*'], "example: duplicates"),
            (([(0, 0), (5, 5)], 3), ['*..', '...', '...'], "example: out of bounds"),
            (([(1, 0), (1, 1), (1, 2)], 3), ['...', '***', '...'], "example: horizontal line"),
            (([(-1, 0), (0, -1), (3, 0), (0, 3)], 3), ['...', '...', '...'], "all out of bounds / negative"),
            (([(0, 0)], 1), ['*'], "1x1 grid with star"),
            (([], 0), [], "0x0 grid"),
        ]
        return "constellation_mapper", cases, None

    if subject_name == "py_list_intersection_finder":
        cases = [
            (([[1, 2, 3], [2, 3, 4], [2, 3, 5]],), [2, 3], "example: basic"),
            (([[1, 2, 3, 4], [2, 4, 6, 8], [4, 8, 12]],), [4], "example: single common"),
            (([[1, 1, 2, 3], [1, 2, 2, 3], [1, 2, 3, 3]],), [1, 2, 3], "example: duplicates"),
            (([[1, 2, 3], [4, 5, 6]],), [], "example: disjoint"),
            (([],), [], "example: empty input"),
            (([[1, 2, 3], []],), [], "example: contains empty list"),
            (([[5]],), [5], "example: single list single item"),
            (([[-10, -5, 0, 5], [-5, 0, 10], [-5, 0, 1, 2]],), [-5, 0], "negative numbers"),
            (([[1, 2, 2, 3], [2, 2, 4]],), [2], "deduplicate intersection"),
            (([list(range(0, 1000, 2)), list(range(0, 1000, 3)), list(range(0, 1000, 5))],),
             list(range(0, 1000, 30)), "large lists"),
        ]
        return "list_intersection_finder", cases, None

    if subject_name == "py_merge_sorted_lists":
        big1 = sorted(rng.randint(-1000, 1000) for _ in range(500))
        big2 = sorted(rng.randint(-1000, 1000) for _ in range(500))
        big3 = sorted(rng.randint(-1000, 1000) for _ in range(500))
        cases = [
            (([[1, 3, 5], [2, 4, 6]],), [1, 2, 3, 4, 5, 6], "example: 2 lists"),
            (([[1, 5, 9], [2, 3, 8], [4, 6, 7]],), [1, 2, 3, 4, 5, 6, 7, 8, 9], "example: 3 lists"),
            (([[5], [1, 3], [2, 4]],), [1, 2, 3, 4, 5], "example: varying lengths"),
            (([[1, 1, 2], [2, 3, 3]],), [1, 1, 2, 2, 3, 3], "example: preserve duplicates"),
            (([[], [1, 2, 3]],), [1, 2, 3], "example: with empty list"),
            (([[-5, -1, 0], [-3, 2, 4]],), [-5, -3, -1, 0, 2, 4], "example: negatives"),
            (([[10], [10], [10]],), [10, 10, 10], "example: all identical"),
            (([],), [], "empty input"),
            (([[], [], []],), [], "only empty lists"),
            (([big1, big2, big3],), sorted(big1 + big2 + big3), "large merge"),
        ]
        return "merge_sorted_lists", cases, None

    if subject_name == "py_palindrome_partitioner":
        cases = [
            (("aab",), 1, "example: aab"),
            (("aba",), 0, "example: aba"),
            (("abc",), 2, "example: abc"),
            (("",), 0, "empty string"),
            (("a",), 0, "single char"),
            (("aaaa",), 0, "all same chars"),
            (("ab",), 1, "two distinct chars"),
            (("aa",), 0, "two equal chars"),
            (("ababbbabbababa",), 3, "complex DP case"),
            (("racecarannakayak",), 2, "concatenated palindromes"),
            (("abcdefg",), 6, "all distinct"),
            (("abbab",), 1, "a | bbab? no, abba | b -> 1"),
        ]
        return "palindrome_partitioner", cases, None

    if subject_name == "py_package_dependency_resolver":
        cases = [
            (({"app": ["database"], "database": ["driver"], "driver": []},), ["driver", "database", "app"], "example: linear chain"),
            (({"A": [], "B": ["A"], "C": ["A", "B"]},), ["A", "B", "C"], "example: diamond/chain"),
            (({},), [], "example: empty"),
            (({"X": ["Y"], "Y": ["X"]},), [], "example: 2-cycle"),
            (({"web": [], "api": [], "frontend": ["web"], "backend": ["api"]},), ["api", "web", "backend", "frontend"], "example: two chains"),
            (({"A": ["A"]},), [], "self dependency"),
            (({"A": ["missing"], "B": ["A"]},), ["A", "B"], "ignore missing dependency"),
            (({"A": ["B"], "B": ["C"], "C": ["A"], "D": []},), [], "cycle with independent node"),
            (({"z": ["m"], "m": ["a"], "a": [], "b": []},), ["a", "b", "m", "z"], "multiple roots"),
        ]
        return "package_dependency_resolver", cases, validate_topo_order

    if subject_name == "py_sliding_window_maximum":
        big = [rng.randint(-10000, 10000) for _ in range(5000)]
        cases = [
            (([1, 3, -1, -3, 5, 3, 6, 7], 3), [3, 3, 5, 5, 6, 7], "example: classic"),
            (([1, 2, 3, 4, 5], 2), [2, 3, 4, 5], "example: increasing"),
            (([5, 4, 3, 2, 1], 1), [5, 4, 3, 2, 1], "example: k=1"),
            (([1, 2, 3], 3), [3], "example: k == len"),
            (([1, 2, 3], 4), [], "example: k > len"),
            (([], 2), [], "example: empty nums"),
            (([1, 2, 3], 0), [], "example: k == 0"),
            (([1, 2, 3], -2), [], "negative k"),
            (([-7, -8, -7, -5, -7, -1, -6, 0], 4), [-5, -5, -1, -1, 0], "negative numbers"),
            ((big, 150), ref_sliding_window_maximum(big, 150), "large O(n) performance test"),
        ]
        return "sliding_window_maximum", cases, None

    raise ValueError(f"Unknown subject: {subject_name}")

def main():
    payload = json.loads(sys.stdin.read())
    student_file = payload["student_file"]
    subject_name = payload["subject_name"]

    t0 = time.perf_counter()
    try:
        mod = load_student_module(student_file)
    except Exception:
        print(json.dumps({
            "passed": False,
            "passed_count": 0,
            "total_count": 0,
            "summary": "Failed to import/compile submission",
            "trace": traceback.format_exc(),
            "elapsed_ms": int((time.perf_counter() - t0) * 1000),
        }))
        return

    func_name, cases, custom_validator = build_tests(subject_name)
    if not hasattr(mod, func_name) or not callable(getattr(mod, func_name)):
        print(json.dumps({
            "passed": False,
            "passed_count": 0,
            "total_count": len(cases),
            "summary": f"Missing required function `{func_name}`",
            "trace": f"Function `{func_name}` was not found or is not callable in {student_file}.",
            "elapsed_ms": int((time.perf_counter() - t0) * 1000),
        }))
        return

    fn = getattr(mod, func_name)
    passed_count = 0
    trace_lines = []

    for idx, (args, expected, label) in enumerate(cases, 1):
        # Deep-ish copy of list/dict args so student mutation doesn't corrupt display
        args_copy = json.loads(json.dumps(args)) if subject_name != "py_constellation_mapper" else (list(args[0]), args[1])
        buf_out = io.StringIO()
        buf_err = io.StringIO()
        try:
            with redirect_stdout(buf_out), redirect_stderr(buf_err):
                got = fn(*args_copy)
        except Exception:
            trace_lines.append(f"[FAIL] Test #{idx} ({label}): raised an exception")
            trace_lines.append(f"  Input: {args!r}")
            trace_lines.append(traceback.format_exc().rstrip())
            continue

        if custom_validator is not None:
            ok, reason = custom_validator(args[0], got)
            if ok:
                passed_count += 1
                trace_lines.append(f"[OK]   Test #{idx} ({label})")
            else:
                trace_lines.append(f"[FAIL] Test #{idx} ({label}): {reason}")
                trace_lines.append(f"  Input:    {args!r}")
                trace_lines.append(f"  Expected: {expected!r}")
                trace_lines.append(f"  Got:      {got!r}")
        else:
            if got == expected and type(got) is type(expected):
                passed_count += 1
                trace_lines.append(f"[OK]   Test #{idx} ({label})")
            else:
                trace_lines.append(f"[FAIL] Test #{idx} ({label})")
                trace_lines.append(f"  Input:    {args!r}")
                trace_lines.append(f"  Expected: {expected!r} ({type(expected).__name__})")
                trace_lines.append(f"  Got:      {got!r} ({type(got).__name__})")

    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    all_passed = (passed_count == len(cases))
    summary = (
        f"All {len(cases)}/{len(cases)} tests passed in {elapsed_ms} ms"
        if all_passed
        else f"{passed_count}/{len(cases)} tests passed ({len(cases) - passed_count} failed)"
    )
    print(json.dumps({
        "passed": all_passed,
        "passed_count": passed_count,
        "total_count": len(cases),
        "summary": summary,
        "trace": "\n".join(trace_lines),
        "elapsed_ms": elapsed_ms,
    }))

if __name__ == "__main__":
    main()
'''


def grade_submission(subject: Subject, student_file: str, timeout_sec: float = 5.0) -> GradeResult:
    """Run the Moulinette test suite for `subject` against `student_file`."""
    if not os.path.isfile(student_file):
        return GradeResult(
            passed=False,
            summary=f"Submission file not found: {student_file}",
            passed_count=0,
            total_count=0,
            trace=f"Expected file at {student_file}, but it does not exist.",
            elapsed_ms=0,
        )

    payload = json.dumps({"student_file": student_file, "subject_name": subject.name})
    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            [sys.executable, "-c", _RUNNER_CODE],
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
        )
    except subprocess.TimeoutExpired:
        elapsed = int((time.perf_counter() - t0) * 1000)
        return GradeResult(
            passed=False,
            summary=f"TIMEOUT (exceeded {timeout_sec:.1f}s)",
            passed_count=0,
            total_count=0,
            trace=(
                f"Execution timed out after {timeout_sec:.1f}s.\n"
                "Check for infinite loops or non-optimal O(n^2) / O(n*k) complexity."
            ),
            elapsed_ms=elapsed,
        )

    if proc.returncode != 0:
        elapsed = int((time.perf_counter() - t0) * 1000)
        return GradeResult(
            passed=False,
            summary=f"Grader subprocess crashed (exit code {proc.returncode})",
            passed_count=0,
            total_count=0,
            trace=proc.stderr or proc.stdout or "Unknown error",
            elapsed_ms=elapsed,
        )

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        elapsed = int((time.perf_counter() - t0) * 1000)
        return GradeResult(
            passed=False,
            summary="Invalid grader output",
            passed_count=0,
            total_count=0,
            trace=proc.stdout + "\n" + proc.stderr,
            elapsed_ms=elapsed,
        )

    return GradeResult(
        passed=bool(data["passed"]),
        summary=data["summary"],
        passed_count=int(data["passed_count"]),
        total_count=int(data["total_count"]),
        trace=data["trace"],
        elapsed_ms=int(data["elapsed_ms"]),
    )
