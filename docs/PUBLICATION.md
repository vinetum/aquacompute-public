# AquaCompute source publication

The [source repository](https://github.com/vinetum/aquacompute-public) contains a filtered copy of the development history. Keep the original repository and its backups private permanently. Source access and approval for a hosted demo are separate decisions.

## Preparing the source history

On 2026-12-21 UTC we checked the snapshot against the permanent encrypted backup confirmed by the owner. Its 25 Git refs matched the private repository. All 35 commits, including 12 merges, were reachable from main. GitHub attributed all 35 authors to vinetum. The owner’s personal email appeared in the headers of 31 commits.

An isolated export replaced the owner's author and committer details with the GitHub handle and verified no-reply address. It kept GitHub merge committers, dates, messages and ordered parents. Filtering removed 90 raw audit files at the tip and their history. All retained file entries matched the original at every corresponding commit. The 159 retained files include the scientific replay fixture. A separate publication commit updates links and documentation.

Previous commit IDs, signatures, PR numbers and CI results in reports refer to the private development history. They do not attest to rewritten commits. Historical links in earlier revisions may require private access. For this repository, check [Actions](https://github.com/vinetum/aquacompute-public/actions) on the exact revision of interest. Keep private review artifacts and raw vendor material out of any public release.

## Third-party terms

The [MIT license](../LICENSE) applies to original AquaCompute material the owner can license. Use vinetum for attribution. Check rights for any later contributions. Keep upstream copyright, permission and disclaimer text intact. Source compatibility review found no dependency requiring the original application to change license.

| Material | Review and obligations |
| --- | --- |
| Browser | React, React DOM, scheduler, Ajv, fast-deep-equal and json-schema-traverse use MIT. fast-uri uses BSD-3-Clause. Vite emits the actual bundled licenses at `/THIRD_PARTY_NOTICES.txt`. The static [license file](../frontend/public/LICENSE.txt) includes project and Vite core MIT notices. Retain both files with any compiled distribution. The eighth locked production package, require-from-string (MIT), was absent from this bundle. |
| Fonts | IBM Plex Sans variable (Fontsource 5.3.1) and IBM Plex Mono 400/500 (Fontsource 5.3.2) are Latin WOFF2 assets. Retain the [Sans](../frontend/public/fonts/fontsource-variable-ibm-plex-sans-5.3.1-OFL.txt) and [Mono](../frontend/public/fonts/fontsource-ibm-plex-mono-5.3.2-OFL.txt) copyright and SIL OFL 1.1 notices in `/fonts/` when redistributing. |
| Python | The 14 locked runtime distributions declare MIT, BSD-3-Clause, Apache-2.0 or PSF-2.0. Preserve distribution metadata, license and applicable NOTICE files. Review binary and transitive notices separately before redistributing wheels. |
| Toolchain | Reviewed 179 npm lock entries and 23 Python development-lock distributions including runtime packages. Additional declared terms include BSD-2-Clause, ISC, 0BSD, Blue Oak, MPL-2.0 and dual licensing. MPL-covered tooling and certifi remain external dependencies. Preserve applicable source, notices and file-level obligations if distributing them. The npm private flag prevents accidental registry publication. |
| Evidence and vendor material | Keep raw scan output, vendor excerpts and historical CI archives in the private backup. Third-party advisory text, datasets, research references, Docker bases, bundled OS packages, Actions and build tools are outside the project's MIT grant. Publish the source, locks and Dockerfile. Distribution rights for prebuilt images, mirrors or archived vendor data were not cleared. |

When refreshing dependencies, inspect changed licenses, verify the built notices against installed package LICENSE files, refresh the static copy if the project license or Vite attribution changes, and rerun CI. This is a technical scope review, not legal clearance for external material.

## Repeating the export from the private archive

1. Pause writes and confirm the final main SHA and checks. Use a private location outside any checkout or shared folder. Keep all original GitHub metadata private. Set the owner's [GitHub commit email and privacy controls](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address), including blocking pushes exposing the personal address. Check the web merge identity too.
2. From a new owner-controlled private directory, use the following commands. Store the resulting bundle, checksum and ref list in access-controlled encrypted storage. Keep the original private service for issues, settings and logs. A [Git mirror](https://docs.github.com/en/repositories/creating-and-managing-repositories/duplicating-a-repository) does not back up these GitHub objects. The verified workspace backup alone is temporary.

```bash
umask 077
git clone --mirror "${PRIVATE_SOURCE_URL:?Set the private source URL first}" original.git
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

Install [git-filter-repo](https://github.com/newren/git-filter-repo) and work only in a fresh bare copy. The export used version `a40bce548d2c`. Inspect identities privately and confirm GitHub still links the intended commits to vinetum. Make a mode-600 `owner.mailmap` **outside** both repositories with one entry per confirmed owner address, including earlier no-reply variants. Replace the placeholder locally. Never put the actual personal address into a shell command, PR, scanner report or source file.

```text
vinetum <330706781+vinetum@users.noreply.github.com> <OLD_OWNER_ADDRESS>
```

```bash
git clone --bare --no-local --single-branch --branch main --no-tags original.git rewrite.git
(
  cd rewrite.git || exit 1
  git filter-repo --preserve-commit-hashes --mailmap ../owner.mailmap --prune-empty never --prune-degenerate never \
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

1. In a fresh clone of the export configure `git config --local user.name vinetum` and `git config --local user.email 330706781+vinetum@users.noreply.github.com`. Do this in each future checkout. Preserve `harness/INTEGRATION_METRICS.json` for replay. Mark archived evidence links as private or replace them with retained summaries. Point source links in `frontend/src/App.tsx`, `frontend/src/components/Methodology.tsx` and onboarding instructions at the approved independent repository. Do not advertise an unverified URL.
2. Repeat privacy checks after all edits. Scan raw headers, messages, tag objects, file names, all blobs and decoded archives for the old address and other personal identifiers using private inputs. Scan with `gitleaks git --log-opts='--all --full-history' --redact=100` and `gitleaks dir --max-archive-depth=3 --redact=100 .` in the fresh checkout. Also scan a private directory of decoded historical blobs. Review all alerts. Check no old commits are reachable. Rotate any actual exposed secrets first.
3. For a new export, obtain owner approval before creating a fresh empty private repository outside the original fork network. Push **only** the sanitized main ref from a clean checkout. Never mirror-push, add the original as a remote, or merge old branches back. Inspect a new network clone, all refs, PRs, Actions output and permission settings. Require green CI on the exact new commit. Inspect license links, source and model links, downloads, synthetic disclosure and replay. No paid resources are authorized.
4. The owner controls the public visibility switch. Verify links signed out after cutover. Before promoting any live demo, follow the [Render Free guide](RENDER_GUIDE.md) and rerun REL-01 against the actual URL. No real savings, global optimum or deployment claim follows from publication.
5. If anything fails before publication, keep the destination private and rebuild from the verified bundle in another isolated directory. If exposed, restrict access immediately, pause publication and automation, rotate affected credentials, inventory copies and contact GitHub Support about eligible cached references. Visibility changes cannot recall copies or revoke licenses already granted. Restore only to a private location using `sha256sum -c original.bundle.sha256` and the restore commands above. Never push the unsanitized backup into a public repository.
