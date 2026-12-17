"""Pre-retrieval ACL and latest-version governed BM25 + TF-IDF hybrid document search."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

from .db import WorkbenchDB

BM25_K1 = 1.5
BM25_B = 0.75
BM25_WEIGHT = 0.65
TFIDF_WEIGHT = 0.35
HEADING_BOOST = 0.15
TITLE_BOOST = 0.08
EXACT_PHRASE_BOOST = 0.05

TOKEN_RE = re.compile(r"제\d+조|[a-zA-Z0-9]+(?:\.[0-9]+)?%?|[가-힣]+")
_HANGUL_RE = re.compile(r"^[가-힣]+$")

# Common Korean trailing particles / polite request endings stripped only when a >=2 char stem remains
_KO_SUFFIXES: tuple[str, ...] = (
    "으로부터",
    "해주세요",
    "확인해줘",
    "알려줘",
    "로부터",
    "에서는",
    "에서도",
    "으로는",
    "으로도",
    "하세요",
    "합니다",
    "해줘",
    "하며",
    "한다",
    "하는",
    "하여",
    "에서",
    "으로",
    "에게",
    "부터",
    "까지",
    "처럼",
    "보다",
    "하고",
    "이며",
    "에는",
    "에도",
    "이나",
    "은",
    "는",
    "이",
    "가",
    "을",
    "를",
    "의",
    "에",
    "와",
    "과",
    "로",
    "도",
    "만",
)


def _normalize_token(token: str) -> str:
    tok = token.lower()
    if _HANGUL_RE.match(tok):
        for suffix in _KO_SUFFIXES:
            if tok.endswith(suffix) and len(tok) - len(suffix) >= 2:
                return tok[: -len(suffix)]
    return tok


def _tokenize(text: str) -> list[str]:
    """Return normalized word-level tokens (preserving term frequency)."""
    tokens: list[str] = []
    for raw in TOKEN_RE.findall(text):
        norm = _normalize_token(raw)
        if len(norm) >= 2:
            tokens.append(norm)
    return tokens


def _extract_tfidf_terms(text: str) -> list[str]:
    """Return word tokens plus Hangul character 2/3-grams for Korean compound recall."""
    words = _tokenize(text)
    terms: list[str] = list(words)
    for word in words:
        if _HANGUL_RE.match(word):
            wlen = len(word)
            for i in range(wlen - 1):
                terms.append(f"c2:{word[i : i + 2]}")
            if wlen >= 3:
                for i in range(wlen - 2):
                    terms.append(f"c3:{word[i : i + 3]}")
    return terms


def _build_hit(chunk: dict[str, Any], score: float) -> dict[str, Any]:
    return {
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
        "score": round(score, 4),
        "citation": f"[{chunk['doc_title']} {chunk['version']} · {chunk['clause_id']}]",
    }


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
    """Search document clauses with Pre-Retrieval ACL, latest-version gating, and BM25+TF-IDF hybrid scoring."""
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

    if not eligible:
        return RetrievalResult(
            hits=[],
            excluded_superseded=excluded_superseded,
            excluded_by_acl=excluded_by_acl,
        )

    stripped_query = query.strip()
    if not stripped_query:
        return RetrievalResult(
            hits=[_build_hit(chunk, 1.0) for chunk in eligible[:top_k]],
            excluded_superseded=excluded_superseded,
            excluded_by_acl=excluded_by_acl,
        )

    q_bm25_counts = Counter(_tokenize(stripped_query))
    q_tfidf_counts = Counter(_extract_tfidf_terms(stripped_query))
    if not q_bm25_counts and not q_tfidf_counts:
        return RetrievalResult(
            hits=[],
            excluded_superseded=excluded_superseded,
            excluded_by_acl=excluded_by_acl,
        )

    # Build searchable haystacks strictly over ACL/version-eligible chunks (no IDF leakage).
    haystacks: list[str] = []
    for chunk in eligible:
        table_text = " ".join(
            " ".join(str(cell) for cell in row)
            for tbl in chunk.get("tables", [])
            for row in tbl
        )
        haystacks.append(
            f"{chunk['doc_family_id']} {chunk['doc_title']} {chunk['heading']} "
            f"{chunk['content']} {table_text}"
        )

    n_docs = len(eligible)

    # --- 1. BM25 (k1=1.5, b=0.75) with positive Lucene IDF ---
    doc_bm25_tokens = [_tokenize(h) for h in haystacks]
    doc_bm25_tfs = [Counter(toks) for toks in doc_bm25_tokens]
    doc_lens = [len(toks) for toks in doc_bm25_tokens]
    avgdl = max(sum(doc_lens) / n_docs, 1.0)

    bm25_df: Counter[str] = Counter()
    for tf_map in doc_bm25_tfs:
        bm25_df.update(tf_map.keys())

    bm25_raw_scores: list[float] = []
    for i in range(n_docs):
        dl = doc_lens[i]
        tf_map = doc_bm25_tfs[i]
        raw = 0.0
        for term, q_tf in q_bm25_counts.items():
            tf = tf_map.get(term, 0)
            if tf <= 0:
                continue
            df = bm25_df[term]
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            denom = tf + BM25_K1 * (1.0 - BM25_B + BM25_B * (dl / avgdl))
            raw += q_tf * idf * ((tf * (BM25_K1 + 1.0)) / denom)
        bm25_raw_scores.append(raw)

    max_bm25 = max(bm25_raw_scores, default=0.0)

    # --- 2. Character/Token TF-IDF Cosine Similarity ---
    doc_tfidf_tfs = [Counter(_extract_tfidf_terms(h)) for h in haystacks]
    tfidf_df: Counter[str] = Counter()
    for tf_map in doc_tfidf_tfs:
        tfidf_df.update(tf_map.keys())

    def _tfidf_idf(term: str) -> float:
        return math.log((n_docs + 1.0) / (tfidf_df.get(term, 0) + 1.0)) + 1.0

    q_vec = {
        term: (1.0 + math.log(tf)) * _tfidf_idf(term)
        for term, tf in q_tfidf_counts.items()
    }
    q_norm = math.sqrt(sum(w * w for w in q_vec.values()))

    # --- 3. Combine BM25 + TF-IDF Cosine + Heading/Title Boost ---
    q_word_set = set(q_bm25_counts.keys())
    lowered_query = stripped_query.lower()

    scored: list[tuple[float, int, str, dict[str, Any]]] = []
    for i, chunk in enumerate(eligible):
        norm_bm25 = (bm25_raw_scores[i] / max_bm25) if max_bm25 > 0.0 else 0.0

        d_vec = {
            term: (1.0 + math.log(tf)) * _tfidf_idf(term)
            for term, tf in doc_tfidf_tfs[i].items()
        }
        d_norm = math.sqrt(sum(w * w for w in d_vec.values()))
        if q_norm > 0.0 and d_norm > 0.0:
            dot = sum(q_vec[t] * d_vec[t] for t in q_vec if t in d_vec)
            tfidf_cos = dot / (q_norm * d_norm)
        else:
            tfidf_cos = 0.0

        hybrid_base = (BM25_WEIGHT * norm_bm25) + (TFIDF_WEIGHT * tfidf_cos)
        if hybrid_base <= 0.0:
            continue

        heading_words = set(_tokenize(chunk["heading"]))
        title_words = set(_tokenize(chunk["doc_title"]))
        heading_ratio = (
            len(q_word_set & heading_words) / len(q_word_set) if q_word_set else 0.0
        )
        title_ratio = (
            len(q_word_set & title_words) / len(q_word_set) if q_word_set else 0.0
        )
        exact_phrase = len(lowered_query) >= 2 and (
            lowered_query in chunk["heading"].lower()
            or lowered_query in chunk["doc_title"].lower()
        )
        boost = (
            (HEADING_BOOST * heading_ratio)
            + (TITLE_BOOST * title_ratio)
            + (EXACT_PHRASE_BOOST if exact_phrase else 0.0)
        )
        final_score = hybrid_base + boost
        if final_score > 0.0:
            scored.append(
                (
                    final_score,
                    int(chunk["document_id"]),
                    str(chunk["clause_id"]),
                    _build_hit(chunk, final_score),
                )
            )

    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return RetrievalResult(
        hits=[item[3] for item in scored[:top_k]],
        excluded_superseded=excluded_superseded,
        excluded_by_acl=excluded_by_acl,
    )
