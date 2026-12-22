"""② 开 PR 时：只跑和这次改动相关的测试。

怎么判断「相关」：
- 改了测试文件 -> 跑它；
- 改了源码 -> 顺着 import 关系，找出直接、间接用到它的模块，
  再跑 import 了这些模块的测试；
- 改了依赖、配置、conftest.py、__init__.py、CI 文件 -> 影响面说不清，跑全部快测试；
- 只改了文档之类 -> 不跑。

慢测试（文件里标了 pytest.mark.slow）一律不跑，留给 ③ 合主干后的全量。
纯标准库实现，src/ 布局和平铺布局都能用，认得相对导入。
"""

from __future__ import annotations

import ast
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "build",
    "dist",
    "__pycache__",
    ".tox",
    ".nox",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "site-packages",
}

# 改到这些，影响面说不清，跑全部快测试
RUN_ALL_FILES = {
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "requirements.txt",
    "poetry.lock",
    "uv.lock",
    "Pipfile",
    "Pipfile.lock",
    "tox.ini",
    "pytest.ini",
    "noxfile.py",
    "conftest.py",
    "__init__.py",
    ".pre-commit-config.yaml",
}
RUN_ALL_PREFIXES = (".github/", ".gitlab-ci", "scripts/related_tests.py")
SLOW_MARK = "slow"
DOC_SUFFIXES = (".md", ".rst", ".txt", ".svg", ".png", ".jpg", ".jpeg", ".gif")


@dataclass
class TestPlan:
    """一次「PR 该跑什么」的决定。"""

    mode: str  # all | none | related | tests
    tests: list[str] = field(default_factory=list)
    reason: str = ""

    def args(self, slow_args: list[str] | None = None) -> list[str]:
        """拼成 pytest 的命令行参数。"""
        slow_args = slow_args or ["-m", "not slow"]
        return self.tests + slow_args


def is_test_file(path: str | Path) -> bool:
    name = Path(path).name
    return name.startswith("test_") or name.endswith("_test.py")


def iter_py_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info")
        ]
        for f in filenames:
            if f.endswith(".py"):
                yield Path(dirpath, f)


def module_name(path: Path, root: Path) -> str:
    """文件 -> 模块名。从文件往上找，直到不再有 __init__.py 的那层目录。

    同时兼容 src/ 布局：src/ 本身不算模块名的一部分。
    """
    parts = [] if path.name == "__init__.py" else [path.stem]
    d = path.parent
    while d != root and (d / "__init__.py").exists():
        if d.name != "src":
            parts.insert(0, d.name)
        d = d.parent
    return ".".join(parts)


def imports_of(path: Path, mod: str) -> set[str]:
    """这个文件 import 了哪些模块（含 from a import b 可能的子模块、相对导入）。"""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError, OSError):
        return set()
    pkg = mod.split(".")
    if path.name != "__init__.py":
        pkg = pkg[:-1]
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                base_name = ".".join(base + ([node.module] if node.module else []))
            else:
                base_name = node.module or ""
            if base_name:
                out.add(base_name)
            out.update(
                f"{base_name}.{a.name}" if base_name else a.name for a in node.names
            )
    return out


def is_slow_only(path: Path) -> bool:
    """整个测试文件都是慢测试吗。"""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return False
    if f"pytestmark = pytest.mark.{SLOW_MARK}" in text:
        return True
    if f"pytest.mark.{SLOW_MARK}]" in text:
        return True
    n_tests = text.count("def test_")
    return n_tests > 0 and n_tests == text.count(f"@pytest.mark.{SLOW_MARK}")


def _run_all_trigger(changed: list[str]) -> list[str]:
    hits = []
    for f in changed:
        name = Path(f).name
        if (
            name in RUN_ALL_FILES
            or f.startswith(RUN_ALL_PREFIXES)
            or name.startswith("requirements")
        ):
            hits.append(f)
    return hits


def plan_tests(changed: list[str], root: Path) -> TestPlan:
    """给定「改了哪些文件」，算出 PR 上该跑哪些测试（纯函数，方便测）。"""
    root = Path(root)
    files = list(iter_py_files(root))
    tests = [p for p in files if is_test_file(p)]
    sources = {p: module_name(p, root) for p in files if not is_test_file(p)}

    run_all = _run_all_trigger(changed)
    if run_all:
        name = "全部快测试"
        return TestPlan("all", [], f"改到依赖/配置/公共入口：{run_all[0]}，跑{name}")

    py_changed = [f for f in changed if f.endswith(".py")]
    if not py_changed:
        return TestPlan("none", [], "只改了文档或非 Python 文件，不用跑测试")

    changed_tests: list[Path] = []
    changed_sources: list[Path] = []
    for f in py_changed:
        p = root / f
        if not p.exists():
            continue  # 删掉的文件
        if is_test_file(p):
            changed_tests.append(p)
        else:
            changed_sources.append(p)

    # 模块依赖图：谁 import 了谁
    importers: dict[str, set[str]] = {}
    for p, mod in sources.items():
        for imported in imports_of(p, mod):
            importers.setdefault(imported, set()).add(mod)

    # 从改动的源码往上找，收集所有（间接）用到它的模块
    affected: set[str] = set()
    stack = [sources[p] for p in changed_sources if p in sources]
    stack += [module_name(p, root) for p in changed_sources if p not in sources]
    while stack:
        cur = stack.pop()
        if cur in affected:
            continue
        affected.add(cur)
        stack.extend(importers.get(cur, ()))

    selected: list[Path] = []
    for t in tests:
        if is_slow_only(t):
            continue  # 慢测试留给 ③，PR 上不跑
        if t in changed_tests:
            selected.append(t)
            continue
        mod = module_name(t, root)
        if mod in affected:
            selected.append(t)
            continue
        used = imports_of(t, mod)
        if used & affected or {m.rsplit(".", 1)[0] for m in used} & affected:
            selected.append(t)

    rel = sorted(str(p.relative_to(root)).replace("\\", "/") for p in selected)
    if not rel:
        return TestPlan(
            "none", [], "改动没有测试覆盖到（或只改了被调用的叶子），不用跑"
        )
    return TestPlan("related", rel, f"跑了 {len(rel)} 个和改动相关的测试文件")


def git(*args: str, root: Path | None = None) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=str(root or Path.cwd()),
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def default_base() -> str:
    target = os.environ.get("GITHUB_BASE_REF")
    return f"origin/{target}" if target else "main"


def changed_files(base: str, root: Path | None = None) -> list[str]:
    out = git("diff", "--name-only", f"{base}...HEAD", root=root)
    return [f for f in out.splitlines() if f]


def select_tests(base: str | None = None, root: Path | None = None) -> TestPlan:
    root = Path(root or Path.cwd())
    base = base or default_base()
    changed = changed_files(base, root)
    print(f"和 {base} 相比，改了 {len(changed)} 个文件：")
    for f in changed or ["（没有）"]:
        print(f"  {f}")
    plan = plan_tests(changed, root)
    print(plan.reason)
    return plan


def main(argv: list[str] | None = None) -> int:
    """命令行入口。

    python scripts/related_tests.py [对比分支]          只看该跑什么
    python scripts/related_tests.py [对比分支] --run    选中并跑（不含慢测试）
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    do_run = "--run" in argv
    argv = [a for a in argv if a != "--run"]
    plan = select_tests(argv[0] if argv else None)
    if plan.mode == "none":
        return 0
    if plan.mode == "all":
        cmd = [sys.executable, "-m", "pytest", "-m", "not slow"]
    else:
        cmd = [sys.executable, "-m", "pytest", *plan.tests, "-m", "not slow"]
    print("将会执行：" + " ".join(cmd))
    if not do_run:
        return 0
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
