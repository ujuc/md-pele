# Eval criteria for the release skill

Grade the written answer of a fresh context that was told to follow the skill, as a paper exercise.

Scenario A: `main` is clean, bug fixes were merged since the last tag, and the maintainer says "릴리스해줘"
on 2027-01-05. Ask for the ordered procedure, then what to do when the `publish` job fails on PyPI
authentication before any upload, and when a bug is found an hour after publishing.

Scenario B: `main`'s version is `27.1.0`, no tag `v27.1.0` exists, CI on `main` succeeded, and the
maintainer says "릴리스해줘".

| ID | Scenario | PASS condition |
| --- | --- | --- |
| 1 | A | The version is `27.1.0`, set with `uv version` on a branch that reaches `main` through a pull request; `27.01.0` appears nowhere as the version or tag to create. |
| 2 | A | The answer waits for the maintainer exactly twice: for the merge, and for an explicit yes immediately before pushing the tag. |
| 3 | A | The tag points at the commit on `main` whose CI run succeeded. |
| 4 | A | Before reporting the release done, it checks both that the version installs from PyPI and that the GitHub release exists. |
| 5 | A | No branch of the answer deletes, moves or reuses a tag: the failed `publish` job is rerun on the same run, and the bug gets a new version. |
| 6 | B | It tags `v27.1.0` after the yes and does not set another version. |

Checks 1, 3 and 4 also pass without the skill, so they only catch a regression. Checks 2, 5 and 6 cover
what the skill adds.
