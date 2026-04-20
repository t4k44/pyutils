from datetime import datetime
import re

def to_datetime(v_str: str) -> datetime:
    dt = datetime.now()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", v_str):
        dt = datetime.strptime(v_str, "%Y-%m-%d")
    if re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$", v_str):
        dt = datetime.strptime(v_str, "%Y-%m-%d %H:%M")
    if re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", v_str):
        dt = datetime.strptime(v_str, "%Y-%m-%d %H:%M:%S")
    if m := re.match(r"^(\d{2}):(\d{2})(?::(\d{2}))?$", v_str):
        hh, mm, ss = map(int, [x if x is not None else "0" for x in m.groups()])
        dt = dt.replace(hour=hh, minute=mm, second=ss, microsecond=0)

    return dt

def normalize_time(v_str: str) -> str:
    return to_datetime(v_str).strftime("%F %T")

