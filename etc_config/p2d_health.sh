#!/bin/sh
# Healthcheck of Dockerfile.p2d. Django only answers requests for its own host name: the first one of ALLOWED_HOST.
host="${ALLOWED_HOST%%,*}"
host="${host#*://}"
exec curl --fail --silent --output /dev/null -H "Host: ${host%%/*}" -H "X-Forwarded-Proto: https" http://127.0.0.1:4000/
