"""tools/consumers.json: who reads iso4217.json (QLF Sentinel CC-5, iso4217 2.0.2 M3).

Ported from slimissa/iso3166 tag v1.15.10 (39241a9), tests/test_consumers_json.py. What changed: iso3166 checks each
field against its docs/JOINS.md. iso4217's docs/JOINS.md names the code-level edges between registries (and not yet the
Financial Conventions or Settlement Calendar ones), not the fields each copy reads, so each field_read is resolved
against schema.json instead, which is stricter: a path the schema does not define fails, and so does a path one group of
non_iso.* lacks. The README's "Consumed by" section must still link each consumer, as in iso3166. Sentinel's own CC-5
check (qlf-sentinel src/qlf_sentinel/clients/collect.py, _cc5) wants name, repo and snapshot_path as strings and
fields_read as a list of strings; the shape test asks for that and no more keys.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
DOC = json.loads((ROOT / "tools" / "consumers.json").read_text(encoding="utf-8"))
CONSUMERS = DOC["consumers"]
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
SEGMENT = re.compile(r"^(\*|[a-z_]+)(\[\])?$")


def _deref(node: dict) -> dict:
    while "$ref" in node:
        name = node["$ref"].rsplit("/", 1)[-1]
        node = SCHEMA.get("definitions", {}).get(name) or SCHEMA.get("$defs", {})[name]
    return node


def _children(node: dict, key: str) -> list[dict]:
    node = _deref(node)
    props = node.get("properties", {})
    if key == "*":
        return [props[k] for k in sorted(props)]
    return [props[key]] if key in props else []


def resolve(path: str) -> list[str]:
    """The problems of one field path: [] when every branch of it exists in schema.json."""
    nodes = [SCHEMA]
    for segment in path.split("."):
        m = SEGMENT.match(segment)
        if not m:
            return [f"{path}: {segment!r} is not a field name, '*', or either with []"]
        nxt = []
        for node in nodes:
            found = _children(node, m.group(1))
            if not found:
                return [f"{path}: {segment!r} is not in schema.json there"]
            for child in found:
                child = _deref(child)
                if m.group(2):
                    if "items" not in child:
                        return [f"{path}: {segment!r} is not an array in schema.json"]
                    child = _deref(child["items"])
                nxt.append(child)
        nodes = nxt
    return []


def test_the_comment_names_the_read_date_and_the_commits():
    assert re.search(r"on \d{4}-\d{2}-\d{2} \(iso3166 [0-9a-f]{7}", DOC["_comment"])
    assert set(DOC) == {"_comment", "consumers"}


def test_each_consumer_has_the_cc5_shape():
    assert CONSUMERS
    for c in CONSUMERS:
        assert set(c) == {"name", "repo", "snapshot_path", "fields_read"}
        assert all(isinstance(c[k], str) and c[k] for k in ("name", "repo", "snapshot_path"))
        assert re.fullmatch(r"slimissa/[\w.-]+", c["repo"])
        assert c["snapshot_path"].endswith("_snapshot.json")
        assert c["fields_read"] and all(isinstance(f, str) for f in c["fields_read"])
        assert len(set(c["fields_read"])) == len(c["fields_read"])


def test_names_and_repos_are_unique():
    assert len({c["name"] for c in CONSUMERS}) == len(CONSUMERS)
    assert len({c["repo"] for c in CONSUMERS}) == len(CONSUMERS)


@pytest.mark.parametrize("consumer", CONSUMERS, ids=lambda c: c["repo"])
def test_every_field_read_resolves_against_schema_json(consumer):
    problems = [p for f in consumer["fields_read"] for p in resolve(f)]
    assert problems == []


def test_the_known_consumers_are_listed():
    # Brief S3 and the search of 2026-12-27: these four vendor a copy of iso4217.json, full or derived.
    assert [c["repo"] for c in CONSUMERS] == ["slimissa/iso3166", "slimissa/corporate-actions",
                                              "slimissa/fin-conventions", "slimissa/settlement-calendar"]


def test_every_consumer_is_linked_in_the_readme_consumed_by_section():
    section = README.split("## Consumed by", 1)[1].split("\n## ", 1)[0]
    for c in CONSUMERS:
        assert f"[{c['name']}](https://github.com/{c['repo']})" in section, c["name"]


@pytest.mark.parametrize("path, ok", [
    ("currencies.active[].code", True),
    ("non_iso.*[].code", True),
    ("meta.updated", True),
    ("currencies.active[].no_such_field", False),
    ("non_iso.*[].numeric", False),        # only special_purpose has numeric
    ("currencies.withdrawn[].classification", False),
    ("currencies[].code", False),          # currencies is an object
    ("Currencies.active", False),
])
def test_the_resolver_itself(path, ok):
    assert (resolve(path) == []) is ok, resolve(path)
