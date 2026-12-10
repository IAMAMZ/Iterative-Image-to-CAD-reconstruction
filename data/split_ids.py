"""Part ids of a data split: `<split>/ids.txt` holds one `<group>/<id>` (or bare `<id>`) per line."""
from pathlib import Path


def read_ids(split: Path) -> list[str]:
    return [l.split("/")[-1] for l in (Path(split) / "ids.txt").read_text().split()]
