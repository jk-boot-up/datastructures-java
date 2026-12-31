#!/usr/bin/env bash
#
# animkit -- the narrated animations of this course (Java).
#
#   tools/animkit/animkit.sh build <slug>...   docs/animation.html and its narration, for every
#                                              version of a structure
#   tools/animkit/animkit.sh pages <slug>...   the same without voicing anything
#   tools/animkit/animkit.sh controls          the newest theme and audio controls in every page
#   tools/animkit/animkit.sh voices <folder>  copy new recordings to a checkout of datastructures-voices
#   tools/animkit/animkit.sh check             every page has the audio switch and the themes
#   tools/animkit/animkit.sh guides <slug>...  README.md, the explained story and its pictures, for the
#                                              projects without documents of their own ("guides all")
#   tools/animkit/animkit.sh missing           structures that still have no story
#
# One story, stories/<slug>.py, makes the pages of all versions. The stories are the same in the
# Java, C++ and C courses, and say what differs between the languages; this repository makes only the Java pages.
# It uses videokit's
# Python environment ($VIDEOKIT_HOME, default ~/.cache/videokit), which is set up on first use.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS="$(dirname "$HERE")"
"$TOOLS/videokit/videokit.sh" help >/dev/null
export VIDEOKIT_HOME="${VIDEOKIT_HOME:-$HOME/.cache/videokit}"
PYTHONPATH="$HERE:$TOOLS/dskit:$TOOLS/videokit" exec "$VIDEOKIT_HOME/venv/bin/python" "$HERE/animkit.py" "$@"
