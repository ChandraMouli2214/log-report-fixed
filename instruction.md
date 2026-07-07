# Access-log JSON report

Create a JSON report from the local access log.

## Input

The input file is `/app/access.log`.

Treat every non-empty line as one Apache-style access-log entry.

The client IP address is the first whitespace-separated field.

The requested path is the second token inside the quoted HTTP request. For example, in this request:

```text
"GET /index.html HTTP/1.1"
```

the requested path is:

```text
/index.html
```

## Output

Write the report to:

```text
/app/report.json
```

The report must be a JSON object with exactly these three keys:

```json
{
  "total_requests": 0,
  "unique_ips": 0,
  "top_path": "/example"
}
```

`total_requests` must be an integer.

`unique_ips` must be an integer.

`top_path` must be a string.

## Success criteria

1. `/app/report.json` exists.
2. `/app/report.json` is valid JSON containing exactly the keys `total_requests`, `unique_ips`, and `top_path`, with integer values for `total_requests` and `unique_ips` and a string value for `top_path`.
3. `total_requests` equals the number of non-empty lines in `/app/access.log`.
4. `unique_ips` equals the number of distinct client IP addresses in `/app/access.log`.
5. `top_path` equals the most frequently requested path in `/app/access.log`; if there is a tie, use the tied path that appears first in the log.
