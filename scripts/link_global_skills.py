#!/usr/bin/env python3
"""Link genuinely cross-project skills from this repo's skills/ folder into
~/.claude/skills/ so every project uses the one source-controlled copy here.

- Linux/macOS: a directory symlink per skill.
- Windows: a directory junction per skill (no admin rights or Developer Mode
  needed, unlike symlinks).

Each skill is an Agent Skills (agentskills.io) folder: skills/<name>/SKILL.md.
The canonical copies live in skills/, not .claude/skills/, so Claude Code does
not also load them as project skills (which would list each one twice here).

Idempotent: safe to re-run, including after cloning onto a new machine.
Anything already at a destination that isn't the right link is moved to
~/.claude/skill-backups/ (outside the skills folder, so Claude Code doesn't load
the backup as a duplicate skill). Also retires the legacy flat-file links in
~/.claude/commands/ from the earlier .claude/commands/ layout, and links left
from renamed skills (recap -> wrap-up).

Note: the links follow whatever branch is checked out in this repo. Checking
out a branch without skills/ makes these skills disappear everywhere until
you switch back.
"""
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_DIR / "skills"
CLAUDE_DIR = Path.home() / ".claude"
DEST_DIR = CLAUDE_DIR / "skills"
BACKUP_DIR = CLAUDE_DIR / "skill-backups"
LEGACY_COMMANDS_DIR = CLAUDE_DIR / "commands"

# Skills used across projects, not just second_brain (wrap-up and pick-up talk
# to the second-brain MCP server, which is registered user-wide). pan/synth/
# transcript/get_pans are only run from within this repo, so they stay in
# .claude/commands/.
GLOBAL_SKILLS = ["wrap-up", "grill-me", "pick-up"]

# Skill links from earlier names, removed if they still point into this repo.
# "recap" became "wrap-up" because Claude Code has a built-in /recap command.
RETIRED_SKILLS = ["recap"]

# Flat command files from the pre-skills layout that may still be linked.
LEGACY_COMMANDS = ["recap.md", "grill-me.md"]


def is_link(path: Path) -> bool:
    """True for a symlink, or (on Windows) a directory junction."""
    is_junction = getattr(path, "is_junction", None)  # Python 3.12+
    return path.is_symlink() or bool(is_junction and is_junction())


def points_to(path: Path, target: Path) -> bool:
    return is_link(path) and os.path.realpath(path) == os.path.realpath(target)


def backup(path: Path) -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    dest = BACKUP_DIR / f"{path.name}.bak.{datetime.now():%Y%m%d%H%M%S}"
    shutil.move(str(path), str(dest))
    return dest


def make_link(link: Path, target: Path) -> None:
    if sys.platform == "win32":
        import _winapi  # CPython stdlib; creates a junction without a shell

        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def link_skills() -> None:
    DEST_DIR.mkdir(parents=True, exist_ok=True)

    for name in GLOBAL_SKILLS:
        src = SRC_DIR / name
        dest = DEST_DIR / name

        if not (src / "SKILL.md").exists():
            print(f"skip: {name} has no SKILL.md in {src}")
            continue

        if points_to(dest, src):
            print(f"ok: {name} already linked")
            continue

        if dest.exists() or is_link(dest):
            print(f"backed up existing {dest} -> {backup(dest)}")

        make_link(dest, src)
        print(f"linked: {dest} -> {src}")


def remove_link(path: Path) -> None:
    """Remove a symlink or junction itself, never what it points to."""
    try:
        path.unlink()
    except (IsADirectoryError, PermissionError):
        os.rmdir(path)  # Windows junctions are removed as empty directories


def retire_old_skill_names() -> None:
    for name in RETIRED_SKILLS:
        dest = DEST_DIR / name
        if not is_link(dest):
            continue  # absent, or a real folder that isn't ours: leave it
        target = Path(os.path.realpath(dest))
        if target.parent == SRC_DIR.resolve():
            remove_link(dest)
            print(f"removed retired skill link: {dest}")


def retire_legacy_commands() -> None:
    for filename in LEGACY_COMMANDS:
        path = LEGACY_COMMANDS_DIR / filename
        if not (path.exists() or path.is_symlink()):
            continue
        if path.is_symlink():
            # Just a link into a repo (now usually dangling); nothing to keep.
            path.unlink()
            print(f"removed legacy link: {path}")
        else:
            print(f"backed up legacy command {path} -> {backup(path)}")


def main() -> None:
    link_skills()
    retire_old_skill_names()
    retire_legacy_commands()


if __name__ == "__main__":
    main()
