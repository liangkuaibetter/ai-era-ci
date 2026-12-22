"""② 只跑相关测试的选测试逻辑：用临时目录造一个小项目来验。"""

from pathlib import Path

from aiera_ci.related import plan_tests


def make_project(tmp_path: Path) -> Path:
    (tmp_path / "shop").mkdir()
    (tmp_path / "shop" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "shop" / "models.py").write_text("X = 1\n", encoding="utf-8")
    (tmp_path / "shop" / "cart.py").write_text(
        "from shop.models import X\n\nVALUE = X + 1\n", encoding="utf-8"
    )
    (tmp_path / "shop" / "orders.py").write_text("Y = 2\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_cart.py").write_text(
        "from shop.cart import VALUE\n\n\ndef test_v():\n    assert VALUE == 2\n",
        encoding="utf-8",
    )
    (tmp_path / "tests" / "test_orders.py").write_text(
        "from shop.orders import Y\n\n\ndef test_y():\n    assert Y == 2\n",
        encoding="utf-8",
    )
    slow = (
        "import pytest\n\n"
        "pytestmark = pytest.mark.slow\n\n\n"
        "def test_net():\n"
        "    assert True\n"
    )
    (tmp_path / "tests" / "test_slow_net.py").write_text(slow, encoding="utf-8")
    return tmp_path


def test_change_source_selects_only_dependents(tmp_path):
    root = make_project(tmp_path)
    plan = plan_tests(["shop/cart.py"], root)
    assert plan.mode == "related"
    assert plan.tests == ["tests/test_cart.py"]


def test_change_leaf_orders_does_not_pull_cart(tmp_path):
    root = make_project(tmp_path)
    plan = plan_tests(["shop/orders.py"], root)
    assert plan.tests == ["tests/test_orders.py"]


def test_change_test_file_runs_that_test(tmp_path):
    root = make_project(tmp_path)
    plan = plan_tests(["tests/test_orders.py"], root)
    assert plan.tests == ["tests/test_orders.py"]


def test_change_dependency_runs_all_fast(tmp_path):
    root = make_project(tmp_path)
    plan = plan_tests(["pyproject.toml"], root)
    assert plan.mode == "all"


def test_docs_only_runs_nothing(tmp_path):
    root = make_project(tmp_path)
    plan = plan_tests(["README.md", "assets/how-it-works.svg"], root)
    assert plan.mode == "none"


def test_slow_test_never_selected(tmp_path):
    root = make_project(tmp_path)
    plan = plan_tests(["tests/test_slow_net.py"], root)
    # 慢测试文件本身改了也不在 PR 阶段跑，留给 ③
    assert "tests/test_slow_net.py" not in plan.tests
