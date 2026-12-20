import os
from typing import List,Optional
import shutil
from pathlib import Path
import re

import typer

from download import expand_playlist
from errors.errors import DownloadFailure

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

def dedupe_urls(urls:list[str])->list[str]:
    unique = list(dict.fromkeys(u.strip() for u in urls))
    if len(unique) < len(urls):
        typer.secho(f"Skipped {len(urls) - len(unique)} duplicate URL(s).",
                    fg=typer.colors.BRIGHT_YELLOW)
    return unique

def _expand_all(urls:list[str])->list[str]:
    expanded=[]
    for url in urls:
        try:
            expanded.extend(expand_playlist(url))
        except DownloadFailure:
            expanded.append(url)
    return expanded

def parse_time(value:str|None) -> float|None:
    "Converts '90', '1:30' or '1:02:03.5' to seconds"
    if value is None:
        return None
    if not re.fullmatch(r"(\d+:){0,2}\d+(\.\d+)?", value):
        raise typer.BadParameter(f"{value!r} is not a valid time. Use SS, MM:SS or HH:MM:SS.")
    seconds=0.0
    for part in value.split(":"):
        seconds=seconds*60+float(part)
    return seconds
