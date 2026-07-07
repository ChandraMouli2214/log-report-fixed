import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
ACCESS_LOG_PATH = Path("/app/access.log")
REQUEST_RE = re.compile(r'"(?P<method>\S+)\s+(?P<path>\S+)\s+HTTP/[^"\s]+"')


def _load_report():
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


def _non_empty_log_lines():
    return [
        line.strip()
        for line in ACCESS_LOG_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _expected_values():
    total_requests = 0
    unique_ips = set()
    path_counts = Counter()
    first_seen_path_index = {}

    for line in _non_empty_log_lines():
        total_requests += 1
        parts = line.split()
        unique_ips.add(parts[0])

        match = REQUEST_RE.search(line)
        assert match is not None, f"Could not parse request path from access.log line: {line}"

        path = match.group("path")
        path_counts[path] += 1
        first_seen_path_index.setdefault(path, total_requests)

    top_path = max(
        path_counts,
        key=lambda path: (path_counts[path], -first_seen_path_index[path]),
    )

    return {
        "total_requests": total_requests,
        "unique_ips": len(unique_ips),
        "top_path": top_path,
    }


def test_report_file_exists():
    """Success criterion 1: /app/report.json exists."""
    assert REPORT_PATH.exists(), "/app/report.json does not exist"


def test_report_has_exact_json_schema():
    """Success criterion 2: /app/report.json is valid JSON containing exactly the required keys and value types."""
    report = _load_report()

    assert isinstance(report, dict), "/app/report.json must contain a JSON object"
    assert set(report.keys()) == {"total_requests", "unique_ips", "top_path"}
    assert type(report["total_requests"]) is int, "total_requests must be an integer"
    assert type(report["unique_ips"]) is int, "unique_ips must be an integer"
    assert type(report["top_path"]) is str, "top_path must be a string"


def test_total_requests_matches_log():
    """Success criterion 3: total_requests equals the number of non-empty lines in /app/access.log."""
    report = _load_report()
    expected = _expected_values()

    assert report["total_requests"] == expected["total_requests"]


def test_unique_ips_matches_log():
    """Success criterion 4: unique_ips equals the number of distinct client IP addresses in /app/access.log."""
    report = _load_report()
    expected = _expected_values()

    assert report["unique_ips"] == expected["unique_ips"]


def test_top_path_matches_log():
    """Success criterion 5: top_path equals the most frequently requested path in /app/access.log, using first-seen order to break ties."""
    report = _load_report()
    expected = _expected_values()

    assert report["top_path"] == expected["top_path"]
