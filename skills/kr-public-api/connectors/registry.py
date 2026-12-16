"""Pluggable registry and CLI for Korean public Open API connectors."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Support direct script execution (`python3 skills/kr-public-api/connectors/registry.py ...`)
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from base import BasePublicAPIConnector, ConnectorResponse  # type: ignore
    from kr_bizinfo import KrBizinfoConnector  # type: ignore
    from kr_g2b import KrG2BConnector  # type: ignore
    from kr_law import KrLawConnector  # type: ignore
    from kr_nts_biz import KrNtsBizConnector  # type: ignore
else:
    from .base import BasePublicAPIConnector, ConnectorResponse
    from .kr_bizinfo import KrBizinfoConnector
    from .kr_g2b import KrG2BConnector
    from .kr_law import KrLawConnector
    from .kr_nts_biz import KrNtsBizConnector


_CONNECTORS: dict[str, BasePublicAPIConnector] = {
    "kr_g2b": KrG2BConnector(),
    "kr_nts_biz": KrNtsBizConnector(),
    "kr_law": KrLawConnector(),
    "kr_bizinfo": KrBizinfoConnector(),
}


def register_connector(connector: BasePublicAPIConnector) -> None:
    """Register an additional public API connector at runtime."""
    _CONNECTORS[connector.connector_id] = connector


def list_connectors() -> list[dict[str, Any]]:
    """Return metadata for all registered public API connectors."""
    return [
        {
            "connector_id": c.connector_id,
            "provider_name": c.provider_name,
            "description": c.description,
            "env_key": c.env_key,
            "live_ready": c.has_live_key(),
            "official_endpoint": c.official_endpoint,
        }
        for c in _CONNECTORS.values()
    ]


def get_connector(connector_id: str) -> BasePublicAPIConnector:
    if connector_id not in _CONNECTORS:
        available = ", ".join(sorted(_CONNECTORS.keys()))
        raise KeyError(
            f"등록되지 않은 공공 API 커넥터입니다: '{connector_id}' (사용 가능: {available})"
        )
    return _CONNECTORS[connector_id]


def query_connector(
    connector_id: str,
    query: str,
    mode: str = "auto",
    limit: int = 5,
) -> ConnectorResponse:
    connector = get_connector(connector_id)
    return connector.search(query=query, mode=mode, limit=limit)


def _cli() -> int:
    parser = argparse.ArgumentParser(description="Korean public Open API connector CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List registered public API connectors")

    p_query = sub.add_parser("query", help="Query a public API connector")
    p_query.add_argument("connector_id")
    p_query.add_argument("--query", default="")
    p_query.add_argument("--mode", choices=["auto", "replay", "live"], default="auto")
    p_query.add_argument("--limit", type=int, default=5)

    args = parser.parse_args()
    if args.command == "list":
        print(json.dumps(list_connectors(), ensure_ascii=False, indent=2))
        return 0
    if args.command == "query":
        res = query_connector(
            connector_id=args.connector_id,
            query=args.query,
            mode=args.mode,
            limit=args.limit,
        )
        print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(_cli())
