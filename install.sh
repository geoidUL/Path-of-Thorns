#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP_SLUG="path-of-thorns"
INSTALL_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/$APP_SLUG"
BIN_DIR="$HOME/.local/bin"
APPS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICON_BASE="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor"

echo "Installing Path of Thorns (rootless) into $INSTALL_DIR ..."

mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$APPS_DIR" \
  "$ICON_BASE/512x512/apps" "$ICON_BASE/256x256/apps" \
  "$ICON_BASE/128x128/apps" "$ICON_BASE/scalable/apps"

rm -rf "$INSTALL_DIR/app" "$INSTALL_DIR/assets"
cp -r "$APP_DIR/app" "$INSTALL_DIR/app"
cp -r "$APP_DIR/assets" "$INSTALL_DIR/assets"
cp "$APP_DIR/path_of_thorns.py" "$INSTALL_DIR/path_of_thorns.py"
cp "$APP_DIR/start.sh" "$INSTALL_DIR/start.sh"
cp "$APP_DIR/uninstall.sh" "$INSTALL_DIR/uninstall.sh"
cp "$APP_DIR/README.md" "$INSTALL_DIR/README.md"
cp "$APP_DIR/LICENSE" "$INSTALL_DIR/LICENSE"
chmod +x "$INSTALL_DIR/path_of_thorns.py" "$INSTALL_DIR/start.sh" "$INSTALL_DIR/uninstall.sh"

# Icons
cp "$APP_DIR/assets/icon.png" "$ICON_BASE/512x512/apps/$APP_SLUG.png"
cp "$APP_DIR/assets/icon-256.png" "$ICON_BASE/256x256/apps/$APP_SLUG.png"
cp "$APP_DIR/assets/icon-128.png" "$ICON_BASE/128x128/apps/$APP_SLUG.png"
cp "$APP_DIR/assets/icon.svg" "$ICON_BASE/scalable/apps/$APP_SLUG.svg"

# CLI launcher
cat > "$BIN_DIR/$APP_SLUG" <<EOF
#!/usr/bin/env bash
exec "$INSTALL_DIR/start.sh" "\$@"
EOF
chmod +x "$BIN_DIR/$APP_SLUG"

# Desktop entry
cat > "$APPS_DIR/$APP_SLUG.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Path of Thorns
Comment=2D shadow parkour & boss rush platformer (40 levels + King of Thorns)
Exec=$INSTALL_DIR/start.sh
Icon=$APP_SLUG
Terminal=false
Categories=Game;ActionGame;
StartupNotify=true
StartupWMClass=io.github.geoidul.pathofthorns
Keywords=game;platformer;parkour;metroidvania;thorns;
EOF
chmod 755 "$APPS_DIR/$APP_SLUG.desktop"

command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS_DIR" || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -f -t "$ICON_BASE" >/dev/null 2>&1 || true

echo ""
echo "Installed! Launch from your application menu or run:"
echo "  $APP_SLUG"
echo ""
echo "Runtime check:"
python3 "$INSTALL_DIR/path_of_thorns.py" --diag || true
