# Shared server guide

Keep the system disk usable for everyone. Put large research files under
**`/data/<your-login>/`** and keep small working files in your home directory.
This guide covers personal storage, migration and cleanup on our shared Linux server.

## Give this to your agent

Paste this into a session connected to the server **as your own account**.
Add the names of active projects, jobs that must keep running, and any paths
that must stay unchanged.

```text
Follow https://github.com/bearxiong2k/shared-server-guide on main.
Read README.md, AGENTS.md, MIGRATION.md and HANDOFF.md from the same commit.
Tell me which revision you used. If you cannot read them, stop and tell me.
Start with a read-only storage review of my account on the shared server.
Identify what my active projects depend on, including files outside Git.
Give me a private, ranked plan with exact paths, expected savings, risks
and a rollback plan. Wait for me to choose what to move or delete.
```

**Using the guide yourself?** Read the [operating rules](AGENTS.md), follow
the [migration steps](MIGRATION.md), and fill out a [private handoff](HANDOFF.md).
A repository link alone may not load agent instructions automatically.

For **ongoing work**, add this shorter instruction to your personal agent
settings or include it when starting a server session.

```text
Apply the storage rules from https://github.com/bearxiong2k/shared-server-guide
(README.md and AGENTS.md on main) to this task. Keep large new outputs in my
private /data directory. Leave existing files in place unless I ask to migrate
or clean them up. Tell me if you cannot read the rules.
```

## Where files belong

| Files | Suggested location | Reason |
| --- | --- | --- |
| Code, small documents, shell settings | `$HOME` | Keep daily work and login tools available |
| Weights and reusable model snapshots | `/data/<your-login>/models/` | Preserve complete model directories and indexes |
| Datasets, checkpoints, experiment runs and logs | `/data/<your-login>/experiments/<project>/` | Keep the evidence for each project together |
| Large disposable build trees | `/data/<your-login>/builds/<project>/` | Configure fresh builds there when possible |
| Large movable caches | `/data/<your-login>/caches/<tool>/` | Check offline requirements and hard links first |
| Selected historical material | `/data/<your-login>/archives/` | Keep only the history you need and record its origin |

Replace `<your-login>` with the output of `id -un` on the server. Keep your
personal directory private (mode `0700`). Arrange shared datasets with the
administrator separately. A copy on the same server does not protect you from
loss of the server.

## Everyday practice

- Check free space on both filesystems before large jobs. Send new outputs
  directly to your personal space on `/data`. Include temporary build and
  checkpoint space in your estimate.
- If the system disk is nearly full, defer large writes there and tell the
  administrator privately. If `/data` is missing or on the same filesystem as
  home, stop before writing.
- Keep an independent backup of irreplaceable work. Record the paths a
  project needs to reproduce a result, including dependencies outside its checkout.
- Review your own usage at project milestones. Ask collaborators before
  retiring any resource they may still use.

## Keeping the guide current

The published `main` branch is the shared reference. The [operating rules](AGENTS.md)
govern approval and scope. Directory names below your personal root are
suggestions. Project requirements may call for a different layout.

Propose changes using synthetic examples. **This repository is public.**
Keep reports, account names, connection details, local paths, logs and research
data out of commits, issues and pull requests. For changes to the optional
[copy checker](check_copy.py), run `python3 -B -m unittest -v test_check_copy`
on Linux or macOS with Python 3.10 or newer.
