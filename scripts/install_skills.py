#!/usr/bin/env python3
"""Plan or copy selected portable skills to one project root. No overwrites."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Sequence

if __package__:
    from .validate_skills import validate_skill
else:
    from validate_skills import validate_skill


SOURCE = Path(__file__).resolve().parents[1] / "skills"
LAYOUTS = (".agents", ".cursor", ".gemini", ".codex", ".claude")


def linked(path: Path) -> bool:
    # Junctions on Windows need the same treatment as symlinks.
    if path.is_symlink() or bool(getattr(path, "is_junction", lambda: False)()):
        return True
    return (os.name == "nt" and path.exists() and
            bool(getattr(path.lstat(), "st_file_attributes", 0) & 1024))


def present(path: Path) -> bool:
    return path.exists() or linked(path)


def files_in(root: Path) -> dict[Path, bytes]:
    """Inventory a selected skill only; refuse links or non-regular files."""
    if linked(root) or not root.is_dir():
        raise ValueError(f"not an ordinary skill directory: {root}")
    result: dict[Path, bytes] = {}
    for path in sorted(root.rglob("*")):
        if linked(path):
            raise ValueError(f"linked content in skill: {path}")
        name = path.name.lower()
        if (name == ".env" or name.startswith(".env.") or
                name in {".git", ".ssh", "__pycache__"} or
                path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".pyc"}):
            raise ValueError(f"unexpected local/credential-like path in skill: {path}")
        if path.is_file():
            result[path.relative_to(root)] = path.read_bytes()
        elif not path.is_dir():
            raise ValueError(f"non-regular content in skill: {path}")
    return result


def check_target_root(project: Path, layout: str) -> Path:
    root = project / layout / "skills"
    for p in (root.parent, root):
        if linked(p) or (present(p) and not p.is_dir()):
            raise ValueError(f"cannot install through a link or non-directory: {p}")
    return root


def name_matches(root: Path, name: str) -> list[Path]:
    if not present(root):
        return []
    if not root.is_dir():
        raise ValueError(f"cannot inspect skill directory: {root}")
    return [p for p in root.iterdir() if p.name.casefold() == name.casefold()]


def main(argv: Sequence[str] | None = None, *, source: Path = SOURCE, home: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Existing destination project root")
    parser.add_argument("--layout", choices=("agents", "cursor"), default="agents",
                        help="Default portable layout, or Cursor-specific layout")
    parser.add_argument("--apply", action="store_true", help="Copy after all checks; otherwise plan only")
    parser.add_argument("--all", action="store_true", help="Select all distributed skills")
    parser.add_argument("names", nargs="*", help="Explicit skill identifiers")
    args = parser.parse_args(argv)
    if args.all == bool(args.names):
        parser.error("select skill identifiers or --all, not both")
    try:
        project = args.project.resolve(strict=True)
        home = (home or Path.home()).resolve()
        if not project.is_dir() or project == home:
            raise ValueError("--project must be an existing project directory, not your home")
        available = {
            path.name: path for path in source.iterdir()
            if path.is_dir() and (path / "SKILL.md").is_file()
        }
        names = sorted(available) if args.all else list(dict.fromkeys(args.names))
        unknown = set(names) - set(available)
        if unknown or not names:
            raise ValueError("unknown or empty skill selection: " + ", ".join(sorted(unknown)))
        target_root = check_target_root(project, "." + args.layout)
        roots = {base / layout / "skills" for base in (project, home) for layout in LAYOUTS}
        plan: list[tuple[Path, dict[Path, bytes]]] = []
        failures = []
        for name in names:
            src = available[name]
            data = files_in(src)
            errors = validate_skill(src / "SKILL.md")
            if errors:
                raise ValueError(f"invalid source {name}: " + "; ".join(errors))
            dst = target_root / name
            matches = [p for root in sorted(roots) for p in name_matches(root, name)]
            if name == "japanese-text-editor":
                matches.extend(p for p in (project / ".cursor/rules/tensaku-jiro.mdc",)
                               if present(p))
            if name == "engineering-delivery-shiro":
                matches.extend(p for root in sorted(roots)
                               for p in name_matches(root, "engineering-delivery-saburo"))
            if any(p != dst for p in matches):
                failures.append(f"CONFLICT {name}: alternate installation/rule found: " +
                                ", ".join(str(p) for p in matches if p != dst))
                continue
            if present(dst):
                if not linked(dst) and dst.is_dir() and files_in(dst) == data:
                    print(f"SKIP {name}: identical directory exists")
                else:
                    failures.append(f"CONFLICT {name}: different destination exists: {dst}")
                continue
            print(f"PLAN {name}: {dst} ({len(data)} files)")
            plan.append((dst, data))
        if failures:
            for failure in failures:
                print(failure, file=sys.stderr)
            print("No changes made; review existing copies before continuing.", file=sys.stderr)
            return 1
        if not args.apply:
            print("Dry run: no files written. Add --apply to create only missing skills.")
            return 0
        for dst, data in plan:
            # Recheck destination and create it exclusively; never overwrite a skill.
            check_target_root(project, "." + args.layout)
            target_root.mkdir(parents=True, exist_ok=True)
            dst.mkdir(exist_ok=False)
            for rel, content in data.items():
                path = dst / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as handle:
                    handle.write(content)
            if files_in(dst) != data:
                raise OSError(f"readback mismatch: {dst}")
            print(f"INSTALLED {dst.name}: {len(data)} files verified")
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print("Existing files were not intentionally overwritten. Inspect any newly created folder before retry.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
