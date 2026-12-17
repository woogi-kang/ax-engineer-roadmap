"""Reference production implementation for Lab 06: AX Desk v0.6 Enterprise RAG Engine."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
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
    # Sparse TF-IDF cosine similarity in this stdlib-only reference implementation.
    # In production, swap the sparse scorer in hybrid_search() with dense embedding cosine similarity.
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
    """Apply pre-retrieval ACL and effective-date temporal filtering."""
    accessible: list[PolicyDoc] = []
    for doc in docs:
        if user_role not in doc.readers:
            continue
        if doc.effective_from > as_of_date:
            continue
        if doc.effective_until is not None and as_of_date > doc.effective_until:
            continue
        accessible.append(doc)
    return accessible


def _doc_tokens(doc: PolicyDoc) -> list[str]:
    combined = " ".join([doc.doc_id, doc.title, doc.text, *doc.keywords])
    return tokenize(combined)


def hybrid_search(
    query: str,
    docs: list[PolicyDoc],
    *,
    top_k: int = 3,
    rrf_k: int = 60,
) -> list[RetrievalHit]:
    """Run BM25 + stdlib sparse TF-IDF cosine similarity and fuse rankings with RRF.

    To keep the lab zero-dependency and offline-deterministic, the second retriever uses
    sparse sublinear TF-IDF cosine similarity (stored in ``RetrievalHit.vector_score``).
    In production, replace the sparse TF-IDF scorer with dense embedding cosine similarity
    (e.g. an embedding API or local sentence-transformer index) while keeping the same RRF
    fusion and pre-retrieval ACL pipeline intact.
    """
    query_tokens = tokenize(query)
    if not docs or not query_tokens:
        return []

    n_docs = len(docs)
    tokenized_docs = [_doc_tokens(doc) for doc in docs]
    doc_freqs: Counter[str] = Counter()
    for toks in tokenized_docs:
        for term in set(toks):
            doc_freqs[term] += 1

    avgdl = sum(len(toks) for toks in tokenized_docs) / n_docs
    k1 = 1.5
    b = 0.75

    # 1. BM25 scores
    bm25_scores: list[float] = []
    for toks in tokenized_docs:
        tf = Counter(toks)
        dl = len(toks)
        score = 0.0
        for q_term in query_tokens:
            freq = tf.get(q_term, 0)
            if freq == 0:
                continue
            df = doc_freqs.get(q_term, 0)
            idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
            denom = freq + k1 * (1.0 - b + b * (dl / avgdl))
            score += idf * (freq * (k1 + 1.0)) / denom
        bm25_scores.append(score)

    # 2. Bag-of-words TF-IDF cosine similarity
    def _tfidf_vec(tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        vec: dict[str, float] = {}
        for term, cnt in counts.items():
            df = doc_freqs.get(term, 0)
            idf = math.log((n_docs + 1.0) / (df + 1.0)) + 1.0
            vec[term] = (1.0 + math.log(cnt)) * idf
        return vec

    q_vec = _tfidf_vec(query_tokens)
    q_norm = math.sqrt(sum(v * v for v in q_vec.values()))

    vector_scores: list[float] = []
    for toks in tokenized_docs:
        d_vec = _tfidf_vec(toks)
        d_norm = math.sqrt(sum(v * v for v in d_vec.values()))
        if q_norm == 0.0 or d_norm == 0.0:
            vector_scores.append(0.0)
            continue
        dot = sum(q_val * d_vec.get(term, 0.0) for term, q_val in q_vec.items())
        vector_scores.append(dot / (q_norm * d_norm))

    # 3. Reciprocal Rank Fusion (RRF)
    bm25_order = sorted(
        (i for i in range(n_docs) if bm25_scores[i] > 0.0),
        key=lambda i: (-bm25_scores[i], docs[i].doc_id),
    )
    vec_order = sorted(
        (i for i in range(n_docs) if vector_scores[i] > 0.0),
        key=lambda i: (-vector_scores[i], docs[i].doc_id),
    )
    bm25_rank = {idx: rank + 1 for rank, idx in enumerate(bm25_order)}
    vec_rank = {idx: rank + 1 for rank, idx in enumerate(vec_order)}

    hits: list[RetrievalHit] = []
    for i, doc in enumerate(docs):
        if bm25_scores[i] == 0.0 and vector_scores[i] == 0.0:
            continue
        rrf = 0.0
        if i in bm25_rank:
            rrf += 1.0 / (rrf_k + bm25_rank[i])
        if i in vec_rank:
            rrf += 1.0 / (rrf_k + vec_rank[i])
        hits.append(
            RetrievalHit(
                doc=doc,
                bm25_score=round(bm25_scores[i], 4),
                vector_score=round(vector_scores[i], 4),
                rrf_score=round(rrf, 6),
            )
        )

    hits.sort(key=lambda h: (-h.rrf_score, -h.bm25_score, h.doc.doc_id))
    return hits[:top_k]


def _has_policy_conflict(same_group: list[RetrievalHit]) -> bool:
    """Return True only when active hits in the same policy_group actually conflict.

    Conflicts require at least one of:
    - Different ``effective_from`` dates (overlapping active revisions),
    - Different ``policy_version`` values, or
    - Explicit ``mutually_exclusive=True`` rule flags.

    Complementary clauses belonging to the same ``policy_group``, ``policy_version``,
    and ``effective_from`` date (with ``mutually_exclusive=False``) are not conflicts.
    """
    if len(same_group) <= 1:
        return False
    if len({h.doc.effective_from for h in same_group}) > 1:
        return True
    if len({h.doc.policy_version for h in same_group}) > 1:
        return True
    return any(h.doc.mutually_exclusive for h in same_group)


def answer_query(
    query: str,
    docs: list[PolicyDoc],
    *,
    user_role: str,
    as_of_date: str,
    top_k: int = 3,
    min_vector_score: float = 0.12,
) -> RagResponse:
    """Answer a policy query with pre-retrieval ACL, conflict abstention, and mandatory citations."""
    # 1. Pre-retrieval ACL and effective-date temporal filtering
    accessible = filter_accessible_docs(docs, user_role=user_role, as_of_date=as_of_date)
    if not accessible:
        return RagResponse(
            status="abstain",
            answer="열람 권한과 기준일에 해당하는 유효한 규정이 없어 담당자 확인이 필요합니다.",
            citations=[],
            abstain_reason="no_authorized_policy",
            retrieved_doc_ids=[],
        )

    # 2. Hybrid search (BM25 + sparse TF-IDF cosine + RRF) on authorized/active pool only
    hits = hybrid_search(query, accessible, top_k=top_k)
    retrieved_ids = [h.doc.doc_id for h in hits]
    if not hits:
        return RagResponse(
            status="abstain",
            answer="질문과 일치하는 유효한 사내 규정을 찾지 못해 담당자 확인이 필요합니다.",
            citations=[],
            abstain_reason="no_authorized_policy",
            retrieved_doc_ids=[],
        )

    top = hits[0]
    if top.vector_score < min_vector_score:
        return RagResponse(
            status="abstain",
            answer="관련도가 충분한 규정을 찾지 못해 답변을 보류합니다. 담당자에게 문의해 주세요.",
            citations=[],
            abstain_reason="low_relevance",
            retrieved_doc_ids=retrieved_ids,
        )

    # 3. Conflict detection among active hits sharing the same policy_group
    same_group = [h for h in hits if h.doc.policy_group == top.doc.policy_group]
    if _has_policy_conflict(same_group):
        conflict_citations = [
            Citation(
                doc_id=h.doc.doc_id,
                effective_from=h.doc.effective_from,
                quote=h.doc.text,
            )
            for h in same_group
        ]
        conflict_ids = ", ".join(c.doc_id for c in conflict_citations)
        return RagResponse(
            status="abstain",
            answer=(
                f"동일 주제의 유효 규정({conflict_ids})이 서로 충돌합니다. "
                "정정 전까지 자동 안내를 보류하며 담당자 확인이 필요합니다."
            ),
            citations=conflict_citations,
            abstain_reason="conflicting_policies",
            retrieved_doc_ids=retrieved_ids,
        )

    # 4. Mandatory verbatim citation builder
    citation = Citation(
        doc_id=top.doc.doc_id,
        effective_from=top.doc.effective_from,
        quote=top.doc.text,
    )
    answer = f"[{citation.doc_id} · 시행일 {citation.effective_from}] {citation.quote}"
    return RagResponse(
        status="answered",
        answer=answer,
        citations=[citation],
        abstain_reason=None,
        retrieved_doc_ids=retrieved_ids,
    )
