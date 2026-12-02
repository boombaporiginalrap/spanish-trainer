#!/bin/bash
# usage: tools/dupchk.sh "cand 1" "cand 2" ...  -> prints files containing each (case-insensitive)
cd "$(dirname "$0")/.."
for h in "$@"; do echo "== $h: $(grep -il -- "$h" levels/existing-heads.txt b2/*.js c1/*.js c2/*.js 2>/dev/null | tr '\n' ' ')"; done
