import re
import datetime

COMMON_LOG_PATTERN = r'(?P<host>\S+) (?P<ident>\S+) (?P<authuser>\S+) \[(?P<time>[^\]]+)\] "(?P<request>[^"]+)" (?P<status>\d{3}) (?P<size>\S+)'


def parse_log_line(line: str):
    """Parse a single Apache/Nginx common log format line.

    Returns a dict suitable for BigQuery's JSON insert (keys -> column names).
    If the line cannot be parsed, returns None.
    """
    m = re.match(COMMON_LOG_PATTERN, line)
    if not m:
        return None
    gd = m.groupdict()

    # Parse time portion like: 10/Oct/2000:13:55:36 -0700
    time_str = gd.get("time")
    time_iso = time_str
    try:
        date_part = time_str.split()[0]
        dt = datetime.datetime.strptime(date_part, "%d/%b/%Y:%H:%M:%S")
        time_iso = dt.isoformat()
    except Exception:
        pass

    request = gd.get("request") or ""
    method = path = protocol = None
    parts = request.split()
    if len(parts) >= 1:
        method = parts[0]
    if len(parts) >= 2:
        path = parts[1]
    if len(parts) >= 3:
        protocol = parts[2]

    size_raw = gd.get("size")
    size_val = None
    if size_raw and size_raw != "-":
        try:
            size_val = int(size_raw)
        except Exception:
            size_val = None

    try:
        status_val = int(gd.get("status"))
    except Exception:
        status_val = None

    row = {
        "host": gd.get("host"),
        "ident": gd.get("ident"),
        "authuser": gd.get("authuser"),
        "time": time_iso,
        "method": method,
        "path": path,
        "protocol": protocol,
        "status": status_val,
        "size": size_val,
    }
    return row
