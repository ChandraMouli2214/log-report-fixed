import json
import re
from collections import Counter
from pathlib import Path

ACCESS_LOG = Path("/app/access.log")
REPORT = Path("/app/report.json")
REQUEST_RE = re.compile(r'"(?P<method>\S+)\s+(?P<path>\S+)\s+HTTP/[^"\s]+"')

path_counts = Counter()
first_seen_path_index = {}
ips = set()
total_requests = 0

for line in ACCESS_LOG.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line:
        continue

    total_requests += 1
    ips.add(line.split()[0])

    match = REQUEST_RE.search(line)
    if match is None:
        raise ValueError(f"Could not parse request path from access.log line: {line}")

    path = match.group("path")
    path_counts[path] += 1
    first_seen_path_index.setdefault(path, total_requests)

top_path = max(
    path_counts,
    key=lambda path: (path_counts[path], -first_seen_path_index[path]),
)

report = {
    "total_requests": total_requests,
    "unique_ips": len(ips),
    "top_path": top_path,
}

REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("wrote /app/report.json")
