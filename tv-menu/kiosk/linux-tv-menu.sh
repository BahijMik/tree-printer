#!/usr/bin/env bash
# =============================================================================
#  تشغيل منيو التلفزيون بوضع Kiosk على Linux / Raspberry Pi
#  Launch the TV menu in kiosk mode - no URL bar, no tabs, no screen sleep
# -----------------------------------------------------------------------------
#  chmod +x linux-tv-menu.sh && ./linux-tv-menu.sh
#
#  للتشغيل التلقائي مع الاقلاع (Raspberry Pi OS with desktop):
#    mkdir -p ~/.config/autostart
#    cp tv-menu.desktop ~/.config/autostart/
# =============================================================================
set -euo pipefail

URL="${1:-https://alshelhgroup.com/tv}"
PROFILE="${HOME}/.config/tv-menu-kiosk"

# ابحث عن متصفح متوفر
BROWSER=""
for candidate in chromium-browser chromium google-chrome google-chrome-stable; do
  if command -v "$candidate" >/dev/null 2>&1; then
    BROWSER="$candidate"
    break
  fi
done

if [ -z "$BROWSER" ]; then
  echo "لم يتم العثور على Chromium. ثبّته أولاً:" >&2
  echo "  sudo apt install -y chromium-browser" >&2
  exit 1
fi

# اطفاء شاشة التوفير ومنع الشاشة من النوم (اذا كانت الادوات متوفرة)
command -v xset      >/dev/null 2>&1 && xset s off -dpms s noblank || true
command -v unclutter >/dev/null 2>&1 && (unclutter -idle 3 &) || true

# امسح اعلام الاغلاق غير النظيف حتى لا تظهر رسالة "Restore pages?"
PREFS="${PROFILE}/Default/Preferences"
if [ -f "$PREFS" ]; then
  sed -i 's/"exit_type":"[^"]*"/"exit_type":"Normal"/; s/"exited_cleanly":false/"exited_cleanly":true/' "$PREFS" || true
fi

exec "$BROWSER" \
  --kiosk \
  --start-fullscreen \
  --user-data-dir="$PROFILE" \
  --noerrdialogs \
  --disable-infobars \
  --disable-session-crashed-bubble \
  --disable-features=TranslateUI \
  --no-first-run \
  --disable-pinch \
  --overscroll-history-navigation=0 \
  --check-for-update-interval=31536000 \
  --autoplay-policy=no-user-gesture-required \
  "$URL"
