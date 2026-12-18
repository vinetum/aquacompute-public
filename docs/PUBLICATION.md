# AquaCompute source publication

**Recommendation — keep the original GitHub repository private permanently.** Publish a reviewed, sanitized main branch to a new, empty, independent repository. This PR makes ordinary file changes only. Neither a merge nor a change of license sanitizes existing commits.

## Findings on 2026-12-18 UTC

PR #11 merged at `ad32ec4`. All four jobs passed on [main](https://github.com/vinetum/aquacompute/actions/runs/50237830215). The rehearsal covers that snapshot. Repeat after the publication PR merges, including the new merge commit. No public site, paid plan or deployment was created.

| Surface | Observed scope and disposition |
| --- | --- |
| Original private Git repository | 12 branches, zero tags, 11 PR heads. All reachable from main. 33 commits including 11 merges. GitHub linked all authors to vinetum. 30 commits contained the owner's personal address in raw metadata. New web merges can reintroduce it. |
| Files and history | Inspected 246 tracked files, all 389 unique historical blobs, file names, messages and nine gzip inventories. No owner email identified outside commit headers. Gitleaks 8.30.1 flagged eight occurrences of the public Python signing fingerprint in four historical image scans. Matched against the [upstream Dockerfile](https://github.com/docker-library/python/blob/master/3.12/slim-bookworm/Dockerfile). No credentials confirmed. |
| GitHub | Inspected PR and issue text, reviews, comments, available event payloads, 16 downloadable Actions run logs and 13 artifacts at the baseline. Artifact ZIP digests matched. No owner address or Gitleaks hit in the downloaded material. No releases, forks, Pages, wiki or Discussions found. Four Actions caches were listed. |
| Outside the evidence | Cache contents, server-side dangling objects, redirects, private webhook and deployment settings, inaccessible downloads, clones, notification emails and third-party indexes cannot be cleared or certified by this audit. Git blobs and Actions output can contain third-party attribution, public contacts, scan descriptions and infrastructure metadata. Scanning is heuristic. |
| Public candidate | Two offline rehearsals. Mailmap-only preserved all trees. Recommended export also removed 90 raw archive files across history, retaining 156 baseline files at tip and all 299 retained historical blobs. Both preserved all 33 commits, merge topology, dates and messages. All commit IDs changed. No owner email or Gitleaks findings in the minimized export. No remote push. |

A GitHub noreply address only protects new commits that actually use it. A checked-in mailmap would leave the original email in Git objects and might disclose it in the file itself. Rewriting branches in place leaves [PR references, cached commit views and other copies](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). Never make this original repository or an unsanitized fork public.

## Third-party terms

The [MIT license](../LICENSE) applies to original AquaCompute material the owner can license. Use vinetum for attribution. Check rights for any later contributions. Keep upstream copyright, permission and disclaimer text intact. Source compatibility review found no dependency requiring the original application to change license.

| Material | Review and obligations |
| --- | --- |
| Browser | React, React DOM, scheduler, Ajv, fast-deep-equal and json-schema-traverse use MIT. fast-uri uses BSD-3-Clause. Vite emits the actual bundled licenses at `/THIRD_PARTY_NOTICES.txt`. The static [license file](../frontend/public/LICENSE.txt) includes project and Vite core MIT notices. Retain both files with any compiled distribution. The eighth locked production package, require-from-string (MIT), was absent from this bundle. |
| Python | The 14 locked runtime distributions declare MIT, BSD-3-Clause, Apache-2.0 or PSF-2.0. Preserve distribution metadata, license and applicable NOTICE files. Review binary and transitive notices separately before redistributing wheels. |
| Toolchain | Reviewed 179 npm lock entries and 23 Python development-lock distributions including runtime packages. Additional declared terms include BSD-2-Clause, ISC, 0BSD, Blue Oak, MPL-2.0 and dual licensing. MPL-covered tooling and certifi remain external dependencies. Preserve applicable source, notices and file-level obligations if distributing them. The npm private flag prevents accidental registry publication. |
| Evidence and vendor material | Keep raw scan output, vendor excerpts and historical CI archives in the private backup. Third-party advisory text, datasets, research references, Docker bases, bundled OS packages, Actions and build tools are outside the project's MIT grant. Publish the source, locks and Dockerfile. Distribution rights for prebuilt images, mirrors or archived vendor data were not cleared. |

When refreshing dependencies, inspect changed licenses, verify the built notices against installed package LICENSE files, refresh the static copy if the project license or Vite attribution changes, and rerun CI. This is a technical scope review, not legal clearance for external material.

## Backup before cutover

1. Pause writes and confirm the final main SHA and checks. Use a private location outside any checkout or shared folder. Keep all original GitHub metadata private. Set the owner's [GitHub commit email and privacy controls](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address), including blocking pushes exposing the personal address. Check the web merge identity too.
2. From a new owner-controlled private directory, use the following commands. Store the resulting bundle, checksum and ref list in access-controlled encrypted storage. Keep the original private service for issues, settings and logs. A [Git mirror](https://docs.github.com/en/repositories/creating-and-managing-repositories/duplicating-a-repository) does not back up these GitHub objects. The verified workspace backup alone is temporary.

```bash
umask 077
git clone --mirror https://github.com/vinetum/aquacompute.git original.git
git -C original.git fsck --full --strict
git -C original.git for-each-ref --format='%(objectname) %(refname)' > original.refs
git -C original.git bundle create ../original.bundle --all
git -C original.git bundle verify ../original.bundle
sha256sum original.bundle > original.bundle.sha256
git clone --mirror original.bundle restore.git
git -C restore.git fsck --full --strict
git -C restore.git for-each-ref --format='%(objectname) %(refname)' > restored.refs
cmp original.refs restored.refs
git -C original.git rev-list --all --not main
```

The last command must be empty for a main-only export to preserve all commits. Check for new branches, tags and PR heads. Stop and review any additions or other contributors separately. Never publish the bundle, mirror, logs, private maps or old object database.

## Sanitization in an isolated clone

Install [git-filter-repo](https://github.com/newren/git-filter-repo) and work only in a fresh bare copy. The rehearsal used version `a40bce548d2c`. Inspect identities privately and confirm GitHub still links the intended commits to vinetum. Make a mode-600 `owner.mailmap` **outside** both repositories with one entry per confirmed owner address, including earlier no-reply variants. Replace the placeholder locally. Never put the actual personal address into a shell command, PR, scanner report or source file.

```text
vinetum <330706781+vinetum@users.noreply.github.com> <OLD_OWNER_ADDRESS>
```

```bash
git clone --bare --no-local --single-branch --branch main --no-tags original.git rewrite.git
(
  cd rewrite.git || exit 1
  git filter-repo --mailmap ../owner.mailmap --prune-empty never --prune-degenerate never \
    --invert-paths --path harness/security/ --path harness/red_team/ \
    --path harness/render/ --path-glob 'harness/QA_*.json'
)
git -C rewrite.git fsck --full --strict
git clone --bare --no-local --single-branch --branch main --no-tags rewrite.git export.git
git -C export.git remote remove origin
git -C export.git for-each-ref --format='%(refname)'
git -C export.git fsck --full --strict
```

Require only `refs/heads/main`. Stop on any failed command. Never force past a fresh-clone safeguard. Retain the private commit map for verification. For each old/new pair compare ordered parent IDs through the map, dates, messages and `git ls-tree -r` entries except the four excluded path groups. Check both author and committer identities. Keep GitHub's no-reply merge committer and other contributors' legitimate attribution. Old signatures cannot authenticate rewritten commits. Never present original CI or signatures as applying to replacement SHAs.

## Publication checks and rollback

1. In a fresh clone of the export configure `git config --local user.name vinetum` and `git config --local user.email 330706781+vinetum@users.noreply.github.com`. Do this in each future checkout. Preserve `harness/INTEGRATION_METRICS.json` for replay. Mark archived evidence links as private or replace them with retained summaries. Replace hard-coded original GitHub links in `frontend/src/App.tsx`, `frontend/src/components/Methodology.tsx` and onboarding instructions with the chosen destination. Do not advertise an unverified URL.
2. Repeat privacy checks after all edits. Scan raw headers, messages, tag objects, file names, all blobs and decoded archives for the old address and other personal identifiers using private inputs. Scan with `gitleaks git --log-opts='--all --full-history' --redact=100` and `gitleaks dir --max-archive-depth=3 --redact=100 .` in the fresh checkout. Also scan a private directory of decoded historical blobs. Review all alerts. Check no old commits are reachable. Rotate any actual exposed secrets first.
3. Only with owner approval, create a fresh empty private repository outside the original fork network. Push **only** the sanitized main ref from a clean checkout. Never mirror-push, add the original as a remote, or merge old branches back. Inspect a new network clone, all refs, PRs, Actions output and permission settings. Require green CI on the exact new commit. Inspect license links, source and model links, downloads, synthetic disclosure and replay. No paid resources are authorized.
4. The owner controls the public visibility switch. Verify links signed out after cutover. Before promoting any live demo, follow the [Render Free guide](RENDER_GUIDE.md) and rerun REL-01 against the actual URL. No real savings, global optimum or deployment claim follows from publication.
5. If anything fails before publication, keep the destination private and rebuild from the verified bundle in another isolated directory. If exposed, restrict access immediately, pause publication and automation, rotate affected credentials, inventory copies and contact GitHub Support about eligible cached references. Visibility changes cannot recall copies or revoke licenses already granted. Restore only to a private location using `sha256sum -c original.bundle.sha256` and the restore commands above. Never push the unsanitized backup into a public repository.
