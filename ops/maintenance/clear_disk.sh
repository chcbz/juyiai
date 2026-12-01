#!/bin/bash
# Compatibility entry: all custom retention is orchestrated by the installed host entry.
# Do not call legacy runtime backup retention directly from this wrapper.
set -Eeuo pipefail
if (( $# == 0 )); then set -- check; fi
exec /home/isp/bin/clear_disk.sh "$@"
