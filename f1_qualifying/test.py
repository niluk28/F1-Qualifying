import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from qualifying import coerce_float, is_valid_lap, best_lap_in_session, format_lap_time, derive_qualifying_position

# coerce_float test

def test_coerce_float_number():
    assert coerce_float(81.5) == 81.5

def test_coerce_float_none_string():
    assert coerce_float("None") is None

def test_coerce_float_none():
    assert coerce_float(None) is None

def test_coerce_float_invalid():
    assert coerce_float("fast") is None


# is_valid_lap test

def test_valid_lap():
    assert is_valid_lap({"time": 80.0, "del": False, "pb": True}) is True

def test_deleted_lap_is_invalid():
    assert is_valid_lap({"time": 80.0, "del": True, "pb": True}) is False

def test_missing_time_is_invalid():
    assert is_valid_lap({"time": None, "del": False, "pb": True}) is False

def test_not_personal_best_is_invalid():
    assert is_valid_lap({"time": 80.0, "del": False, "pb": False}) is False


# format_lap_time test

def test_format_lap_time():
    assert format_lap_time(78.518) == "1:18.518"

def test_format_lap_time_none():
    assert format_lap_time(None) == "No time set"


# best_lap_in_session test

def test_best_lap_returns_minimum():
    records = [
        {"drv": "RUS", "time": 81.0, "qs": "Q1", "pb": True, "del": False},
        {"drv": "RUS", "time": 79.0, "qs": "Q1", "pb": True, "del": False},
    ]
    assert best_lap_in_session(records, "RUS", "Q1") == 79.0

def test_best_lap_ignores_deleted():
    records = [
        {"drv": "RUS", "time": 78.0, "qs": "Q1", "pb": True, "del": True},
        {"drv": "RUS", "time": 81.0, "qs": "Q1", "pb": True, "del": False},
    ]
    assert best_lap_in_session(records, "RUS", "Q1") == 81.0

def test_best_lap_returns_none_if_no_valid_laps():
    records = [
        {"drv": "RUS", "time": None, "qs": "Q1", "pb": True, "del": False},
    ]
    assert best_lap_in_session(records, "RUS", "Q1") is None


# derive_qualifying_position test

def test_q3_driver_ranked_above_q2():
    records = [
        {"drv": "A", "time": 78.0, "qs": "Q3", "pb": True, "del": False},
        {"drv": "A", "time": 80.0, "qs": "Q2", "pb": False, "del": False},
        {"drv": "A", "time": 80.0, "qs": "Q1", "pb": False, "del": False},
        {"drv": "B", "time": 82.0, "qs": "Q2", "pb": True, "del": False},
        {"drv": "B", "time": 82.0, "qs": "Q1", "pb": False, "del": False},
    ]
    pos = derive_qualifying_position(records)
    assert pos["A"] < pos["B"]

def test_q2_driver_ranked_above_q1():
    records = [
        {"drv": "B", "time": 82.0, "qs": "Q2", "pb": True, "del": False},
        {"drv": "B", "time": 82.0, "qs": "Q1", "pb": False, "del": False},
        {"drv": "C", "time": 85.0, "qs": "Q1", "pb": True, "del": False},
    ]
    pos = derive_qualifying_position(records)
    assert pos["B"] < pos["C"]

def test_positions_are_contiguous_when_session_counts_vary():
    records = [
        {"drv": "A", "time": 78.0, "qs": "Q3", "pb": True, "del": False},
        {"drv": "B", "time": 79.0, "qs": "Q3", "pb": True, "del": False},
        {"drv": "C", "time": 80.0, "qs": "Q2", "pb": True, "del": False},
        {"drv": "D", "time": 81.0, "qs": "Q2", "pb": True, "del": False},
        {"drv": "E", "time": 82.0, "qs": "Q1", "pb": True, "del": False},
    ]
    pos = derive_qualifying_position(records)
    assert sorted(pos.values()) == [1, 2, 3, 4, 5]
