#!/bin/bash
# Puts one video on the "video" branch (one commit, replaced each time) and prints its public link.
set -e
F=$(realpath "$1"); U=$(git remote get-url origin); D=$(mktemp -d); cp "$F" "$D/"; cd "$D"
git init -q -b video; git add .; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Video for upload"
git push -q -f "$U" video
echo "https://raw.githubusercontent.com/ciukabra45-collab/Cosmeow/video/$(basename "$F")"
