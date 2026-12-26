# AquaCompute source publication

The [source repository](https://github.com/vinetum/aquacompute-public) contains a filtered copy of the development history. Keep the original repository and its backups private permanently. Source access and approval for a hosted demo are separate decisions.

## Preparing the source history

On 2026-12-21 UTC we checked the snapshot against the permanent encrypted backup confirmed by the owner. Its 25 Git refs matched the private repository. All 35 commits, including 12 merges, were reachable from main. GitHub attributed all 35 authors to vinetum.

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

## Maintaining the public source tree

1. Start a branch from the latest public `main`. Port only reviewed source, documentation and tests. Keep development-only histories, raw security reports and credentials outside this repository. Never mirror all refs or merge an unrelated archive wholesale.
2. Before staging, inspect `git status --short --ignored`. Check the author and committer identities with `git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT`. Use the contributor’s verified GitHub no-reply identity when email privacy is required. Preserve authorship and third-party notices.
3. Stage explicit paths. Review `git diff --cached --stat`, `git diff --cached --check` and the full staged diff, including generated files and links. Root-only ignore rules cover local working files. They do not apply to files already tracked or brought in by Git history.
4. Run the [verification suite](verification/README.md) and a redacted secret scan of the branch. Review any finding before sharing the branch. The [CI workflow](../.github/workflows/ci.yml) checks for internal root files even if a patch bypasses ignore rules.
5. Open a pull request to public `main`. Review the exact commit’s checks, license coverage and any documentation or model changes before merging. Keep hosting approvals separate. Use the [deployment guide](RENDER_GUIDE.md) and record live checks against the actual deployed SHA.

To undo a published change, revert its reviewed commit through a new pull request. If sensitive data appears, restrict access, rotate affected credentials immediately and follow the hosting provider’s incident process. Removing a file from the current tree leaves history and earlier copies intact.
