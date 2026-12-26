#!/bin/bash
# Double click this to start the agent, or to run it again whenever you like.
cd "$(dirname "$0")"
bash setup.sh || echo "It stopped with an error. Read the last lines above to see which step failed."
echo; read -r -p "Press Return to close."
