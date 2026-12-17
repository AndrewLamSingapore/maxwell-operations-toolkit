#!/bin/sh
set -eu

case "${MIRROR_PROVIDER:-}" in
  gitee) host=gitee.com; username=AndrewLamSingapore ;;
  atomgit) host=atomgit.com; username=oauth2 ;;
  *) echo 'Unsupported mirror provider' >&2; exit 1 ;;
esac
path=AndrewLamSingapore/maxwell-operations-toolkit.git

if [ "${1:-}" = --credential ]; then
  [ "${2:-}" = get ] || exit 0
  protocol= requested_host= requested_path=
  while IFS= read -r line && [ -n "$line" ]; do
    case "$line" in
      protocol=*) protocol=${line#protocol=} ;;
      host=*) requested_host=${line#host=} ;;
      path=*) requested_path=${line#path=} ;;
    esac
  done
  [ "$protocol" = https ] && [ "$requested_host" = "$host" ] && [ "$requested_path" = "$path" ] || exit 0
  [ -n "${MIRROR_TOKEN:-}" ] || exit 0
  printf 'username=%s\npassword=%s\n' "$username" "$MIRROR_TOKEN"
  exit 0
fi

[ "$#" -eq 0 ] || exit 1
if [ -z "${MIRROR_TOKEN:-}" ]; then
  printf '%s token not set; skipping mirror sync\n' "$MIRROR_PROVIDER"
  exit 0
fi
export GIT_TERMINAL_PROMPT=0
# Supply credentials only for the exact HTTPS repository on request.
# Do not write provider tokens to Git configuration or command arguments.
git -c credential.helper= \
  -c credential.useHttpPath=true \
  -c 'credential.helper=!sh scripts/mirror-push.sh --credential' \
  push "https://$host/$path" HEAD:refs/heads/main
