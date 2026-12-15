from datetime import datetime

import pytest

from pyutils.format import normalize_time, to_datetime, to_datetime_or_now


def test_to_datetime_date_only():
    dt = to_datetime("2023-10-27")
    assert dt == datetime(2023, 10, 27)

def test_to_not_date():
    # 解釈できない文字列は現在時刻に化けず、例外になる
    with pytest.raises(ValueError):
        to_datetime("foobar")
    with pytest.raises(ValueError):
        to_datetime("25:00")

def test_to_datetime_or_now():
    now = datetime.now()
    dt = to_datetime_or_now("foobar")
    assert dt.hour   == now.hour
    assert dt.minute == now.minute
    assert dt.year   == now.year
    assert dt.month  == now.month
    assert dt.day    == now.day

def test_to_datetime_time_only_no_sec():
    now = datetime.now()
    dt = to_datetime("12:34")
    assert dt.hour   == 12
    assert dt.minute == 34
    assert dt.second == 00
    assert dt.year   == now.year
    assert dt.month  == now.month
    assert dt.day    == now.day

def test_to_datetime_time_only():
    now = datetime.now()
    dt = to_datetime("12:34:56")
    assert dt.hour   == 12
    assert dt.minute == 34
    assert dt.second == 56
    assert dt.year   == now.year
    assert dt.month  == now.month
    assert dt.day    == now.day

def test_to_datetime_full():
    dt = to_datetime("2023-10-27 12:34:56")
    assert dt == datetime(2023, 10, 27, 12, 34, 56)

def test_to_datetime_full_no_seconds():
    dt = to_datetime("2023-10-27 12:34")
    assert dt == datetime(2023, 10, 27, 12, 34)

def test_normalize_time():
    res = normalize_time("2023-10-27 12:34")
    assert res == "2023-10-27 12:34:00"


def test_to_datetime_time_only_zero_microsecond():
    assert to_datetime("12:34:56").microsecond == 0


def test_to_datetime_error_message():
    with pytest.raises(ValueError, match=r"cannot parse datetime: 'foobar'"):
        to_datetime("foobar")
