"""Inspect an idle, user-owned directory or compare it with a separate copy."""

import argparse
import hashlib
import os
import stat
import sys
from pathlib import Path


def require(ok, reason, path):
    if not ok:
        raise ValueError(f"{reason} at {str(path)!r}")


def identity(s):
    return s.st_dev, s.st_ino


def stamp(s):
    return identity(s), s.st_ctime_ns, s.st_mtime_ns, s.st_size


def real_root(path):
    require(not path.is_symlink() and path.is_dir(), "Expected real directory", path)
    return path.resolve(strict=True)


def inventory(root):
    """Use the first sorted path as a stable label for each hard-link group."""
    device = root.stat().st_dev
    rows, stamps, groups = {}, {}, {}

    def visit(path):
        rel = path.relative_to(root)
        s = path.lstat()
        mode = s.st_mode
        require(s.st_uid == os.geteuid(), "Different owner", path)
        require(s.st_dev == device, "Nested filesystem", path)
        stamps[rel] = stamp(s)
        detail = None
        if stat.S_ISDIR(mode):
            for child in sorted(path.iterdir()):
                visit(child)
        elif stat.S_ISREG(mode):
            group = groups.setdefault(identity(s), [rel, s.st_nlink])
            group[1] -= 1
            detail = (group[0], s.st_size)
        elif stat.S_ISLNK(mode):
            detail = os.readlink(path)
            require(s.st_nlink == 1, "Hard-linked symlink", path)
            require(not os.path.isabs(detail), "Absolute symlink", path)
            parent = path.parent
            for part in Path(detail).parts:
                parent = parent.parent if part == ".." else parent / part
                require(parent.is_relative_to(root), "Link leaves tree", path)
            require(path.resolve(strict=True).is_relative_to(root), "External symlink", path)
        else:
            raise ValueError(f"Special file at {str(path)!r}")
        rows[rel] = (mode, s.st_gid, detail)

    visit(root)
    for first, remaining in groups.values():
        require(remaining == 0, "Hard link outside tree", root / first)
    return rows, stamps


def sha256(path, expected):
    h = hashlib.sha256()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        s = os.fstat(fd)
        require(stat.S_ISREG(s.st_mode) and stamp(s) == expected, "File changed", path)
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.digest()


def compare(source, copy):
    a, b = real_root(source), real_root(copy)
    require(not (a.samefile(b) or a in b.parents or b in a.parents), "Overlapping roots", b)
    left, before = inventory(a)
    right, after = inventory(b)
    for rel in left.keys() ^ right.keys():
        raise ValueError(f"Missing or extra path {str(rel)!r}")
    count = total = 0
    for rel, row in left.items():
        require(row == right[rel], "Type, permissions, group, size or links differ", rel)
        mode, _, detail = row
        if stat.S_ISREG(mode) and rel == detail[0]:
            require(
                sha256(a / rel, before[rel]) == sha256(b / rel, after[rel]), "SHA-256 mismatch", rel
            )
            count += 1
            total += detail[1]
    for root, stamps in ((a, before), (b, after)):
        for rel, saved in stamps.items():
            require(stamp((root / rel).lstat()) == saved, "Tree changed during check", root / rel)
    print(f"PASS  {len(left) - 1} entries, {count} distinct files, {total} bytes hashed per tree")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--inspect", action="store_true", help="check source layout only")
    action.add_argument("copy", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        if args.inspect:
            rows, _ = inventory(real_root(args.source))
            print(f"Layout only  {len(rows) - 1} entries, no copy verified")
        else:
            compare(args.source, args.copy)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"STOP  {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
