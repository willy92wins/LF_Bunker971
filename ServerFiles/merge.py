"""Create new, merged Central Economy XML files for Refugio 971."""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLOORS = {"land_lfb971_l0" + str(i) for i in range(1, 5)}


def merge(source, patch, root_name, tag, expected):
    original = source.read_bytes()
    original.decode("utf-8-sig")
    root = ET.fromstring(original)
    template = ET.parse(patch).getroot()
    if root.tag != root_name or template.tag != root_name:
        raise ValueError(f"{source.name}: expected <{root_name}>")
    items = list(template)
    names = [e.get("name", "").casefold() for e in items]
    if set(names) != expected or len(items) != len(expected) or any(e.tag != tag for e in items):
        raise ValueError(f"Unexpected template contents in {patch}")
    conflicts = expected.intersection(e.get("name", "").casefold() for e in root.findall(tag))
    if conflicts:
        raise ValueError(f"{source.name}: already contains {', '.join(sorted(conflicts))}. "
                         "Check existing entries first.")
    # Insert before the real closing tag. Keep the original bytes and comments.
    endings = list(re.finditer(rb"</" + root_name.encode("ascii") + rb"\s*>", original))
    if len(endings) != 1:
        raise ValueError(f"Expected one explicit closing tag in {source.name}")
    nl = b"\r\n" if b"\r\n" in original else b"\n"
    section = [b"    <!-- Refugio 971 Koman R4 -->"]
    for entry in items:
        entry.tail = None
        section.append(b"    " + ET.tostring(entry, encoding="utf-8").replace(b"\n", nl))
    offset = endings[0].start()
    result = original[:offset] + nl + nl.join(section) + nl + original[offset:]
    new_root = ET.fromstring(result)
    if len(new_root) != len(root) + len(items):
        raise ValueError(f"Incorrect group count in {source.name}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path, help="Existing ChernarusPlus mission directory")
    parser.add_argument("output", type=Path, help="New directory outside the mission")
    parser.add_argument("--card", action="store_true", help="Add PunchedCard to db/types.xml (Police)")
    args = parser.parse_args()
    src, dst = args.mission.resolve(), args.output.resolve()
    if not src.is_dir() or dst == src or src in dst.parents or dst.exists():
        raise ValueError("Choose an existing mission and a NEW output folder outside it.")
    jobs = [("mapgroupproto.xml", "prototype", "group", FLOORS),
            ("mapgrouppos.xml", "map", "group", FLOORS)]
    if args.card:
        jobs.append(("db/types.xml", "types", "type", {"punchedcard"}))
    results = {}
    for rel, root, tag, expected in jobs:
        path = src / rel
        results[rel] = merge(path, HERE / "Koman" / path.name, root, tag, expected)
    dst.mkdir(parents=True, exist_ok=False)
    for rel, data in results.items():
        path = dst / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(data)
        if path.read_bytes() != data:
            raise OSError(f"Readback failed for {path}")
        print(f"Prepared {path}")
    print("Review the copies before deploying. The original mission was left untouched.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ET.ParseError) as error:
        sys.exit(f"Stopped. Do not deploy partial output. {error}")