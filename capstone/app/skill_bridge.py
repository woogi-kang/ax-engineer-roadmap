"""Bridge module to resolve reusable skills via AX_SKILLS_DIR, installed package, or monorepo."""

from __future__ import annotations

import importlib
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
MONOREPO_SKILLS_DIR = REPO_ROOT / "skills"


def _load_module_from_path(name: str, file_path: Path) -> ModuleType:
    if not file_path.is_file():
        raise ImportError(f"스킬 파일을 찾을 수 없습니다: {file_path}")
    existing = sys.modules.get(name)
    if existing is not None and getattr(existing, "__file__", None) == str(file_path):
        return existing
    spec = importlib.util.spec_from_file_location(name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"스킬 모듈을 불러올 수 없습니다: {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _resolve_env_skills_dir() -> Path | None:
    raw = os.getenv("AX_SKILLS_DIR", "").strip()
    if not raw:
        return None
    env_dir = Path(raw).expanduser().resolve()
    if not env_dir.is_dir():
        raise ImportError(
            f"환경 변수 AX_SKILLS_DIR 경로가 존재하지 않습니다: {env_dir}. "
            "올바른 skills/ 디렉터리 경로를 지정하거나 'pip install ./skills'로 패키지를 설치하세요."
        )
    return env_dir


def get_hwpx_tool() -> ModuleType:
    # 1. Explicit AX_SKILLS_DIR environment override
    env_dir = _resolve_env_skills_dir()
    if env_dir is not None:
        return _load_module_from_path(
            "ax_skills_hwpx_tool",
            env_dir / "hwpx-kit" / "scripts" / "hwpx_tool.py",
        )

    # 2. Installed ax-kr-skills package
    try:
        return importlib.import_module("ax_kr_skills.hwpx_kit.hwpx_tool")
    except ModuleNotFoundError:
        pass

    # 3. Monorepo fallback (../../skills)
    fallback_path = MONOREPO_SKILLS_DIR / "hwpx-kit" / "scripts" / "hwpx_tool.py"
    if fallback_path.is_file():
        return _load_module_from_path("ax_skills_hwpx_tool", fallback_path)

    raise ImportError(
        "hwpx-kit 스킬을 찾을 수 없습니다. "
        "'pip install ./skills'로 ax-kr-skills 패키지를 설치하거나 "
        "AX_SKILLS_DIR 환경 변수에 skills/ 디렉터리 경로를 지정하세요."
    )


def get_public_api_registry() -> ModuleType:
    # 1. Explicit AX_SKILLS_DIR environment override
    env_dir = _resolve_env_skills_dir()
    if env_dir is not None:
        connectors_dir = env_dir / "kr-public-api" / "connectors"
        if str(connectors_dir) not in sys.path:
            sys.path.insert(0, str(connectors_dir))
        return _load_module_from_path(
            "ax_skills_kr_public_api_registry",
            connectors_dir / "registry.py",
        )

    # 2. Installed ax-kr-skills package
    try:
        return importlib.import_module("ax_kr_skills.kr_public_api.registry")
    except ModuleNotFoundError:
        pass

    # 3. Monorepo fallback (../../skills)
    connectors_dir = MONOREPO_SKILLS_DIR / "kr-public-api" / "connectors"
    fallback_path = connectors_dir / "registry.py"
    if fallback_path.is_file():
        if str(connectors_dir) not in sys.path:
            sys.path.insert(0, str(connectors_dir))
        return _load_module_from_path("ax_skills_kr_public_api_registry", fallback_path)

    raise ImportError(
        "kr-public-api 커넥터 팩을 찾을 수 없습니다. "
        "'pip install ./skills'로 ax-kr-skills 패키지를 설치하거나 "
        "AX_SKILLS_DIR 환경 변수에 skills/ 디렉터리 경로를 지정하세요."
    )
