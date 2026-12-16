#!/bin/bash
# Pakai: LOAD_TOKEN=tokenmu ./loadtest.sh https://xxxx.cloudfront.net
# Butuh "hey": https://github.com/rakyll/hey
set -eu
hey -z 10m -c 60 -H "X-Load-Token: ${LOAD_TOKEN:?isi LOAD_TOKEN}" "${1:?isi URL}/load"
