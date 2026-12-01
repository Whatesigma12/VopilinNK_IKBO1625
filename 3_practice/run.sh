#!/bin/sh
set -eu
cd "$(dirname "$0")"
module="$1"
shift
exec python3 -m "src.$module" "$@"
