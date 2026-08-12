"""Log File Analysis.

Count ERROR entries per SOURCE_FILE across all log files in a directory.

Each log line is pipe-delimited:  TIMESTAMP|LEVEL|SOURCE_FILE|MESSAGE

Report is sorted by error count (descending), then alphabetically by
source file name to break ties.

Follow-up supported: optional time filtering via `since` / `until`
(ISO-8601 strings). Only entries with `since <= timestamp <= until` are
counted; a None bound is open.

Run this file directly to execute the built-in tests:  python3 log_analysis.py
"""

import os


def analyze(directory, level="ERROR", since=None, until=None, results=None):
    # since / until are ISO-8601 timestamp strings like "2024-01-15T11:00:00".
    # We only count entries with  since <= timestamp <= until.
    # A None bound is "open" (no limit on that side).
    #
    # Why plain string comparison works: ISO-8601 in this fixed-width format
    # (YYYY-MM-DDTHH:MM:SS) sorts lexicographically the same way it sorts
    # chronologically, so we don't need to parse it into datetime objects.

    # Fix for the mutable-default-argument bug: default to None and build a
    # fresh dict inside. When the caller seeds a dict, copy it so we never
    # mutate their object (keeps repeated calls idempotent).
    if results is None:
        results = {}
    else:
        results = dict(results)

    for fname in os.listdir(directory):
        path = os.path.join(directory, fname)
        if not os.path.isfile(path):          # skip subdirs / non-files
            continue
        try:
            with open(path) as f:             # closes handle; streams line by line
                for line in f:
                    line = line.rstrip("\n")
                    if not line:              # skip blank lines only
                        continue
                    fields = line.split("|", 3)   # keep pipes inside MESSAGE
                    if len(fields) < 4:
                        continue              # skip just this malformed line
                    timestamp, lvl, source, _msg = fields
                    if lvl != level:          # exact match, not substring
                        continue
                    # Time-window filter (open bound when since/until is None).
                    if since is not None and timestamp < since:
                        continue
                    if until is not None and timestamp > until:
                        continue
                    results.setdefault(source, 0)
                    results[source] += 1
        except OSError:
            continue

    report = sorted(results.items(), key=lambda kv: (-kv[1], kv[0]))
    for source, count in report:
        print(source, count)
    return report


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def _write_sample_logs(directory):
    """Create log files covering the tricky edge cases."""
    # auth.py: 3 ERRORs (one message contains a pipe), plus INFO/blank lines.
    with open(os.path.join(directory, "auth.log"), "w") as f:
        f.write("2024-01-15T10:23:45|ERROR|auth.py|Failed to validate token\n")
        f.write("2024-01-15T10:23:46|INFO|auth.py|User login attempt\n")
        f.write("2024-01-15T10:23:47|ERROR|auth.py|denied user=bob | reason=expired\n")  # pipe in message
        f.write("\n")  # blank line (trailing newline artifact)
        f.write("2024-01-15T10:23:48|ERROR|auth.py|Another failure\n")

    # db.py: 3 ERRORs -> ties with auth.py on count, "db.py" > "auth.py".
    with open(os.path.join(directory, "db.log"), "w") as f:
        f.write("2024-01-15T11:00:00|ERROR|db.py|Connection timeout\n")
        f.write("2024-01-15T11:00:01|WARN|db.py|Slow query\n")
        f.write("2024-01-15T11:00:02|ERROR|db.py|Deadlock detected\n")
        f.write("2024-01-15T11:00:03|ERROR|db.py|Pool exhausted\n")

    # api.py: 1 ERROR, plus a malformed line that must not kill the file.
    with open(os.path.join(directory, "api.log"), "w") as f:
        f.write("this line is completely malformed and should be skipped\n")
        f.write("2024-01-15T12:00:00|ERROR|api.py|500 returned\n")

    # A subdirectory should be ignored, not crash the run.
    os.mkdir(os.path.join(directory, "subdir"))


def _run_tests():
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        _write_sample_logs(d)

        print("--- report ---")
        report = analyze(d)
        print("--------------")

        # 1) Correct counts, correct ordering (count desc, then name asc).
        assert report == [("auth.py", 3), ("db.py", 3), ("api.py", 1)], report

        # 2) Idempotent: calling again gives the SAME result (no accumulation
        #    from the old mutable-default bug).
        report_again = analyze(d)
        assert report_again == report, report_again

        # 3) Seeding via the results argument works and is also idempotent,
        #    and the caller's dict is not mutated.
        seed = {"auth.py": 10}
        r1 = analyze(d, "ERROR", results=seed)
        r2 = analyze(d, "ERROR", results=seed)
        assert r1 == r2, (r1, r2)
        assert dict(r1)["auth.py"] == 13, r1          # 10 seed + 3 counted
        assert seed == {"auth.py": 10}, seed          # original untouched

        # 4) Filtering by a different level works.
        assert analyze(d, "WARN") == [("db.py", 1)]

        # 5) Time filtering with `since` (open `until`).
        #    auth.py errors are all <= 10:23:48, db.py at 11:00:00/02/03,
        #    api.py at 12:00:00. With since=11:00:01 we keep db.py's two later
        #    errors and api.py's one; auth.py and db.py's 11:00:00 drop out.
        assert analyze(d, since="2024-01-15T11:00:01") == [
            ("db.py", 2), ("api.py", 1)
        ]

        # 6) Time filtering with `until` (open `since`): keep only the earliest.
        assert analyze(d, until="2024-01-15T10:59:59") == [("auth.py", 3)]

        # 7) Both bounds together (inclusive window around db.py only).
        assert analyze(
            d, since="2024-01-15T11:00:00", until="2024-01-15T11:00:03"
        ) == [("db.py", 3)]

    print("\nAll tests passed.")


if __name__ == "__main__":
    _run_tests()
