# Move data without losing a working project

Follow the [operating rules](AGENTS.md). This procedure is for one person's
files on the Linux server. The example uses a fictional experiment directory.
Choose paths and tests with the owner.

## 1. Inspect from the actual server account

These commands only inspect storage. Keep output private. The last command
walks the home filesystem and can take time. Start with a smaller directory
if the server is busy.

```bash
id -un
printf '%s\n' "$HOME"
findmnt -T "$HOME" -o TARGET,SOURCE,FSTYPE
findmnt -M /data -o TARGET,SOURCE,FSTYPE
df -hP "$HOME" /data
df -iP "$HOME" /data
ps -u "$(id -u)" -o pid,etime,comm
ionice -c 3 nice -n 19 du -x -h --max-depth=1 -- "$HOME" | sort -hr
```

Confirm `/data` is mounted separately and has enough **available** space
and inodes for the copy, temporary files and expected growth. Check any
personal quota. A directory named `/data` can exist even when the disk is
unmounted. Never create the mount point yourself.

Repeat the last command on large personal subdirectories. A single `du`
walk counts a hard-linked file once. Adding totals from separate walks can
double-count it. A symlink takes little space on its own. Inspect its target
and filesystem before estimating savings. Treat permission errors or
incomplete scans as gaps.

## 2. Find what depends on each path

| Look for | What to check before deciding |
| --- | --- |
| Active or scheduled experiments | Working directories, open files, job scripts, checkpoints, log writers, background downloads and other readers |
| Source and papers | Local branches and commits, stashes, modified files, untracked and ignored data, nested repositories, external figures and manifests |
| Models | Weight indexes, every referenced shard, tokenizer, configuration, hidden Git LFS objects and offline snapshots |
| Environments and caches | Hard-linked packages, absolute interpreter paths, locally modified libraries and cached datasets required offline |
| Backups | Unique files, earlier Git history, experiment outputs and the independent recovery copy that will remain |
| Links and paths | Absolute symlinks, links crossing directory boundaries, sibling lookups, config files and paths derived from a resolved source location |

In a trusted Git checkout, inspect the following locally. Tracking refs
may be stale. A clean checkout can still have large ignored inputs.

```bash
GIT_OPTIONAL_LOCKS=0 git -c core.fsmonitor=false status --short --branch
git branch -vv
git stash list --format='%h'
git ls-files --others --ignored --exclude-standard
```

Compare evidence with recorded hashes where available. Do not execute
project code or load untrusted checkpoints to inventory files.

Estimate savings and fill out the [proposal](HANDOFF.md#2-proposed-decisions).
Wait for the owner to select the changes.

## 3. Copy one approved directory

Quiesce writers with the owner and keep them paused through the switch.
Take an independent backup first if the work cannot be recreated. Before
copying, stop on mixed ownership, nested mounts (including bind mounts),
external hard links or unresolved dependencies. Check whether the project
uses ACLs or extended attributes and whether the destination supports them.
Move a complete dependency group together when necessary. Leave complex
cases in place until you have a verification plan for them.

The following Bash example creates a fresh destination for a **simple**
directory. Run it only after approval, from a trusted checkout of this
guide. Adapt the two example paths. It requires GNU/Linux tools, rsync
with ACL and extended attribute support, and Python 3.10 or later.

```bash
(
  set -eu
  umask 077
  src="$HOME/runs/example"
  base="/data/$(id -un)"
  dst="$base/experiments/example"

  test "$(id -u)" -ne 0
  test -f ./check_copy.py
  mountpoint -q /data
  test -d "$src"
  test "$(realpath -e -- "$src")" = "$src"
  test "$(stat -c %u -- "$src")" = "$(id -u)"
  test "$(stat -c %d -- "$src")" != "$(stat -c %d /data)"
  ionice -c 3 nice -n 19 python3 -I -B check_copy.py --inspect "$src"
  for dir in "$base" "$base/experiments"; do
    test ! -L "$dir"
    if ! test -e "$dir"; then
      mkdir -m 700 -- "$dir"
    fi
    test -d "$dir"
    test "$(stat -c %u:%a -- "$dir")" = "$(id -u):700"
    test "$(stat -c %d -- "$dir")" = "$(stat -c %d /data)"
  done
  mkdir -m 700 -- "$dst"
  ionice -c 3 nice -n 19 rsync -aHAXxS -- "$src/" "$dst/"
  ionice -c 3 nice -n 19 python3 -I -B check_copy.py "$src" "$dst"
  changes=$(ionice -c 3 nice -n 19 rsync -aHAXxSni -- "$src/" "$dst/")
  if test -n "$changes"; then
    printf '%s\n' "$changes" >&2
    exit 1
  fi
)
```

The trailing slash copies the contents, including hidden entries. An
existing destination stops this example. If a command fails, keep the
source, identify the partial destination and investigate before retrying.
Do not merge it into another tree or delete it automatically.

### What the checker covers

[check_copy.py](check_copy.py) writes no files. The `--inspect` command
checks a source layout only. In two-directory mode, exit status zero
means matching paths, types, modes, group IDs, file sizes,
SHA-256 contents, hard-link groups and symlink text under its checks.
It requires user-owned entries, real disjoint roots and ordinary files,
directories or relative links resolving inside each tree. It stops on
broken or absolute links, external hard links, special files, filesystem
changes and detected mutations. A stop can mean the project needs a
different migration plan.

The checker reads every file and keeps metadata in memory. It is meant
for trusted, idle trees. It does not lock writers, detect every race or
bind mount, compare timestamps between copies, verify ACLs or extended
attributes, or establish application compatibility. The final rsync dry
run checks for additional differences. Investigate any reported changes.
Never treat a checksum match as deletion approval.

## 4. Switch, test and roll back if needed

1. Confirm the original and the verified copy are still unchanged. Record
   an unused rollback name on the original filesystem. If downtime is
   unacceptable, coordinate a maintenance window.
2. With writers paused, rename the source to that rollback name. Put a
   symlink at the original path pointing to the verified directory, or
   change the owner's approved configuration. Check that the intended
   path resolves to the correct filesystem. Some tools derive sibling
   paths from the real location of a script. Prefer leaving source code
   in place and moving its large inputs.
3. Recheck links **after** switching. An absolute link can silently read
   the old tree during staging. Test an existing consumer through the
   intended path, such as an offline model load, a known figure input or
   a small read-only replay. Do not write into the only original evidence.
4. On failure, keep writers paused. Preserve any new outputs on both
   sides. Reverse only the link or setting you just changed, restore the
   original name when it is free and verify the old consumer. If either
   side changed, reconcile with the owner before resuming writes.
5. On success, release the rollback copy only within the approved scope.
   Reconfirm its exact path, ownership and identity, and check for users,
   new writes and mounts. Never follow a compatibility link during cleanup.
   Keep the rollback copy if anything is uncertain. Resume jobs with the owner.

## 5. Clean up selectively and measure

- **Old tool versions** — Keep active versions and a working rollback.
  Check running processes and version manager records. Prefer the tool's
  documented cleanup mechanism. Preserve settings and sessions.
- **Repeated files** — Compare hashes and inode identities. Two names
  may already share one file. Equal content can serve different consumers.
- **Weights** — A second format may be required by a loader. Check tensor
  names, shapes, types, values and consumer requirements before removing a
  duplicate. Keep the only usable offline copy.
- **Builds and caches** — Establish how to reproduce them. Check for
  local patches, custom toolchains and hard links into live environments.
  Avoid blanket cache purges.
- **Archives** — Verify what survived in current projects. Preserve unique
  work according to the owner's decision. Keep any required recovery path.

Remeasure both filesystems and personal allocations. Record the actual
outcome and any unresolved risks in the [private handoff](HANDOFF.md).
If expected space has not returned, check remaining hard links, retained
originals and open deleted files. Contact the administrator for system-wide
investigation.
