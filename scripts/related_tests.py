"""② 开 PR 时：只跑和这次改动相关的测试（命令行入口）。

用法：python scripts/related_tests.py [对比的分支]
      不写分支时：CI 里用 origin/<PR 的目标分支>，本地用 main。
只打印该跑什么；CI 里直接 -m pytest 调用时用 aiera_ci.related。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from aiera_ci.related import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
