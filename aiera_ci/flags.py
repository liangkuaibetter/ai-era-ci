"""④ 上线之后：特性开关 + 按比例放量。

新功能的代码先合进主干、先上线，但开关只对一部分用户打开。
同一个用户每次算出来的桶都一样，不会一会儿有、一会儿没有。
"""

from __future__ import annotations

import hashlib

# 每个开关放给多少比例的用户（0-100）。5 是建议的起步值。
ROLLOUT_PERCENT: dict[str, int] = {
    "new_checkout": 5,
}


def bucket(flag: str, user_id: str) -> int:
    """把用户稳定地分到 0-99 号桶里。"""
    digest = hashlib.sha256(f"{flag}:{user_id}".encode()).hexdigest()
    return int(digest, 16) % 100


def is_enabled(flag: str, user_id: str) -> bool:
    """这个用户这次能不能看到这个开关后面的功能。"""
    return bucket(flag, user_id) < ROLLOUT_PERCENT.get(flag, 0)


def rollout(flag: str, user_ids: list[str]) -> dict[str, object]:
    """给一段用户名单算放量结果，用于验证「真的是 5% 左右」。"""
    hits = [u for u in user_ids if is_enabled(flag, u)]
    total = len(user_ids)
    return {
        "flag": flag,
        "total": total,
        "enabled": len(hits),
        "percent": round(len(hits) / total * 100, 1) if total else 0.0,
        "sample": hits[:5],
    }


def percent(flag: str) -> int:
    """这个开关当前放给多少比例的用户（0-100）。"""
    return ROLLOUT_PERCENT.get(flag, 0)
