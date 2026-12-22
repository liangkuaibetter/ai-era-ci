"""③ 合进主干之后才跑的慢测试（合主干 workflow 不带 -m "not slow"）。"""

import time
from pathlib import Path

import pytest

from aiera_ci import bucket, is_enabled, plan_tests

pytestmark = pytest.mark.slow

ROOT = Path(__file__).resolve().parents[1]


def test_bucket_is_stable_over_time():
    first = bucket("checkout", "user-7")
    time.sleep(1.2)
    assert bucket("checkout", "user-7") == first


def test_is_enabled_consistency():
    assert is_enabled("new_checkout", "user-7") == (
        bucket("new_checkout", "user-7") < 5
    )


def test_plan_tests_on_this_repo():
    plan = plan_tests(["aiera_ci/flags.py"], ROOT)
    assert plan.mode in {"none", "related", "all"}
