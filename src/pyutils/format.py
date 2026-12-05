import re
from datetime import datetime


def to_datetime(v_str: str) -> datetime:
    """文字列を解析して datetime オブジェクトを返す。

    対応形式: "YYYY-MM-DD" / "HH:MM[:SS]"(今日) / "YYYY-MM-DD HH:MM[:SS]"
    解釈できない文字列や範囲外の値は ValueError。
    """
    now = datetime.now()

    if re.match(r"^\d{4}-\d{2}-\d{2}$", v_str):
        return datetime.strptime(v_str, "%Y-%m-%d")

    if m := re.match(r"^(\d{2}):(\d{2})(?::(\d{2}))?$", v_str):
        hh, mm, ss = [int(x) if x is not None else 0 for x in m.groups()]
        return now.replace(hour=hh, minute=mm, second=ss, microsecond=0)

    if m := re.match(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})(?::(\d{2}))?$", v_str):
        fmt = "%Y-%m-%d %H:%M:%S" if m.group(3) else "%Y-%m-%d %H:%M"
        return datetime.strptime(v_str, fmt)

    raise ValueError(f"cannot parse datetime: {v_str!r}")


def to_datetime_or_now(v_str: str) -> datetime:
    """to_datetime と同じだが、解釈できない場合は現在時刻を返す(従来の挙動)。"""
    try:
        return to_datetime(v_str)
    except ValueError:
        return datetime.now()


def normalize_time(v_str: str) -> str:
    """文字列を解析して `%Y-%m-%d %H:%M:%S` 形式を返す"""
    return to_datetime(v_str).strftime("%F %T")
