"""Starter skeleton for Lab 06: AX Desk v0.6 Enterprise RAG Engine.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 06-enterprise-rag/tests
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PolicyDoc:
    doc_id: str
    policy_group: str
    title: str
    text: str
    readers: tuple[str, ...]
    effective_from: str
    effective_until: str | None
    keywords: tuple[str, ...] = ()
    policy_version: str = ""
    mutually_exclusive: bool = False


@dataclass(frozen=True)
class RetrievalHit:
    doc: PolicyDoc
    bm25_score: float
    # Sparse TF-IDF cosine similarity in this stdlib-only lab (plug in dense embeddings in production).
    vector_score: float
    rrf_score: float


@dataclass(frozen=True)
class Citation:
    doc_id: str
    effective_from: str
    quote: str


@dataclass(frozen=True)
class RagResponse:
    status: str  # "answered" | "abstain"
    answer: str
    citations: list[Citation]
    abstain_reason: str | None  # "no_authorized_policy" | "conflicting_policies" | "low_relevance" | None
    retrieved_doc_ids: list[str]


_TOKEN_RE = re.compile(r"[0-9A-Za-z가-힣-]+")


def load_policies(path: Path) -> list[PolicyDoc]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [
        PolicyDoc(
            doc_id=item["doc_id"],
            policy_group=item["policy_group"],
            title=item["title"],
            text=item["text"],
            readers=tuple(item["readers"]),
            effective_from=item["effective_from"],
            effective_until=item["effective_until"],
            keywords=tuple(item.get("keywords", ())),
            policy_version=str(item.get("policy_version", "")),
            mutually_exclusive=bool(item.get("mutually_exclusive", False)),
        )
        for item in raw
    ]


def tokenize(text: str) -> list[str]:
    """Extract normalized word tokens and Korean character bigrams."""
    words = [m.group(0).lower() for m in _TOKEN_RE.finditer(text)]
    tokens: list[str] = []
    for w in words:
        tokens.append(w)
        if len(w) >= 2 and any("가" <= ch <= "힣" for ch in w):
            for i in range(len(w) - 1):
                tokens.append(w[i : i + 2])
    return tokens


def filter_accessible_docs(
    docs: list[PolicyDoc],
    *,
    user_role: str,
    as_of_date: str,
) -> list[PolicyDoc]:
    """Apply pre-retrieval ACL and effective-date temporal filtering.

    TODO:
    1. Keep only docs where ``user_role in doc.readers``.
    2. Keep only docs where ``doc.effective_from <= as_of_date`` AND
       (``doc.effective_until is None`` or ``as_of_date <= doc.effective_until``).
    """
    raise NotImplementedError("Lab 06 starter TODO: implement filter_accessible_docs()")


def hybrid_search(
    query: str,
    docs: list[PolicyDoc],
    *,
    top_k: int = 3,
    rrf_k: int = 60,
) -> list[RetrievalHit]:
    """Run BM25 + stdlib sparse TF-IDF cosine similarity and fuse rankings with RRF.

    In production, replace the sparse TF-IDF scorer with dense embedding cosine similarity
    while keeping pre-retrieval ACL and RRF fusion unchanged.

    TODO:
    1. Return [] if docs is empty or tokenize(query) is empty.
    2. Build document token lists from doc_id, title, text, and keywords.
    3. Compute Okapi BM25 (k1=1.5, b=0.75) and sparse TF-IDF cosine similarity for each doc.
       BM25 idf   = ln((N - df + 0.5) / (df + 0.5) + 1)
       TF-IDF     = (1 + ln(count)) * (ln((N + 1) / (df + 1)) + 1), same formula for query and docs
       N is the number of docs passed in, df the number of docs containing the token.
       min_vector_score=0.12 in answer_query() is tuned to this TF-IDF formula.
    4. Rank docs with bm25_score > 0 and docs with vector_score > 0 separately, then compute:
       rrf_score = (1 / (rrf_k + bm25_rank) if bm25_rank else 0)
                 + (1 / (rrf_k + vec_rank) if vec_rank else 0)
    5. Exclude docs where both bm25_score == 0 and vector_score == 0.
    6. Return top_k RetrievalHit objects sorted by (-rrf_score, -bm25_score, doc.doc_id).
    """
    raise NotImplementedError("Lab 06 starter TODO: implement hybrid_search()")


def answer_query(
    query: str,
    docs: list[PolicyDoc],
    *,
    user_role: str,
    as_of_date: str,
    top_k: int = 3,
    min_vector_score: float = 0.12,
) -> RagResponse:
    """Answer a policy query with pre-retrieval ACL, conflict abstention, and mandatory citations.

    TODO:
    1. Filter docs using filter_accessible_docs(docs, user_role=user_role, as_of_date=as_of_date).
    2. Retrieve candidates using hybrid_search(query, accessible, top_k=top_k).
    3. Abstain if no hits ("no_authorized_policy") or top hit is below relevance threshold
       (vector_score < min_vector_score -> "low_relevance").
    4. Detect active policy conflicts: only flag "conflicting_policies" when multiple retrieved
       hits in the top hit's policy_group have different effective_from dates, different
       policy_version values, or mutually_exclusive=True (do NOT flag complementary clauses
       of the same policy_version and effective_from date).
    5. Otherwise return status="answered" with verbatim Citation(doc_id, effective_from, quote=doc.text).
    """
    raise NotImplementedError("Lab 06 starter TODO: implement answer_query()")
