#!/usr/bin/env bash
set -euo pipefail

APP_SLUG="path-of-thorns"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
INSTALL_DIR="$DATA_HOME/$APP_SLUG"
ICON_BASE="$DATA_HOME/icons/hicolor"

# Preserve save.json unless --purge is supplied
if [[ "${1:-}" == "--purge" ]]; then
  rm -rf "$INSTALL_DIR"
  echo "Removed app and save data at $INSTALL_DIR"
else
  rm -rf "$INSTALL_DIR/app" "$INSTALL_DIR/assets" "$INSTALL_DIR/path_of_thorns.py" \
         "$INSTALL_DIR/start.sh" "$INSTALL_DIR/uninstall.sh" \
         "$INSTALL_DIR/README.md" "$INSTALL_DIR/LICENSE" \
         "$INSTALL_DIR/webkit_data" "$INSTALL_DIR/webkit_cache"
  echo "Removed app files (kept save.json in $INSTALL_DIR). Use --purge to delete saves."
fi

rm -f "$HOME/.local/bin/$APP_SLUG"
rm -f "$DATA_HOME/applications/$APP_SLUG.desktop"
rm -f "$ICON_BASE/512x512/apps/$APP_SLUG.png" \
      "$ICON_BASE/256x256/apps/$APP_SLUG.png" \
      "$ICON_BASE/128x128/apps/$APP_SLUG.png" \
      "$ICON_BASE/scalable/apps/$APP_SLUG.svg"

command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$DATA_HOME/applications" || true
echo "Uninstalled Path of Thorns."
