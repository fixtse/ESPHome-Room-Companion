#!/usr/bin/env bash
# README promotional images: renders dev/emulator/scenarios/showcase.json on both
# panels and screenshots the configuration page (layout editor, Idle screen,
# Device settings) in headless Chromium. Run on devserv under the task lease:
#
#   dev/emulator/promo.sh            -> dev/emulator/out/ (device PNGs) + dev/emulator/out/promo/web-*.png
set -euo pipefail
cd "$(dirname "$0")/../.."
dev/emulator/render.sh --no-compare --landscape --scenario dev/emulator/scenarios/showcase.json
cache="${RC_EMU_CACHE:-$HOME/.cache/rc-emulator}"
docker run --rm --name "rc-promo-web-$$" -e PROMO_DPR="${PROMO_DPR:-2}" -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/src -v "$cache/npm":/cache/npm -w /src \
  --entrypoint bash mcr.microsoft.com/playwright:v1.56.1-noble -lc \
  'm=/cache/npm/node_modules ok=/cache/npm/.ready-playwright-1.56.1-mdi-7.4.47
   { flock 9; [ -f $ok ] || { npm install --silent --prefix /cache/npm --no-audit --no-fund playwright@1.56.1 @mdi/svg@7.4.47 >/dev/null && touch $ok; }; } 9>/cache/npm/.lock &&
   MDI_SVG_DIR=$m/@mdi/svg/svg NODE_PATH=$m node dev/emulator/promo-web.cjs dev/emulator/out 35 dev/emulator/out/promo'
python3 dev/emulator/promo-compose.py dev/emulator/out "${1:-emulator/out/promo/readme}"
