#!/bin/sh
# Publish K-Chef Kitchen: refresh the site files, commit main, and update the gh-pages branch
# that GitHub Pages serves at https://henry88587113-tech.github.io/k-chef-world/
set -e
cd "$(dirname "$0")"
REPO="https://github.com/henry88587113-tech/k-chef-world.git"

git add -A
git commit -m "Update K-Chef Kitchen site $(date +%Y-%m-%d)" || true
git push origin main || true

rm -rf .ghp && mkdir .ghp
cp index.html sw.js manifest.webmanifest apple-touch-icon.png favicon.png \
   icon-192.png icon-512.png icon-maskable-512.png .ghp/
mkdir -p .ghp/assets && cp assets/guide.mp4 assets/guide-poster.jpg .ghp/assets/ 2>/dev/null || true
cd .ghp
git init -q && git checkout -q -b gh-pages
git add -A
git -c user.email="henry88587113@gmail.com" -c user.name="henry88587113-tech" commit -q -m "deploy $(date +%Y-%m-%d)"
git push -f "$REPO" gh-pages
rm -rf .ghp
echo "Published: https://henry88587113-tech.github.io/k-chef-world/"
