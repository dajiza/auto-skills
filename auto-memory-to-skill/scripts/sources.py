"""Read-only inventory of project memory candidates. Never print memory bodies."""
import argparse
import json
import os
from pathlib import Path
import re

# Layouts can change. Reject unscoped records instead of matching a project name in prose.
CWD = re.compile(r"^\s*(?:[-*]\s+)?(?:cwd|project_root|working_directory):\s*(.+?)\s*$", re.I)
REF = re.compile(r"(?:\(|,\s*)cwd=([^,)]+)(?=[,)])")
BOUNDARY = {"raw_memories.md": "## Thread ", "MEMORY.md": "# Task Group:"}


def home(key, default):
    return Path(os.environ.get(key) or Path.home()/default).expanduser().absolute()


def inside(value, root):
    path = Path(value.strip().strip("`'\""))
    if not path.is_absolute() or '..' in path.parts:
        return False
    # Do not follow paths or contact volumes mentioned in generated text.
    return root == path or root in path.parents


def sections(path, lines):
    marker = BOUNDARY.get(path.name)
    if not marker:
        yield 0, len(lines)
        return
    starts = [i for i, line in enumerate(lines) if line.startswith(marker)]
    for index, start in enumerate(starts):
        yield start, starts[index+1] if index+1 < len(starts) else len(lines)


class UnknownLayout(Exception):
    pass


def candidates(path, project):
    lines = path.read_text(encoding="utf-8").splitlines()
    ranges = list(sections(path, lines))
    if not ranges and any(line.strip() for line in lines):
        if [line.strip() for line in lines if line.strip()] != ["# Raw Memories", "No raw memories yet."]:
            raise UnknownLayout
    for start, end in ranges:
        fields = []
        for line in lines[start:end]:
            match = CWD.match(line)
            if match:
                fields.append(match.group(1))
            if path.name == "MEMORY.md":
                fields.extend(REF.findall(line))
        if not fields:
            yield None
        elif all(inside(field, project) for field in fields):
            yield {"path": str(path), "first": start+1, "last": end}


def files(folder):
    if not folder.is_dir() or folder.is_symlink():
        return []
    return sorted(p for p in folder.glob("*.md") if not p.is_symlink() and p.is_file())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="absolute repository root")
    parser.add_argument("--only", choices=["claude", "codex"])
    args = parser.parse_args()
    if not args.project.is_absolute() or not args.project.is_dir():
        parser.error("project must be an existing absolute directory")
    project = args.project.resolve()
    if project.parent == project or project == Path.home().resolve():
        parser.error("select one project, not a filesystem or home root")
    result = dict(claude=[], codex=[], stores=[], unscoped=0, unreadable=0, unrecognized=0)
    if args.only != "codex":
        # A directory-name convention is only a candidate, not proof of identity.
        slug = re.sub(r"[^A-Za-z0-9_-]", "-", str(project))
        folder = home("CLAUDE_CONFIG_DIR", ".claude")/"projects"/slug/"memory"
        if not folder.parent.is_symlink() and not folder.parent.parent.is_symlink():
            result["claude"] = [str(p) for p in files(folder)]
    if args.only != "claude":
        for name in ("memories", "memories_v2"):
            store = home("CODEX_HOME", ".codex")/name
            if store.is_symlink() or not store.is_dir():
                continue
            result["stores"].append(name)
            paths = [p for p in files(store) if p.name in BOUNDARY]
            for path in paths + files(store/"rollout_summaries"):
                try:
                    for item in candidates(path, project):
                        if item is None:
                            result["unscoped"] += 1
                        else:
                            result["codex"].append(item)
                except UnknownLayout:
                    result["unrecognized"] += 1
                except (OSError, UnicodeError):
                    result["unreadable"] += 1
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
