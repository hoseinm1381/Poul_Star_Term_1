# Shared dependencies implementation plan

> Execute inline with executing-plans; user authorized the root shared installation and unchanged classroom behavior.

**Goal:** Remove eight redundant installs while preserving dashboard launch, npm dev/build/preview, and independent session installation.
**Architecture:** One ordinary root node_modules; Node resolves packages through parent directories. Preserve session manifests and locks. Resolve the Vite executable through its package, not a hardcoded local path. Root installation also retains the existing Playwright authoring dependency.
**Tech stack:** Node 24, npm, existing React/TypeScript/Vite versions, Windows.
**Spec:** User approval in this chat of the proposed shared root, with no functionality changes.

## Constraints and review focus
- Do not change lesson sources, databases, application behavior, or session dependency versions.
- No junctions in the delivered folder; copying the full teaching folder must remain portable.
- Root clean install must reproduce the session package versions and retain Playwright.
- A separately copied session must still support npm ci and npm dev/build/preview.
- Preserve original configuration and all differing dependency files before consolidation.
- Verify dashboard launch, direct dev, production builds, dependency resolution, and absence of local package reinstalls. Tests use disposable copies so classroom data is untouched.

## Steps
- [x] Hash all installed files and save original configs plus nonidentical files for rollback.
- [x] Run a regression test using a shared-parent-only install; old launcher must fail without reinstalling locally.
- [x] Seed root lock from the matching session lock, merge root authoring dependencies, and resolve package executables in dashboard/start scripts.
- [x] Install root dependencies without changing locked classroom versions; verify hashes before retiring local installs.
- [x] Temporarily rename local installs, run builds and isolated launch/dev checks for sessions 5-12, plus standalone and clean-install checks.
- [ ] Remove only verified redundant package files; preserve unique metadata/cache evidence, source backups, manifests and logs.
- [x] Run existing teaching-flow checks, obtain independent code review, record final byte reduction and verification boundaries.

## Decisions
- This directory is not a Git repository: use a scoped ZIP plus SHA-256 inventory instead of commits/worktrees.
- The user's explicit execution request authorizes the agreed implementation; no additional design approval is needed.
- Runtime tests run on disposable copies, not the user's lesson databases.

## Verification and handoff
- 36 build/runtime/standalone/first-install checks passed. Two targeted regressions passed after observed failures. Existing 9 teaching-flow tests, coverage, and guide verification passed.
- Independent review identified one P2 rebuild gap in prepare_sample_outputs.py; fixed by adapting copied launchers while preserving reference projects. Generated session runtime test passed.
- Automatic approval rejected the recursive duplicate-removal command with `blocked by policy`. No duplicate directory was removed. Eight node_modules.before_shared directories remain, so disk reduction is pending.
- A human-run cleanup script and final-report.json are in D:/PoulStar_new_lessons/output/shared_dependencies_2026-10-23. The script rechecks the rollback ZIP, retained packages, target paths, and every original file hash before removing only those eight directories.
