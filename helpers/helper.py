import os
from typing import List,Optional
import shutil
from pathlib import Path
import typer

def complete_path(incomplete: str) -> List[str]:
    base = os.path.expanduser(incomplete) if incomplete else "."
    folder, prefix = os.path.split(base)
    folder = folder or "."
    try:
        entries = os.listdir(folder)
    except OSError:
        return []
    matches = []
    for name in entries:
        full = os.path.join(folder, name)
        if name.startswith(prefix) and os.path.isdir(full):
            matches.append(os.path.join(os.path.dirname(incomplete), name) + os.sep)
    return sorted(matches)

def _move_unique(src: Path, dest: Path):
    for f in src.rglob("*"):
        if not f.is_file() or f.suffix == ".part":
            continue
        target, n = dest / f.name, 1
        while target.exists():
            target = dest / f"{f.stem}_{n}{f.suffix}"
            n += 1
        shutil.move(str(f), str(target))

def _choice(allowed: tuple):
    def check(value: Optional[str]):
        if value is None:
            return None
        if value.lower() not in allowed:
            raise typer.BadParameter(f"{value!r} is not one of {', '.join(allowed)}.")
        return value.lower()
    return check