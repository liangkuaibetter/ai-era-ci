"""④ 开关的测试：同一个用户结果稳定，放量比例接近设定值。"""

from aiera_ci.flags import bucket, is_enabled, rollout


def test_same_user_same_bucket():
    assert bucket("new_checkout", "u-42") == bucket("new_checkout", "u-42")


def test_bucket_in_range():
    for i in range(50):
        assert 0 <= bucket("new_checkout", f"user-{i}") < 100


def test_disabled_flag_is_off():
    assert is_enabled("not_configured", "anyone") is False


def test_rollout_lands_near_five_percent():
    users = [f"user-{i}" for i in range(3000)]
    result = rollout("new_checkout", users)
    assert result["total"] == 3000
    # 5% 的期望值是 150；允许 3.2% - 7% 的抽样波动
    assert 96 <= result["enabled"] <= 210, result


def test_full_rollout_enables_everyone(monkeypatch):
    from aiera_ci import flags

    monkeypatch.setitem(flags.ROLLOUT_PERCENT, "beta", 100)
    assert is_enabled("beta", "user-1") is True
