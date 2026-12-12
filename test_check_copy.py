"""Exercise the public verifier on disposable local trees only."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().with_name("check_copy.py")


class CheckCopyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.src, self.dst = self.base / "source", self.base / "copy"
        for root in (self.src, self.dst):
            (root / "empty").mkdir(parents=True)
            (root / ".state").write_bytes(b"abcd")
            (root / "weights").write_bytes(b"model")
            (root / "alias").hardlink_to(root / "weights")
            (root / "latest").symlink_to("weights")

    def check(self, ok, source=None, copy=None):
        result = subprocess.run(
            [sys.executable, "-B", CHECK, source or self.src, copy or self.dst],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, ok, output)
        self.assertNotIn("Traceback (most recent call last)", output)

    def test_separate_copies_with_internal_links(self):
        self.check(True)

    def test_inspection_and_external_hard_links(self):
        self.check(True, copy="--inspect")
        (self.base / "shared").hardlink_to(self.src / "weights")
        self.check(False, copy="--inspect")
        self.check(False)

    def test_link_through_parent_directory(self):
        for root in (self.src, self.dst):
            (root / "detour").symlink_to("../" + root.name + "/weights")
            self.check(False, root, "--inspect")

    def test_nested_relative_link(self):
        for root in (self.src, self.dst):
            (root / "empty" / "weights").symlink_to("../weights")
        self.check(True)

    def test_hidden_content_with_same_size_and_time(self):
        path = self.dst / ".state"
        stamp = (self.src / ".state").stat().st_mtime_ns
        path.write_bytes(b"dcba")
        os.utime(path, ns=(stamp, stamp))
        self.check(False)

    def test_missing_and_extra_entries(self):
        extra = self.dst / "extra"
        extra.touch()
        self.check(False)
        self.check(False, self.dst, self.src)
        extra.unlink()
        (self.dst / "empty").rmdir()
        self.check(False)

    def test_permissions(self):
        for name in (".state", "empty"):
            path = self.dst / name
            mode = path.stat().st_mode & 0o777
            path.chmod(mode ^ 0o200)
            self.check(False)
            path.chmod(mode)

    def test_changed_symlink_to_same_inode(self):
        link = self.dst / "latest"
        link.unlink()
        link.symlink_to("alias")
        self.check(False)

    def test_unsafe_links_even_when_identical(self):
        (self.base / "outside").touch()
        for target in ("missing", "../outside", str(self.base / "outside")):
            with self.subTest(target=target):
                for root in (self.src, self.dst):
                    link = root / "latest"
                    link.unlink()
                    link.symlink_to(target)
                self.check(False)

    def test_same_overlapping_and_linked_roots(self):
        linked = self.base / "linked"
        linked.symlink_to(self.src, target_is_directory=True)
        self.check(False, self.src, self.src)
        self.check(False, self.src, self.src / "empty")
        self.check(False, linked, self.dst)
        self.check(False, self.dst, linked)

    def test_hardlink_split_into_separate_files(self):
        alias = self.dst / "alias"
        alias.unlink()
        alias.write_bytes(b"model")
        self.check(False)
        self.check(False, self.dst, self.src)

    def test_fifo_is_rejected_without_blocking(self):
        for root in (self.src, self.dst):
            os.mkfifo(root / "pipe")
        self.check(False)


if __name__ == "__main__":
    unittest.main()
