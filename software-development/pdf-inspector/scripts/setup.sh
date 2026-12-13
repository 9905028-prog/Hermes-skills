#!/bin/sh

set -eu
umask 077

DEFAULT_UPSTREAM_VERSION='0.1.7'
DEFAULT_UPSTREAM_CRATE_SHA256='f7475018de0880b394b7cc50f871fac0c010aa411dcd14c64074a3e640a4c05c'
DEFAULT_RUST_TOOLCHAIN='1.97.1'
RUSTUP_VERSION='1.29.0'

UPSTREAM_VERSION="${PDF_INSPECTOR_VERSION:-$DEFAULT_UPSTREAM_VERSION}"
RUST_TOOLCHAIN="${PDF_INSPECTOR_RUST_TOOLCHAIN:-$DEFAULT_RUST_TOOLCHAIN}"
FORCE_BOOTSTRAP="${PDF_INSPECTOR_FORCE_BOOTSTRAP:-0}"
if [ -n "${PDF_INSPECTOR_CRATE_SHA256:-}" ]; then
    UPSTREAM_CRATE_SHA256=$PDF_INSPECTOR_CRATE_SHA256
elif [ "$UPSTREAM_VERSION" = "$DEFAULT_UPSTREAM_VERSION" ]; then
    UPSTREAM_CRATE_SHA256=$DEFAULT_UPSTREAM_CRATE_SHA256
else
    UPSTREAM_CRATE_SHA256=''
fi

FORCE=0
PRINT_BIN_DIR=0
PRINT_CACHE_DIR=0
NO_INSTALL=0
CHECK=0

usage() {
    printf '%s\n' \
        "Usage: setup.sh [--force] [--print-bin-dir] [--print-cache-dir] [--no-install] [--check]" \
        "" \
        "Builds pdf-inspector ${UPSTREAM_VERSION} in a disposable Rust environment." \
        "Only verified native binaries and bundled CMaps remain in the user cache." \
        "" \
        "Options:" \
        "  --no-install  Resolve --print-bin-dir without downloading or building" \
        "  --check       Verify the cached runtime without modifying it" \
        "" \
        "Environment:" \
        "  PDF_INSPECTOR_HOME             Absolute runtime cache root" \
        "  PDF_INSPECTOR_VERSION          Upstream crate version (release SemVer only)" \
        "  PDF_INSPECTOR_CRATE_SHA256     Required checksum for a version override" \
        "  PDF_INSPECTOR_RUST_TOOLCHAIN   Exact Rust version (default: ${DEFAULT_RUST_TOOLCHAIN})" \
        "  PDF_INSPECTOR_FORCE_BOOTSTRAP  Set to 1 to ignore an existing Cargo"
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --force)
            FORCE=1
            ;;
        --print-bin-dir)
            PRINT_BIN_DIR=1
            ;;
        --print-cache-dir)
            PRINT_CACHE_DIR=1
            ;;
        --no-install)
            NO_INSTALL=1
            ;;
        --check)
            CHECK=1
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            printf 'setup.sh: unknown option: %s\n' "$1" >&2
            usage >&2
            exit 2
            ;;
    esac
    shift
done

if ! printf '%s\n' "$UPSTREAM_VERSION" |
    grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    printf 'setup.sh: invalid PDF_INSPECTOR_VERSION: %s\n' "$UPSTREAM_VERSION" >&2
    exit 2
fi

if ! printf '%s\n' "$RUST_TOOLCHAIN" |
    grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    printf 'setup.sh: PDF_INSPECTOR_RUST_TOOLCHAIN must be an exact version: %s\n' \
        "$RUST_TOOLCHAIN" >&2
    exit 2
fi

if [ -z "$UPSTREAM_CRATE_SHA256" ]; then
    printf '%s\n' \
        'setup.sh: PDF_INSPECTOR_CRATE_SHA256 is required with PDF_INSPECTOR_VERSION' >&2
    exit 2
fi

if ! printf '%s\n' "$UPSTREAM_CRATE_SHA256" |
    grep -Eq '^[0-9A-Fa-f]{64}$'; then
    printf 'setup.sh: invalid PDF_INSPECTOR_CRATE_SHA256\n' >&2
    exit 2
fi
UPSTREAM_CRATE_SHA256=$(printf '%s' "$UPSTREAM_CRATE_SHA256" | tr 'A-F' 'a-f')

case "$FORCE_BOOTSTRAP" in
    0|1) ;;
    *)
        printf 'setup.sh: PDF_INSPECTOR_FORCE_BOOTSTRAP must be 0 or 1\n' >&2
        exit 2
        ;;
esac

if [ "$NO_INSTALL" -eq 1 ] && [ "$PRINT_BIN_DIR" -ne 1 ]; then
    printf 'setup.sh: --no-install requires --print-bin-dir\n' >&2
    exit 2
fi
if [ "$CHECK" -eq 1 ] &&
    { [ "$FORCE" -eq 1 ] || [ "$PRINT_BIN_DIR" -eq 1 ] ||
      [ "$PRINT_CACHE_DIR" -eq 1 ] || [ "$NO_INSTALL" -eq 1 ]; }; then
    printf 'setup.sh: --check cannot be combined with another option\n' >&2
    exit 2
fi

cache_root() {
    if [ -n "${PDF_INSPECTOR_HOME:-}" ]; then
        printf '%s\n' "$PDF_INSPECTOR_HOME"
        return
    fi
    if [ -n "${XDG_CACHE_HOME:-}" ]; then
        printf '%s\n' "$XDG_CACHE_HOME/pdf-inspector-skill"
        return
    fi
    if [ "$(uname -s)" = "Darwin" ]; then
        printf '%s\n' "${HOME:?HOME is required}/Library/Caches/pdf-inspector-skill"
    else
        printf '%s\n' "${HOME:?HOME is required}/.cache/pdf-inspector-skill"
    fi
}

CACHE_ROOT=$(cache_root)
case "$CACHE_ROOT" in
    /*) ;;
    *)
        printf 'setup.sh: cache root must be an absolute path: %s\n' "$CACHE_ROOT" >&2
        exit 2
        ;;
esac
case "$CACHE_ROOT" in
    /|*/../*|*/..|*/./*|*/.)
        printf 'setup.sh: unsafe cache root: %s\n' "$CACHE_ROOT" >&2
        exit 2
        ;;
esac

VERSION_DIR="$CACHE_ROOT/$UPSTREAM_VERSION"
BIN_DIR="$VERSION_DIR/bin"
CMAPS_DIR="$VERSION_DIR/share/bcmaps"
MARKER="$VERSION_DIR/install-info"

if [ "$PRINT_CACHE_DIR" -eq 1 ]; then
    printf '%s\n' "$CACHE_ROOT"
    exit 0
fi

if [ "$NO_INSTALL" -eq 1 ]; then
    printf '%s\n' "$BIN_DIR"
    exit 0
fi

sha256_file() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | awk '{print $1}'
    elif command -v shasum >/dev/null 2>&1; then
        shasum -a 256 "$1" | awk '{print $1}'
    else
        printf 'setup.sh: sha256sum or shasum is required\n' >&2
        exit 1
    fi
}

sha256_stdin() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum | awk '{print $1}'
    elif command -v shasum >/dev/null 2>&1; then
        shasum -a 256 | awk '{print $1}'
    else
        printf 'setup.sh: sha256sum or shasum is required\n' >&2
        exit 1
    fi
}

sha256_tree() {
    tree_root=$1
    (
        CDPATH= cd -- "$tree_root"
        find . -type f -print | LC_ALL=C sort |
            while IFS= read -r relative_path; do
                printf '%s  %s\n' "$(sha256_file "$relative_path")" "$relative_path"
            done
    ) | sha256_stdin
}

marker_value() {
    marker_key=$1
    awk -F= -v key="$marker_key" \
        '$1 == key {sub(/^[^=]*=/, ""); print; exit}' "$MARKER"
}

is_ready() {
    [ -x "$BIN_DIR/pdf2md" ] &&
        [ -x "$BIN_DIR/detect-pdf" ] &&
        [ -x "$BIN_DIR/dump_ops" ] &&
        [ -f "$VERSION_DIR/Cargo.lock" ] &&
        [ -d "$CMAPS_DIR" ] &&
        [ -n "$(find "$CMAPS_DIR" -type f -print -quit 2>/dev/null)" ] &&
        [ -f "$MARKER" ] &&
        [ "$(marker_value upstream_version)" = "$UPSTREAM_VERSION" ] &&
        [ "$(marker_value crate_sha256)" = "$UPSTREAM_CRATE_SHA256" ] &&
        [ "$(marker_value rust_toolchain)" = "$RUST_TOOLCHAIN" ]
}

integrity_ok() {
    is_ready &&
        [ "$(marker_value pdf2md_sha256)" = "$(sha256_file "$BIN_DIR/pdf2md")" ] &&
        [ "$(marker_value detect_pdf_sha256)" = "$(sha256_file "$BIN_DIR/detect-pdf")" ] &&
        [ "$(marker_value dump_ops_sha256)" = "$(sha256_file "$BIN_DIR/dump_ops")" ] &&
        [ "$(marker_value cargo_lock_sha256)" = "$(sha256_file "$VERSION_DIR/Cargo.lock")" ] &&
        [ "$(marker_value cmaps_sha256)" = "$(sha256_tree "$CMAPS_DIR")" ]
}

if [ "$CHECK" -eq 1 ]; then
    if [ -d "$CACHE_ROOT" ] && [ ! -L "$CACHE_ROOT" ] && integrity_ok; then
        printf 'runtime=verified\n'
        exit 0
    fi
    printf 'runtime=missing_or_stale\n'
    exit 1
fi

secure_cache_root() {
    if [ -L "$CACHE_ROOT" ]; then
        printf 'setup.sh: cache root must not be a symlink: %s\n' "$CACHE_ROOT" >&2
        exit 1
    fi
    mkdir -p "$CACHE_ROOT"
    if [ -L "$CACHE_ROOT" ]; then
        printf 'setup.sh: cache root became a symlink: %s\n' "$CACHE_ROOT" >&2
        exit 1
    fi
    cache_owner=$(ls -dn "$CACHE_ROOT" | awk '{print $3}')
    if [ "$cache_owner" != "$(id -u)" ]; then
        printf 'setup.sh: cache root is not owned by the current user: %s\n' \
            "$CACHE_ROOT" >&2
        exit 1
    fi
    chmod 700 "$CACHE_ROOT"
}

secure_cache_root

if [ "$FORCE" -eq 0 ] && is_ready; then
    if [ "$PRINT_BIN_DIR" -eq 1 ]; then
        printf '%s\n' "$BIN_DIR"
    else
        printf 'pdf-inspector %s is ready at %s\n' "$UPSTREAM_VERSION" "$BIN_DIR" >&2
    fi
    exit 0
fi

LOCK_DIR="$CACHE_ROOT/.setup-$UPSTREAM_VERSION.lock"
LOCK_HELD=0
BUILD_DIR=''
RUNTIME_STAGE=''
PREVIOUS_DIR=''

cleanup() {
    if [ -n "$BUILD_DIR" ] && [ -d "$BUILD_DIR" ]; then
        rm -rf "$BUILD_DIR"
    fi
    if [ -n "$RUNTIME_STAGE" ] && [ -d "$RUNTIME_STAGE" ]; then
        rm -rf "$RUNTIME_STAGE"
    fi
    if [ -n "$PREVIOUS_DIR" ] && [ -d "$PREVIOUS_DIR" ]; then
        if [ ! -e "$VERSION_DIR" ]; then
            mv "$PREVIOUS_DIR" "$VERSION_DIR"
        else
            rm -rf "$PREVIOUS_DIR"
        fi
    fi
    if [ "$LOCK_HELD" -eq 1 ]; then
        rmdir "$LOCK_DIR" 2>/dev/null || true
    fi
}
trap cleanup EXIT HUP INT TERM

attempt=0
while ! mkdir "$LOCK_DIR" 2>/dev/null; do
    if [ "$FORCE" -eq 0 ] && is_ready; then
        if [ "$PRINT_BIN_DIR" -eq 1 ]; then
            printf '%s\n' "$BIN_DIR"
        fi
        exit 0
    fi
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 30 ]; then
        printf 'setup.sh: another setup holds %s; retry later\n' "$LOCK_DIR" >&2
        exit 1
    fi
    sleep 1
done
LOCK_HELD=1

if [ "$FORCE" -eq 0 ] && is_ready; then
    if [ "$PRINT_BIN_DIR" -eq 1 ]; then
        printf '%s\n' "$BIN_DIR"
    fi
    exit 0
fi

BUILD_DIR=$(mktemp -d "${TMPDIR:-/tmp}/pdf-inspector-setup.XXXXXX")
CARGO_HOME_DIR="$BUILD_DIR/cargo-home"
CARGO_TARGET_DIR="$BUILD_DIR/target"
INSTALL_ROOT="$BUILD_DIR/install"
SOURCE_ROOT="$BUILD_DIR/source"
CRATE_ARCHIVE="$BUILD_DIR/pdf-inspector-$UPSTREAM_VERSION.crate"
SOURCE_DIR="$SOURCE_ROOT/pdf-inspector-$UPSTREAM_VERSION"
export CARGO_HOME="$CARGO_HOME_DIR"
export CARGO_TARGET_DIR
export RUSTFLAGS="${PDF_INSPECTOR_RUSTFLAGS:--C strip=symbols}"

fetch() {
    source_url=$1
    destination=$2
    if command -v curl >/dev/null 2>&1; then
        curl --fail --location --proto '=https' --tlsv1.2 --silent --show-error \
            "$source_url" -o "$destination"
    elif command -v wget >/dev/null 2>&1; then
        wget --https-only --quiet "$source_url" -O "$destination"
    else
        printf 'setup.sh: curl or wget is required\n' >&2
        exit 1
    fi
}

rustup_target() {
    operating_system=$(uname -s)
    machine=$(uname -m)
    case "$operating_system:$machine" in
        Darwin:arm64|Darwin:aarch64)
            printf '%s\n' 'aarch64-apple-darwin'
            ;;
        Darwin:x86_64)
            printf '%s\n' 'x86_64-apple-darwin'
            ;;
        Linux:aarch64|Linux:arm64)
            printf '%s\n' 'aarch64-unknown-linux-gnu'
            ;;
        Linux:x86_64|Linux:amd64)
            printf '%s\n' 'x86_64-unknown-linux-gnu'
            ;;
        *)
            printf 'setup.sh: unsupported platform: %s %s\n' \
                "$operating_system" "$machine" >&2
            exit 1
            ;;
    esac
}

rustup_checksum() {
    case "$1" in
        aarch64-apple-darwin)
            printf '%s\n' 'aeb4105778ca1bd3c6b0e75768f581c656633cd51368fa61289b6a71696ac7e1'
            ;;
        x86_64-apple-darwin)
            printf '%s\n' '33cf85df9142bc6d29cbc62fa5ca1d4c29622cddb55213a4c1a43c457fb9b2d7'
            ;;
        aarch64-unknown-linux-gnu)
            printf '%s\n' '9732d6c5e2a098d3521fca8145d826ae0aaa067ef2385ead08e6feac88fa5792'
            ;;
        x86_64-unknown-linux-gnu)
            printf '%s\n' '4acc9acc76d5079515b46346a485974457b5a79893cfb01112423c89aeb5aa10'
            ;;
    esac
}

bootstrap_cargo() {
    target=$(rustup_target)
    rustup_init="$BUILD_DIR/rustup-init"
    expected=$(rustup_checksum "$target")
    base_url="https://static.rust-lang.org/rustup/archive/$RUSTUP_VERSION/$target/rustup-init"

    printf 'Bootstrapping isolated Rust %s with rustup %s...\n' \
        "$RUST_TOOLCHAIN" "$RUSTUP_VERSION" >&2
    fetch "$base_url" "$rustup_init"
    actual=$(sha256_file "$rustup_init")
    if [ -z "$expected" ] || [ "$expected" != "$actual" ]; then
        printf 'setup.sh: rustup-init checksum mismatch\n' >&2
        exit 1
    fi

    chmod 700 "$rustup_init"
    RUSTUP_HOME_DIR="$BUILD_DIR/rustup-home"
    export RUSTUP_HOME="$RUSTUP_HOME_DIR"
    "$rustup_init" -y --profile minimal --default-toolchain "$RUST_TOOLCHAIN" \
        --no-modify-path >&2
    CARGO_CMD="$CARGO_HOME_DIR/bin/cargo"
    RUSTC_CMD="$CARGO_HOME_DIR/bin/rustc"
}

existing_toolchain_matches() {
    existing_cargo=$(command -v cargo 2>/dev/null || true)
    existing_rustc=$(command -v rustc 2>/dev/null || true)
    [ -n "$existing_cargo" ] && [ -n "$existing_rustc" ] || return 1
    existing_rustc_version=$("$existing_rustc" --version 2>/dev/null || true)
    case "$existing_rustc_version" in
        "rustc $RUST_TOOLCHAIN "*)
            CARGO_CMD=$existing_cargo
            RUSTC_CMD=$existing_rustc
            return 0
            ;;
    esac
    return 1
}

if [ "$FORCE_BOOTSTRAP" = "1" ] || ! existing_toolchain_matches; then
    bootstrap_cargo
else
    printf 'Using matching Cargo at %s with an isolated build cache.\n' \
        "$CARGO_CMD" >&2
fi

crate_url="https://static.crates.io/crates/pdf-inspector/pdf-inspector-$UPSTREAM_VERSION.crate"
printf 'Fetching verified pdf-inspector %s source...\n' "$UPSTREAM_VERSION" >&2
fetch "$crate_url" "$CRATE_ARCHIVE"
actual_crate_sha256=$(sha256_file "$CRATE_ARCHIVE")
if [ "$actual_crate_sha256" != "$UPSTREAM_CRATE_SHA256" ]; then
    printf 'setup.sh: pdf-inspector crate checksum mismatch\n' >&2
    exit 1
fi

if ! command -v tar >/dev/null 2>&1; then
    printf 'setup.sh: tar is required\n' >&2
    exit 1
fi
mkdir -p "$SOURCE_ROOT"
if ! tar -tzf "$CRATE_ARCHIVE" |
    awk -v root="pdf-inspector-$UPSTREAM_VERSION" '
        $0 != root && index($0, root "/") != 1 {invalid = 1}
        END {exit invalid ? 1 : 0}
    '; then
    printf 'setup.sh: pdf-inspector crate contains an unexpected path\n' >&2
    exit 1
fi
tar -xzf "$CRATE_ARCHIVE" -C "$SOURCE_ROOT"
if [ ! -f "$SOURCE_DIR/Cargo.toml" ] || [ ! -f "$SOURCE_DIR/Cargo.lock" ]; then
    printf 'setup.sh: verified crate is missing Cargo.toml or Cargo.lock\n' >&2
    exit 1
fi

printf 'Building pdf-inspector %s from verified source (first run only)...\n' \
    "$UPSTREAM_VERSION" >&2
RUSTC="$RUSTC_CMD" "$CARGO_CMD" install \
    --path "$SOURCE_DIR" \
    --locked \
    --root "$INSTALL_ROOT" \
    --bins \
    --force >&2

for binary in pdf2md detect-pdf dump_ops; do
    if [ ! -x "$INSTALL_ROOT/bin/$binary" ]; then
        printf 'setup.sh: expected binary was not built: %s\n' "$binary" >&2
        exit 1
    fi
done

SOURCE_CMAPS="$SOURCE_DIR/external/bcmaps"
if [ ! -d "$SOURCE_CMAPS" ] ||
    [ -z "$(find "$SOURCE_CMAPS" -type f -print -quit 2>/dev/null)" ]; then
    printf 'setup.sh: bundled CMaps were not found in the verified crate\n' >&2
    exit 1
fi

RUNTIME_STAGE=$(mktemp -d "$CACHE_ROOT/.runtime-$UPSTREAM_VERSION.XXXXXX")
mkdir -p "$RUNTIME_STAGE/bin" "$RUNTIME_STAGE/share"
for binary in pdf2md detect-pdf dump_ops; do
    cp "$INSTALL_ROOT/bin/$binary" "$RUNTIME_STAGE/bin/$binary"
    chmod 755 "$RUNTIME_STAGE/bin/$binary"
done
cp -R "$SOURCE_CMAPS" "$RUNTIME_STAGE/share/bcmaps"
cp "$SOURCE_DIR/Cargo.lock" "$RUNTIME_STAGE/Cargo.lock"

cargo_version=$("$CARGO_CMD" --version)
rustc_version=$("$RUSTC_CMD" --version)
cmaps_sha256=$(sha256_tree "$RUNTIME_STAGE/share/bcmaps")
{
    printf 'upstream_version=%s\n' "$UPSTREAM_VERSION"
    printf 'crate_sha256=%s\n' "$UPSTREAM_CRATE_SHA256"
    printf 'rust_toolchain=%s\n' "$RUST_TOOLCHAIN"
    printf 'rustup_version=%s\n' "$RUSTUP_VERSION"
    printf 'cargo_version=%s\n' "$cargo_version"
    printf 'rustc_version=%s\n' "$rustc_version"
    printf 'installed_at_utc=%s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
    printf 'bcmaps_dir=%s\n' "$CMAPS_DIR"
    printf 'pdf2md_sha256=%s\n' "$(sha256_file "$RUNTIME_STAGE/bin/pdf2md")"
    printf 'detect_pdf_sha256=%s\n' "$(sha256_file "$RUNTIME_STAGE/bin/detect-pdf")"
    printf 'dump_ops_sha256=%s\n' "$(sha256_file "$RUNTIME_STAGE/bin/dump_ops")"
    printf 'cargo_lock_sha256=%s\n' "$(sha256_file "$RUNTIME_STAGE/Cargo.lock")"
    printf 'cmaps_sha256=%s\n' "$cmaps_sha256"
} > "$RUNTIME_STAGE/install-info"

PREVIOUS_DIR="$CACHE_ROOT/.previous-$UPSTREAM_VERSION.$$"
if [ -e "$PREVIOUS_DIR" ]; then
    printf 'setup.sh: staging collision: %s\n' "$PREVIOUS_DIR" >&2
    exit 1
fi
if [ -e "$VERSION_DIR" ]; then
    mv "$VERSION_DIR" "$PREVIOUS_DIR"
fi
mv "$RUNTIME_STAGE" "$VERSION_DIR"
RUNTIME_STAGE=''
if [ -n "$PREVIOUS_DIR" ] && [ -d "$PREVIOUS_DIR" ]; then
    rm -rf "$PREVIOUS_DIR"
fi
PREVIOUS_DIR=''

if ! integrity_ok; then
    printf 'setup.sh: installed runtime failed integrity verification\n' >&2
    exit 1
fi

printf 'Installed pdf-inspector %s at %s\n' "$UPSTREAM_VERSION" "$BIN_DIR" >&2
if [ "$PRINT_BIN_DIR" -eq 1 ]; then
    printf '%s\n' "$BIN_DIR"
fi
