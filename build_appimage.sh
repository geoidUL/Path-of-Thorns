#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP_SLUG="path-of-thorns"
OUT_NAME="Path-of-Thorns-v1.0.0-x86_64.AppImage"
APPDIR="$APP_DIR/build_appdir"

if ! command -v appimagetool >/dev/null 2>&1; then
  echo "appimagetool not found. Install it or download from https://github.com/AppImage/AppImageKit/releases" >&2
  exit 1
fi

rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/$APP_SLUG"

cp -r "$APP_DIR/app" "$APP_DIR/assets" "$APP_DIR/path_of_thorns.py" "$APPDIR/usr/share/$APP_SLUG/"
cp "$APP_DIR/assets/icon.png" "$APPDIR/$APP_SLUG.png"
ln -sf "$APP_SLUG.png" "$APPDIR/.DirIcon"

cat > "$APPDIR/AppRun" <<'EOF'
#!/usr/bin/env bash
HERE="$(dirname -- "$(readlink -f -- "$0")")"
exec python3 "$HERE/usr/share/path-of-thorns/path_of_thorns.py" "$@"
EOF
chmod +x "$APPDIR/AppRun"

cp "$APP_DIR/Path-of-Thorns.desktop" "$APPDIR/$APP_SLUG.desktop"
sed -i 's|^Exec=.*|Exec=AppRun|' "$APPDIR/$APP_SLUG.desktop"

ARCH=x86_64 appimagetool "$APPDIR" "$APP_DIR/$OUT_NAME"
rm -rf "$APPDIR"
echo "Created $APP_DIR/$OUT_NAME"
