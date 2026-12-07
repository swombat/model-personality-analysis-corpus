# Publishing to Zenodo

This repository is published to Zenodo via the **GitHub ↔ Zenodo integration**:
Zenodo watches the repo and, when a GitHub *Release* is created, archives that
release and mints a DOI. The release metadata is taken from `.zenodo.json` in
the repo root.

## Subsequent releases

The integration is already configured. For a new release, fetch current tags,
update `CITATION.cff`, `.zenodo.json`, the README status and matching release
notes. Validate the scoped site data, build, push `main`, and verify the Pages
deployment. Create the matching GitHub release only from the verified pushed
commit. Do not claim a newly minted Zenodo DOI until its archive is observed.
The site follows `main`; a tagged archive does not include later editorial commits.

Before creating the release, run
`python3 internal/scripts/check_release_metadata.py v<version>`. Zenodo takes
the record's version from `.zenodo.json`, and v1.4.51–v1.4.68 were archived as
"1.4.50" because neither file was bumped (corrected in the repo 2026-11-30; the
Zenodo records themselves still need a manual edit). The `Release metadata`
workflow repeats the check on every tag push. Release two versions at least a
minute apart: Zenodo answered a second release published within a second of
the first with 409 and never archived it (raw v1.2.70, 27 Nov; recreated the
GitHub release on 30 Nov).

After publishing, run
`python3 internal/scripts/verify_zenodo_doi.py v<version> --wait 900`. It finds
the Zenodo record holding this tag's ZIP and prints its DOI only if the record
says the right version and date; it exits 1 on a mismatch and 2 if Zenodo made
no record. Quote the DOI from its output. The raw corpus has the same pair of
scripts under `scripts/` (raw v1.2.71–v1.2.74 were archived as 1.2.70 because
its `.zenodo.json` was never bumped; found 7 Dec).

A provisional capability entry must carry an `effort_basis` saying which AA
row it was read from and why. Without one the pages say "AA's <variant> row
(see the provisional note)", never the median wording.

Raw captures belong in the companion raw repository and should be pushed before
the dependent analysis release. Preserve provenance and incomplete-cell caveats.

## Historical initial-release checklist (v1.0.0)

Repository-side artifacts are in place and consistent:

- [x] `.zenodo.json` — title, description, three creators (Daniel, Lume, Mira),
      keywords, CC-BY-4.0, `isDerivedFrom` the raw corpus DOI, `references` the
      v1 article DOI, version `1.0.0`.
- [x] `CITATION.cff` — matches `.zenodo.json`; references source corpus + v1
      article.
- [x] `CREDITS.md` — author note and per-contributor notes (Daniel = direction
      / meta-analysis; Mira = analysis; Lume = the other aspects).
- [x] `LICENSE` — dual-licensed: CC BY 4.0 for data/documentation, MIT for
      software (source code). Boundary defined in `LICENSE`.
- [x] `README.md` — author/credit section aligned with the above.

## Steps to actually publish (Daniel — needs your Zenodo + GitHub account)

1. **Enable the repo in Zenodo.** Log in to <https://zenodo.org> with the GitHub
   account that owns `swombat/model-personality-analysis-corpus`. Go to
   *Account → GitHub*, find `swombat/model-personality-analysis-corpus`, and flip the
   toggle **On**. (One-time. If it was already enabled for a previous repo name,
   confirm it followed the rename.)
2. **Sanity-check `.zenodo.json`.** Confirm the three creators, the version
   string, and that the two `related_identifiers` DOIs are the ones you want
   (raw corpus `10.5281/zenodo.20013518`, v1 article `10.5281/zenodo.19512754`).
3. **Tag and release on GitHub.** Create a GitHub Release from the default
   branch with a tag matching the metadata version, e.g. `v1.0.0`, title
   "Model Personality Analysis Corpus v1.0.0". Publishing the release is what triggers
   Zenodo.
4. **Wait for Zenodo to archive.** Within a few minutes Zenodo creates a record
   and mints two DOIs: a *version* DOI for `v1.0.0` and a *concept* DOI for "all
   versions".
5. **Backfill the DOIs.** Add the Zenodo DOI badge to `README.md`, replace the
   "DOI to be assigned" lines in `README.md` / `CREDITS.md` / `LICENSE` with the
   concept DOI, and add the concept DOI to `CITATION.cff` (top-level
   `identifiers:` / `doi:`). Commit as a small post-release housekeeping change
   (it does not need its own release).

## Notes for release review

- **Source corpus link checked.** The raw corpus is public at
  <https://github.com/swombat/model-personality-corpus-v2> and its Zenodo
  concept DOI is `10.5281/zenodo.20013518`.
- **Version.** First public release is `1.0.0`; tag `v1.0.0`.
- **Website sample bundles.** The release intentionally includes generated raw
  prompt/response copies under `website/public/data/samples/` for browser/audit
  use. The canonical raw corpus remains the sibling Zenodo/GitHub corpus above.
- **`internal/`** is intentionally included for provenance (calibration, audits,
  deprecated layers).
