"""One-off: move the seed files and finder proposals from listening phases to topics.

    uv run python scripts/migrate_seed_topics.py --dry-run   # report only
    uv run python scripts/migrate_seed_topics.py             # rewrite the files

It edits the text in place, using the YAML parser only to find positions, so comments and key
order survive. Prints one line per claim: key, old phase, type, new topic (and why, where the
default mapping was overridden). Safe to run again: claims that already have a topic are left.
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

CONTENT = Path(__file__).resolve().parents[3] / "content" / "albums"
DEPTHS = {"listen": "summary", "study": "deep"}
REMOVED_BLOCKS = ("between", "moments", "annotations")


def _group(topic: str, why: str, *ids: str) -> dict[str, tuple[str, str]]:
    return {i: (topic, why) for i in ids}


def _auto(*numbers: int) -> list[str]:
    return [f"auto-{n:03d}" for n in numbers]


# Hand-checked claims where a more specific topic than the default fits.
OVERRIDES: dict[str, dict[str, tuple[str, str]]] = {
    "animals": {
        **_group(
            "making",
            "about writing, recording or the artwork",
            "britannia-row",
            "old-songs",
            "no-wright-credit",
            "cover-concept",
            "pig-escape",
            "pig-size",
        ),
        **_group(
            "meaning",
            "about what the record or song is saying",
            "orwell-concept",
            "cartoon-sketch",
            "punk-album",
            "dogs-about",
            "pigs-the-pigs",
            "sheep-about",
        ),
        **_group("legacy", "led to later work", "montreal"),
    },
    "ants-from-up-there": {
        **_group(
            "making",
            "about writing, recording or the artwork",
            *_auto(1, 3, 7, 9, 10, 28, 50, 52, 77, 24, 26, 93, 94),
        ),
        **_group("meaning", "about themes, titles or references", *_auto(12, 17, 22, 27, 44, 45)),
        **_group("meaning", "about themes, titles or references", *_auto(69, 70, 73, 83)),
        **_group("background", "the singer leaving, around the release", *_auto(2, 29, 30)),
        **_group("background", "the singer leaving, around the release", *_auto(60, 85, 88)),
    },
    "it-goes-on-westside-cowboy": {
        **_group(
            "making",
            "about writing, recording or how the band plays",
            *_auto(1, 2, 6, 7, 8, 9, 10, 11, 12, 18, 32, 40, 41, 43, 56, 57, 59, 62, 87),
        ),
        **_group("meaning", "about the lyrics' themes", *_auto(3)),
        **_group("background", "the video, not the record's reception", *_auto(64)),
    },
    "knock-knock-smog": {
        **_group(
            "making",
            "about writing, recording or who played",
            *_auto(1, 2, 3, 10, 11, 12, 13, 32, 33, 35, 49),
        ),
        **_group("meaning", "about themes or what a song depicts", *_auto(17, 36, 37, 38, 46)),
        **_group("legacy", "a later artist covering the song", *_auto(5)),
    },
}


def default_topic(phase: str, claim_type: str) -> str:
    if phase == "before":
        return "background"
    if phase == "after":
        return "reception"
    if claim_type in ("artist_intent", "interpretation"):
        return "meaning"
    return "making"


def _items(mapping: yaml.MappingNode) -> dict[str, tuple[yaml.Node, yaml.Node]]:
    return {k.value: (k, v) for k, v in mapping.value}


def _usage(root: yaml.MappingNode) -> dict[str, str]:
    """claim id -> phase implied by how a track file uses it."""
    top = _items(root)
    used: dict[str, str] = {}
    if "between" in top:
        used[_items(top["between"][1])["claim"][1].value] = "between"
    for block in ("moments", "annotations"):
        if block in top:
            for entry in top[block][1].value:
                used[_items(entry)["claim"][1].value] = "during"
    return used


def _line_start(text: str, index: int) -> int:
    return text.rfind("\n", 0, index) + 1


def _block_removals(text: str, root: yaml.MappingNode) -> list[tuple[int, int, str]]:
    """Spans of the top-level blocks to delete. Comments just above the next key stay."""
    edits = []
    for position, (key, _) in enumerate(root.value):
        if key.value not in REMOVED_BLOCKS:
            continue
        start = _line_start(text, key.start_mark.index)
        following = root.value[position + 1 :]
        end = _line_start(text, following[0][0].start_mark.index) if following else len(text)
        lines = text[start:end].splitlines(keepends=True)
        while len(lines) > 1 and (not lines[-1].strip() or lines[-1].startswith("#")):
            end -= len(lines.pop())
        edits.append((start, end, ""))
    return edits


def migrate_yaml(
    text: str, slug: str, known: dict[str, str], *, seed: bool
) -> tuple[str, list[str]]:
    """(new text, report lines). `known` maps claim bodies to topics already chosen in the seed."""
    root = yaml.compose(text, Loader=yaml.SafeLoader)
    if root is None:
        return text, []
    used = _usage(root) if seed else {}
    edits = _block_removals(text, root) if seed else []
    report = []
    claims = _items(root).get("claims")
    for claim in claims[1].value if claims else []:
        fields = _items(claim)
        if "topic" in fields:
            continue
        if claim.flow_style:
            raise ValueError(f"{slug}: a claim is written inline; migrate it by hand")
        cid = fields["id"][1].value
        claim_type = fields["type"][1].value
        body = fields["body"][1].value
        phase = used.get(cid) or (fields["phase"][1].value if "phase" in fields else None)
        if phase is None:
            raise ValueError(f"{slug}/{cid}: no phase to map from")
        topic, why = default_topic(phase, claim_type), ""
        if seed and cid in OVERRIDES.get(slug, {}):
            chosen, reason = OVERRIDES[slug][cid]
            if chosen != topic:
                topic, why = chosen, f"override (default {topic}): {reason}"
        elif not seed and body in known and known[body] != topic:
            why = f"override (default {topic}): same claim as in the seed"
            topic = known[body]
        if seed:
            known[body] = topic

        if "phase" in fields:
            key, value = fields["phase"]
            edits.append((key.start_mark.index, value.end_mark.index, f"topic: {topic}"))
        else:
            key, value = fields["type"]
            at = text.find("\n", value.end_mark.index) + 1
            edits.append((at, at, f"{' ' * key.start_mark.column}topic: {topic}\n"))
        if "depth" in fields:
            value = fields["depth"][1]
            if value.value in DEPTHS:
                edits.append((value.start_mark.index, value.end_mark.index, DEPTHS[value.value]))
        report.append("\t".join(filter(None, [f"{slug}/{cid}", phase, claim_type, topic, why])))

    for start, end, new in sorted(edits, reverse=True):
        text = text[:start] + new + text[end:]
    return text, report


def migrate_json(text: str, known: dict[str, str]) -> str:
    """A run's proposal.json, which `promote`, `score` and `verify-eval` read back."""
    data = json.loads(text)
    candidates = []
    for old in data["candidates"]:
        if "topic" in old:
            candidates.append(old)
            continue
        phase = old.get("phase") or ("during" if old.get("subject") == "track" else "before")
        topic = known.get(old["body"]) or default_topic(phase, old["type"])
        new = {}
        for key, value in old.items():
            if key == "phase":
                new["topic"] = topic
            elif key == "depth":
                new[key] = DEPTHS.get(value, value)
            else:
                new[key] = value
        new.setdefault("topic", topic)
        candidates.append(new)
    data["candidates"] = candidates
    return json.dumps(data, indent=1, ensure_ascii=False) + ("\n" if text.endswith("\n") else "")


def _rewrite(path: Path, change, dry_run: bool) -> bool:
    raw = path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    old = raw.replace("\r\n", "\n")
    new = change(old)
    if new == old:
        return False
    if not dry_run:
        path.write_bytes((new.replace("\n", "\r\n") if crlf else new).encode("utf-8"))
    return True


def migrate(content: Path, *, dry_run: bool) -> list[str]:
    out: list[str] = []
    changed = 0
    for album in sorted(p for p in content.iterdir() if p.is_dir()):
        slug = album.name
        known: dict[str, str] = {}
        seed_files = [album / "album.yaml", *sorted((album / "tracks").glob("*.yaml"))]
        proposals = sorted(album.glob("proposals/*/proposal.yaml"))
        for path, seed in [(p, True) for p in seed_files] + [(p, False) for p in proposals]:
            lines: list[str] = []

            def change(text, slug=slug, known=known, seed=seed, lines=lines):
                new, found = migrate_yaml(text, slug, known, seed=seed)
                lines.extend(found)
                return new

            changed += _rewrite(path, change, dry_run)
            if lines:
                out.append(f"# {path.relative_to(content).as_posix()}")
                out.extend(lines)
        for path in sorted(album.glob("proposals/*/proposal.json")):
            changed += _rewrite(path, lambda text, known=known: migrate_json(text, known), dry_run)
    verb = "would change" if dry_run else "changed"
    out.append(f"# {verb} {changed} file(s)")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true", help="report only, change nothing")
    parser.add_argument("--content", type=Path, default=CONTENT)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(migrate(args.content, dry_run=args.dry_run)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
