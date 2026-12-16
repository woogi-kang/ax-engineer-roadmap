"""Pre-retrieval ACL and latest-version governed document search."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from .db import WorkbenchDB

TOKEN_RE = re.compile(r"[가-힣a-zA-Z0-9.%]+")


def _tokenize(text: str) -> set[str]:
    return {tok.lower() for tok in TOKEN_RE.findall(text) if len(tok) >= 2}


@dataclass
class RetrievalResult:
    hits: list[dict[str, Any]]
    excluded_superseded: int
    excluded_by_acl: int


def search_documents(
    db: WorkbenchDB,
    *,
    query: str,
    role: str,
    top_k: int = 5,
    latest_only: bool = True,
) -> RetrievalResult:
    """Search document clauses with strict Pre-Retrieval ACL and latest-version filtering."""
    all_chunks = db.get_all_chunks_with_docs()
    excluded_superseded = 0
    excluded_by_acl = 0
    eligible: list[dict[str, Any]] = []

    for chunk in all_chunks:
        if latest_only and not chunk["is_latest"]:
            excluded_superseded += 1
            continue
        if role not in chunk["acl_roles"]:
            excluded_by_acl += 1
            continue
        eligible.append(chunk)

    q_tokens = _tokenize(query)
    scored: list[tuple[float, dict[str, Any]]] = []
    for chunk in eligible:
        table_text = " ".join(
            " ".join(row) for tbl in chunk.get("tables", []) for row in tbl
        )
        haystack = f"{chunk['doc_title']} {chunk['heading']} {chunk['content']} {table_text}"
        c_tokens = _tokenize(haystack)
        if not q_tokens:
            score = 1.0
        else:
            overlap = sum(
                1
                for qt in q_tokens
                if qt in c_tokens or any(qt in ct for ct in c_tokens)
            )
            score = overlap / max(len(q_tokens), 1)
        if score > 0 or not q_tokens:
            citation = f"[{chunk['doc_title']} {chunk['version']} · {chunk['clause_id']}]"
            scored.append(
                (
                    score,
                    {
                        "document_id": chunk["document_id"],
                        "doc_family_id": chunk["doc_family_id"],
                        "doc_title": chunk["doc_title"],
                        "version": chunk["version"],
                        "effective_date": chunk["effective_date"],
                        "clause_id": chunk["clause_id"],
                        "heading": chunk["heading"],
                        "content": chunk["content"],
                        "tables": chunk["tables"],
                        "acl_roles": chunk["acl_roles"],
                        "score": round(score, 3),
                        "citation": citation,
                    },
                )
            )

    scored.sort(key=lambda item: item[0], reverse=True)
    # If query had no direct lexical overlap, still return top eligible latest clauses with score 0
    if not scored and eligible:
        for chunk in eligible[:top_k]:
            scored.append(
                (
                    0.0,
                    {
                        "document_id": chunk["document_id"],
                        "doc_family_id": chunk["doc_family_id"],
                        "doc_title": chunk["doc_title"],
                        "version": chunk["version"],
                        "effective_date": chunk["effective_date"],
                        "clause_id": chunk["clause_id"],
                        "heading": chunk["heading"],
                        "content": chunk["content"],
                        "tables": chunk["tables"],
                        "acl_roles": chunk["acl_roles"],
                        "score": 0.0,
                        "citation": f"[{chunk['doc_title']} {chunk['version']} · {chunk['clause_id']}]",
                    },
                )
            )

    return RetrievalResult(
        hits=[item[1] for item in scored[:top_k]],
        excluded_superseded=excluded_superseded,
        excluded_by_acl=excluded_by_acl,
    )
