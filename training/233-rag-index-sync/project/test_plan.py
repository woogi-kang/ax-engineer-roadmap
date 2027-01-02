from datetime import date

from plan import make_plan
from source import read_docs


def chunk(**changes):
    return {"title": "배송", "scope": "고객", "starts_on": date(2026, 1, 1), "ends_on": None, "hash": "a"} | changes


def test_four_groups():
    source = {("a.md", 1): chunk(), ("a.md", 2): chunk(hash="b"), ("b.md", 1): chunk()}
    index = {("a.md", 1): chunk(), ("a.md", 2): chunk(hash="old"), ("c.md", 1): chunk()}
    assert make_plan(source, index) == {
        "새것": [("b.md", 1)],
        "바뀐 것": [("a.md", 2)],
        "그대로": [("a.md", 1)],
        "지워진 것": [("c.md", 1)],
    }


def test_scope_change_is_a_change():
    plan = make_plan({("a.md", 1): chunk(scope="관리자")}, {("a.md", 1): chunk()})
    assert plan["바뀐 것"] == [("a.md", 1)]


def test_same_twice():
    docs = read_docs()
    assert make_plan(docs, docs)["그대로"] == list(docs)
