# Raw-run archives held outside this repository

The raw model responses for each collection run (`raw_attempts/`, `samples/`,
release-candidate data) are gitignored, so they are not in this repository's
history. Before a run's working tree is deleted, its untracked and ignored
files are packed into one archive per tree and stored privately by the
maintainers in two places, with one of them backed up off-site. They are not
published. Ask the maintainers if you need one.

This file is the index: which archives exist, which commit each belongs to,
and the checksums that identify them.

## Restoring

Check out the listed commit, then at the repository root:

    zstd -dc <archive>.tar.zst | tar xf -

`.patch` files are uncommitted edits that were in the tree at archive time
(`git apply`).

## Archives made 2026-12-16 (Lume)

Named `lume-<directory>-<branch>-<commit>`. Each holds only the files git did
not track in that checkout.

| Archive | Branch | Commit | Files | sha256 of `.tar.zst` |
|---|---|---|---|---|
| `lume-mpac-63-gpt-6-3-astra-1b836b64c.tar.zst` | `gpt-6-3-astra` | `1b836b64c` | 1 | `694415cae39b29585203a116411c609ad0619a4ac97f17b1b9c667d598ec2af8` |
| `lume-mpac-qwen4-qwen4-max-c29f417a2.tar.zst` | `qwen4-max` | `c29f417a2` | 3,105 | `7eb537316b6aa615fcc5ecc109188dfff70982fb248d509d8c4f526779199b89` |
| `lume-mpac-deepseek-v4-1-flash-1214-f49974970.tar.zst` | `main` (local branch `deepseek-v4-1-flash-1214`, not pushed under that name) | `f49974970` | 58,310 | `3d1be4fbb4f52ae25a7c7d42c7108b5e0c28a1fcaec120937d240f9486d0a14a` |
| `lume-model-personality-analysis-corpus-lume-colab-batch-editorial-325c06a54.tar.zst` | `lume/colab-batch-editorial` | `325c06a54` | 1,213 | `88a3e5af0417c1cc90fcb9c2d987b3ecdf74cdb7f043691b241c0c6b79719107` |

sha256 of the uncompressed tar, in the same order:

    f05ada8c2dfa3941a0235a4589171911fe98b5f0e07285cd9629956875ee871d
    c42c24acb7c1594122eccec5645d5ad925ea44fc933a697e88a44aae62c26b16
    de3853719e749e3abef4b22b4a16b1ba61b782450fd8613dc17827085c5b81dc
    ae8b1ff355fa7be12413228572e1c83613b514f190f96403aa530e4ebea3dfb5

Alongside them:

- `lume-mpac-deepseek-v4-1-flash-1214-f49974970.patch`: uncommitted edits in
  that tree at archive time.
- `lume-mpac-stash0.patch`: the one git stash in that checkout (23 files).

The working trees for the first two rows were deleted on 2026-12-17; the
archives are now the only copy of their untracked files.
