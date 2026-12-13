"""The one-off rewrite of seed files from phases to topics."""

import importlib.util
from pathlib import Path

import yaml

_SPEC = importlib.util.spec_from_file_location(
    "migrate_seed_topics", Path(__file__).resolve().parents[1] / "scripts/migrate_seed_topics.py"
)
script = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(script)

TRACK = """\
# Kept comment.
number: 1
title: One
between:
  claim: intro
moments:
  - at: "0:45"
    claim: sound
# Also kept: it belongs to the claims.
claims:
  - id: intro
    type: trivia
    depth: listen
    body: "a"
  - id: sound
    type: artist_intent
    body: "b"
  - id: later
    type: fact
    phase: after   # trailing note
    depth: study
    body: "c"
"""


def test_rewrites_claims_and_keeps_comments():
    new, report = script.migrate_yaml(TRACK, "x", {}, seed=True)
    assert "# Kept comment." in new and "# Also kept" in new and "# trailing note" in new
    data = yaml.safe_load(new)
    assert set(data) == {"number", "title", "claims"}
    assert [(c["topic"], c.get("depth")) for c in data["claims"]] == [
        ("making", "summary"),
        ("meaning", None),
        ("reception", "deep"),
    ]
    assert not any("phase" in c for c in data["claims"])
    assert report[0] == "x/intro\tbetween\ttrivia\tmaking"


def test_running_twice_changes_nothing():
    once, _ = script.migrate_yaml(TRACK, "x", {}, seed=True)
    assert script.migrate_yaml(once, "x", {}, seed=True) == (once, [])
