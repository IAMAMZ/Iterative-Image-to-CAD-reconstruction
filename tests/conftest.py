import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # import the root scripts

import pytest  # noqa: E402

PART = "101190_cfdcb477_0005"   # a small Fusion360 test part; GT mesh + cadrille program in tests/fixtures
FIXTURES = Path(__file__).resolve().parent / "fixtures"   # so the tests run without data/download.py


@pytest.fixture(scope="session")
def f360_target(tmp_path_factory):
    """One Fusion360 target dir (renders + depth + gt.stl), built once per test session."""
    from data.fusion360_targets import build_target
    from rig import load_rig
    root = tmp_path_factory.mktemp("targets")
    build_target(PART, root, load_rig(), gt_dir=FIXTURES)
    return root / PART


def echo_init(tmp_path, target):
    """A refine.py --init folder holding the target's cadrille program (tests/fixtures)."""
    from cadrille_init import to_refine_program
    init = tmp_path / "init"
    init.mkdir(parents=True)
    (init / f"{target.name}.py").write_text(to_refine_program(
        (FIXTURES / f"{target.name}.py").read_text()))
    return init
