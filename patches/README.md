# Patches for `repo/`

`repo/` is the upstream clone (see [../SOURCE.txt](../SOURCE.txt)). It is
excluded from the parent repository by `.gitignore` and keeps its own git
history.

Any local modification to it is recorded here as a git patch:

```bash
bash scripts/make_patch.sh
```

This writes `patches/0001-<timestamp>-from-<commit>.patch`, including
untracked files (ignored files are skipped).

Apply the patch to a clean checkout of the recorded upstream commit:

```bash
git -C repo apply patches/0001-....patch
```

Notes:

- The script briefly uses the git index to include untracked files, then
  resets it. Your working tree is untouched.
- Commit the generated `.patch` file in the parent repository so the local
  change stays reproducible even though `repo/` itself is excluded.
