#!/bin/sh
set -eu
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/scripts"
cp scripts/mirror-push.sh "$work/scripts/"
cd "$work"
git init -q
sh -n scripts/mirror-push.sh
export MIRROR_PROVIDER=gitee MIRROR_TOKEN=synthetic-test-only GIT_TERMINAL_PROMPT=0
fill() { git -c credential.helper= -c credential.useHttpPath=true -c 'credential.helper=!sh scripts/mirror-push.sh --credential' credential fill; }
request() { printf 'protocol=%s\nhost=%s\npath=%s\n\n' "$1" "$2" "$3"; }
path=AndrewLamSingapore/maxwell-operations-toolkit.git
out=$(request https gitee.com "$path" | fill)
printf '%s\n' "$out" | grep -qx 'username=AndrewLamSingapore'
printf '%s\n' "$out" | grep -qx 'password=synthetic-test-only'
export MIRROR_PROVIDER=atomgit
out=$(request https atomgit.com "$path" | fill)
printf '%s\n' "$out" | grep -qx 'username=oauth2'
printf '%s\n' "$out" | grep -qx 'password=synthetic-test-only'
for fixture in 'http atomgit.com AndrewLamSingapore/maxwell-operations-toolkit.git' 'https gitee.com AndrewLamSingapore/maxwell-operations-toolkit.git' 'https atomgit.com other/repo.git'; do
  set -- $fixture
  if request "$1" "$2" "$3" | fill >/dev/null 2>&1; then
    echo 'Unexpected credential grant' >&2
    exit 1
  fi
done
[ -z "$(git remote)" ]
! grep -q synthetic-test-only .git/config
MIRROR_TOKEN= sh scripts/mirror-push.sh
printf '%s\n' 'PASS: two allowed and three denied credential requests; no persisted remote or token'
