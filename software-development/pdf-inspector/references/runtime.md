# Isolated runtime and troubleshooting

## Contents

- [Architecture](#architecture)
- [Cache layout](#cache-layout)
- [Setup requirements](#setup-requirements)
- [Environment overrides](#environment-overrides)
- [Troubleshooting](#troubleshooting)
- [Updating the pinned upstream](#updating-the-pinned-upstream)

## Architecture

The runtime uses the upstream Rust binaries, not the Python or Node bindings.
This preserves every published native CLI switch, including compact Markdown,
page markers/ranges, positioned-item JSON, encrypted-PDF passwords, analyze
mode, and the low-level operator dumper.

On first use, `scripts/setup.sh`:

1. Reuses an existing Cargo only when its compiler is exactly Rust `1.97.1`,
   while redirecting registry and target caches to a temporary directory.
2. Otherwise downloads archived `rustup-init` `1.29.0`, verifies a pinned
   platform-specific SHA-256, and installs Rust `1.97.1` under that same
   temporary directory without changing `PATH` or shell profiles.
3. Downloads the `pdf-inspector` `0.1.7` crate archive, verifies its pinned
   SHA-256, and runs `cargo install --path ... --locked --bins`.
4. Stages the three stripped binaries, CMaps, provenance, and content digests,
   then atomically replaces the versioned runtime in a private user cache.
5. Deletes the Rust toolchain, source, registry, compiled objects, and staging
   directory.

Python is deliberately absent. The final runtime is only native binaries plus
CMap data. The CMaps must remain because native upstream builds load them from
`PDF_INSPECTOR_BCMAPS_DIR` for CJK CID-font fallbacks; the launcher sets this
automatically.

## Cache layout

Default locations:

- macOS: `~/Library/Caches/pdf-inspector-skill/<version>/`
- Linux: `${XDG_CACHE_HOME:-~/.cache}/pdf-inspector-skill/<version>/`

Contents:

```text
<version>/
├── bin/
│   ├── pdf2md
│   ├── detect-pdf
│   └── dump_ops
├── share/bcmaps/
├── Cargo.lock
└── install-info
```

The retained lockfile is the dependency inventory for the exact upstream
source build and can be passed to RustSec-compatible auditing tools.

Run `scripts/pdf-inspector doctor` to print the resolved paths and perform a
full binary/CMap integrity check. `doctor` is read-only: it never downloads,
builds, or creates the cache. Normal launches use the private cache's marker and
file-presence checks so they do not rehash the full runtime on every command.

## Setup requirements

- macOS or glibc Linux on x86-64 or ARM64.
- HTTPS access to crates.io and, when Cargo is missing,
  `static.rust-lang.org`.
- `curl` or `wget`, plus `shasum` or `sha256sum`, and `tar`.
- A native linker: Xcode Command Line Tools on macOS or a C compiler toolchain
  on Linux.
- Temporary free space for a minimal Rust toolchain and release build. This is
  reclaimed automatically after setup.

Windows is not bootstrapped by the POSIX script. On Windows, install the skill
inside WSL, or provide prebuilt `pdf2md.exe`, `detect-pdf.exe`, and
`dump_ops.exe` under the versioned cache with the upstream CMaps. Do not claim
full native CLI support through the Python wheel; its API surface is smaller.

## Environment overrides

| Variable | Purpose |
|---|---|
| `PDF_INSPECTOR_HOME` | Move the persistent runtime cache. |
| `PDF_INSPECTOR_VERSION` | Select another release version; requires its checksum. |
| `PDF_INSPECTOR_CRATE_SHA256` | Verify a non-default crate archive. |
| `PDF_INSPECTOR_RUST_TOOLCHAIN` | Select an exact three-part Rust version. |
| `PDF_INSPECTOR_FORCE_BOOTSTRAP=1` | Ignore an existing Cargo and use isolated rustup. |
| `PDF_INSPECTOR_RUSTFLAGS` | Override release compiler flags. |
| `PDF_INSPECTOR_BCMAPS_DIR` | Override CMap lookup; normally launcher-managed. |
| `RUST_LOG` | Enable upstream debug logs. |

Changing `PDF_INSPECTOR_VERSION` creates a separate cache directory and does
not overwrite another version. Only release SemVer such as `0.1.8` is accepted,
and the matching `PDF_INSPECTOR_CRATE_SHA256` must be supplied.

## Troubleshooting

### Setup lock remains

Setup waits up to 30 seconds for another process. If no setup process exists,
remove only the exact `.setup-<version>.lock` directory printed in the error,
then rerun `scripts/pdf-inspector setup`.

### Linker is missing

Install the platform's native build tools, then rerun setup. Do not install
Python PDF packages as a silent fallback because they do not expose the same
CLI.

### Existing Cargo is broken or too old

Run:

```sh
PDF_INSPECTOR_FORCE_BOOTSTRAP=1 scripts/pdf-inspector setup --force
```

This leaves the user's existing Rust installation untouched.

### CJK text is wrong

Run `doctor` and confirm `share/bcmaps` exists. Invoke through the launcher so
`PDF_INSPECTOR_BCMAPS_DIR` is set. Directly executing the cached binary can
lose the CMap fallback.

### Rebuild a damaged cache

Run `scripts/pdf-inspector setup --force`. The script compiles in staging and
replaces runtime files only after a successful build.

## Updating the pinned upstream

When maintaining this skill:

1. Review the upstream release, `Cargo.toml`, CLI sources, and README.
2. Update the default version in `scripts/setup.sh` and this reference.
3. Update the pinned crate SHA-256 and confirm the archive still contains
   `Cargo.lock` and `external/bcmaps`.
4. Review and update the pinned Rust/rustup versions and platform checksums when
   needed.
5. Run setup in an empty temporary `PDF_INSPECTOR_HOME`.
6. Smoke-test detect, raw/compact Markdown, selected pages, items JSON,
   analyze JSON, and CMap-backed extraction.
7. Update CLI documentation when flags or JSON fields change.
