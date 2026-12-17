#!/usr/bin/env bash
# Fetches apache/ossie-converters at the two commits run.sh uses into
# ossie/.converters/ (git-ignored) and installs each converter's locked
# environment with uv. Needs git and uv; nothing else is installed.
#
#   pin   5443d9794a61013f1f765fa672e6d9cb001d9ad8, ossie submodule 0d83b6d (spec 0.3.0.dev0)
#   main  d8d703a355535103dd0c48d8e458ef28d92b9ca0 (2026-12-15), dbt converter only
set -euo pipefail
cd "$(dirname "$0")"

fetch() {
  local dir=$1 sha=$2
  [ -d "$dir/.git" ] || git clone --quiet https://github.com/apache/ossie-converters "$dir"
  git -C "$dir" fetch --quiet origin "$sha"
  git -C "$dir" checkout --quiet --detach "$sha"
  git -C "$dir" submodule update --init --quiet
}

fetch .converters/pin 5443d9794a61013f1f765fa672e6d9cb001d9ad8
fetch .converters/main d8d703a355535103dd0c48d8e458ef28d92b9ca0

for c in dbt databricks microsoft; do
  (cd ".converters/pin/$c" && uv sync --locked --no-dev --quiet)
done
(cd .converters/main/dbt && uv sync --locked --no-dev --quiet)
echo "converters ready in $(pwd)/.converters"
