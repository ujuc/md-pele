---
name: release
description: >-
  md-pele의 새 버전을 PyPI에 릴리스한다: 버전을 올리는 PR, 병합과 CI 확인, 버전 태그 push, 게시 확인까지 진행한다.
  릴리스해줘, 새 버전 내줘, 버전 올려서 배포해줘, PyPI에 올려줘, release, /release 요청 시 사용한다.
  릴리스 워크플로나 CI 파일 수정, 릴리스 방법에 대한 질문, 지난 릴리스 조회에는 쓰지 않는다.
argument-hint: "[version]"
---

# Release md-pele

Pushing the tag `v<version>` runs `.github/workflows/release.yml`: it builds and tests the files, uploads
them to PyPI and creates the GitHub release. A published version cannot be replaced.

Invoking this skill is the request for the version commit, its push and its pull request. It is not the
request to merge, and not the request to push the tag. There are two stops and no others:

1. **Merge.** The maintainer merges the pull request. Never merge it.
2. **Tag.** Immediately before `git push origin v<version>`, show the tag, the commit it will point to and
   that publishing cannot be undone, then wait for a yes given at that point. An earlier "릴리스해줘" or
   "머지했어" is not that yes.

Never delete, move or reuse a tag, including one whose run failed.

Requested version: `$ARGUMENTS` (empty: work it out under [Version](#version)).

## Model guidance

Standard. Escalate to Advanced when a Release run fails for a reason [Failures](#failures) does not list.

## Where to start

A release spans several turns, so every invocation starts by reading the state and resumes from it:

```shell
git fetch origin --tags --prune
git show origin/main:pyproject.toml | grep '^version'
git tag -l 'v*' --sort=-v:refname | head -3
git log --oneline <latest tag>..origin/main
gh pr list --state open --json number,title,headRefName
gh run list --workflow Release --limit 1 --json databaseId,status,conclusion,headBranch
```

| State | Resume at |
| --- | --- |
| `main`'s version has no tag | [Tag](#tag): the version is already set, do not set another |
| Its tag exists, the Release run for it has not succeeded | [Verify](#verify) while it runs, [Failures](#failures) once it failed |
| Its tag exists, its run succeeded, a version pull request is open | Stop 1 |
| Its tag exists, its run succeeded, commits were merged after the tag | [Version](#version) |
| Its tag exists, its run succeeded, nothing was merged after the tag | Nothing to release: say so and stop |

## Version

`date +%y.%-m` prints today's `YY.M`. PATCH is `0` for the first release of a month, otherwise one more
than the highest `vYY.M.*` tag.

```shell
git switch -c release/<version> origin/main
uv version <version>
```

`pyproject.toml` and `uv.lock` change, nothing else. Run the checks under Commands in `AGENTS.md`, commit
the two files as one commit, push the branch, open a pull request against `main` and watch its checks.
Then stop 1.

## Tag

```shell
git switch main && git pull --ff-only
test "v$(uv version --short)" = "v<version>"
gh run list --branch main --workflow CI --limit 1 --json databaseId,headSha,status,conclusion
```

The CI run whose `headSha` is `git rev-parse HEAD` must end in `success` (`gh run watch <id>
--exit-status`). The release workflow runs only `tests/test_md_pele.py`, so this run is the last check of
the browser scenarios. If it fails, fix `main` through a pull request and do not tag.

Then stop 2, and after the yes:

```shell
git tag -a v<version> -m "md-pele <version>" <that commit on main>
git push origin v<version>
```

## Verify

The release is done when all three hold:

```shell
gh run watch <Release run id> --exit-status    # build, publish, github-release
uv run --isolated --no-project --refresh --with 'md-pele==<version>' python -c "import md_pele"
gh release view v<version>
```

PyPI's index can lag by a minute: retry the install before treating it as a failure. Report the three
results with `https://pypi.org/project/md-pele/<version>/` and the release URL, then delete the local
`release/<version>` branch.

## Failures

Check first whether the version is on PyPI: `https://pypi.org/project/md-pele/<version>/`.

- **Not on PyPI, cause outside the tagged commit** (PyPI authentication, network, a GitHub outage): fix
  it, then `gh run rerun <id> --failed` on the same run. Files already uploaded are skipped.
- **Not on PyPI, cause in the tagged commit** (version mismatch, failing scenario, broken workflow file):
  that tag is spent. Fix `main` and release the next PATCH.
- **On PyPI, only `github-release` failed**: the version is out, so never release another for this. Rerun
  the failed job; if it fails again, ask, then run `gh release create v<version> --verify-tag
  --generate-notes`.
- **A bug found after publishing**: release the next PATCH. Yanking the old version on PyPI is the
  maintainer's decision.

## Look up the rest

- What each job does → `.github/workflows/release.yml`
- The version scheme → Versions in `AGENTS.md`
- Checks for behaviour changes → [evals.md](evals.md)
