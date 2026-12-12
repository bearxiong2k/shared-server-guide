# Operating rules for personal storage

Apply these rules when someone points you to this guide for shared-server work.
Opening the guide grants no permission to change the server. For a documentation
edit, work in the guide repository only.

## During ordinary project work

Use the [storage layout](README.md#where-files-belong) for new large outputs.
Confirm the server account, mount and capacity first. Respect the project's
existing paths and tell the owner if a requirement conflicts with that layout.
Do not start a home-directory audit, migrate existing files or perform cleanup
as a side effect of another task. The rest of this document applies when a
user requests a storage review, migration or cleanup.

## Establish scope

1. Read the [overview](README.md), [migration procedure](MIGRATION.md) and
   [handoff](HANDOFF.md) at one revision of this repository. Record its commit.
   Check the relevant project instructions, active jobs and user constraints.
   If instructions conflict, pause the affected operation and explain why.
2. Confirm the intended server, login, home and mounted filesystems in the
   connected session. A local laptop and an SSH session can expose very
   different paths. Use the current user's normal privileges. Stay within
   their own files. No `sudo`, other users' trees, system changes or shared
   service cleanup.
3. Keep the default pass read-only. Limit inspection to the necessary metadata
   and project documentation. Do not expose credentials, raw histories,
   connection details or private research content. Report privately to the
   account owner. Never publish their handoff to this repository.
4. Run heavy scans serially at low priority. Avoid jobs that compete with
   active experiments. Do not stop someone else's process or assume a quiet
   snapshot means a dataset is unused.

## Agree on the change

- Use the [handoff template](HANDOFF.md) to classify each exact path as
  **keep**, **copy**, **move**, **remove** or **investigate**. Show how the
  decision affects projects, collaborators, offline use and root free space.
- Confirm scope with the user before writes. Permission to **copy** leaves the
  source intact. Permission to **move** covers releasing the source only after
  the agreed checks pass. **Remove** requires explicit approval of the items
  or a precisely bounded set. Honor approval already given for the same scope.
- Never infer deletion permission from age, a cache label, similar names,
  matching sizes, Git status or free-space pressure. If a proposed duplicate
  is the last usable copy in a required format, keep it.
- Stop on unclear ownership, missing dependencies, live writers, insufficient
  capacity or an unexpected existing destination. Coordinate shared resources
  with their owners and the administrator. Continue independent approved work.

## Execute and close

Use a private `/data/<your-login>/` directory with mode `0700`. Never put
personal data directly in `/data`. Keep the original usable until the copy
has passed integrity checks. Test the consuming application through its
intended path before retiring any source. A failed or partial verification
blocks retirement. Keep or restore the original and explain the remaining risk.

Record paths, verification, retained copies, failures and space changes in the
private handoff. Distinguish bytes moved to another filesystem from bytes
actually removed across the server. Leave other projects, accounts, running
services and global settings unchanged.
