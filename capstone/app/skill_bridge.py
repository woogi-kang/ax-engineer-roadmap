"""Bridge module to load reusable skills from ../../skills."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_ROOT / "skills"


def _load_module(name: str, file_path: Path) -> ModuleType:
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"스킬 모듈을 불러올 수 없습니다: {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def get_hwpx_tool() -> ModuleType:
    return _load_module(
        "ax_skills_hwpx_tool",
        SKILLS_DIR / "hwpx-kit" / "scripts" / "hwpx_tool.py",
    )


def get_public_api_registry() -> ModuleType:
    connectors_dir = str(SKILLS_DIR / "kr-public-api" / "connectors")
    if connectors_dir not in sys.path:
        sys.path.insert(0, connectors_dir)
    return _load_module(
        "ax_skills_kr_public_api_registry",
        SKILLS_DIR / "kr-public-api" / "connectors" / "registry.py",
    )
