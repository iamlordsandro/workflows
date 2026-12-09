#!/usr/bin/env bash
set -euo pipefail

# Docker can accept the connection before the HTTP server is listening.
exec curl --fail --silent --show-error --output /dev/null \
  --retry 8 --retry-all-errors --retry-delay 1 --retry-max-time 12 \
  --connect-timeout 2 --max-time 3 \
  "${1:?Pass the container health URL}"
