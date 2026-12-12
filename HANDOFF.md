# Private storage handoff

Copy this template into a private conversation or a private record outside
the guide checkout. Fill in the first two sections **before** making changes.
Use only the details needed by the account owner. Never post the completed
record in a public issue or pull request.

## 1. Scope and baseline

- Guide commit and date
- Login and server confirmed privately
- Active projects, collaborators and files to protect
- Jobs using these paths, expected maintenance window and offline requirements
- Independent backup or recovery source for irreplaceable work
- Desired free space and space needed for the next job

| Filesystem | Used before | Available before | Inodes available | Used after | Available after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | | | | | |
| Data | | | | | |

## 2. Proposed decisions

Use one row per item. Choose **keep**, **copy**, **move**, **remove** or
**investigate**. Replace the example. Account for shared blocks only once.

| Exact source | Allocated size | Consumers and risks | Action and destination | Expected home space freed | Approval |
| --- | ---: | --- | --- | ---: | --- |
| `$HOME/runs/example` | 12 GiB | Reproduction job reads old path | Move to personal `experiments/example`, retain old path via symlink | 12 GiB after verification | Pending |

- List the exact commands or operations, including any temporary paths.
- Identify the test that proves the consumer still works and the path it must use.
- Describe how to reverse the switch and how to handle any new writes.
- Mark unresolved items and record the user's approved scope and exclusions.

## 3. Results for the next session

- Completed, skipped and failed items with reasons
- Final real paths, compatibility links and changed settings
- Integrity checks, link checks and application tests with outcomes
- Original copies retained or removed and any rollback steps still available
- Measured home space released, data space consumed and net space reclaimed
- Remaining risks, including any tests that were not run

A rename within a filesystem frees no space. During an active workload,
filesystem-wide free space can change independently of your work. Report
personal usage separately when attributing savings.
