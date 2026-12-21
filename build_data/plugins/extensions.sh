#!/bin/sh
set -eux



GS_VERSION_LATEST="${GS_VERSION%.*}".x
major="${GS_VERSION%%.*}"
local community_plugin_version

if [[ "${GS_VERSION}" =~ (${major}\.[0-9]+\.[0-9]+) ]]; then
      community_plugin_version="${BASH_REMATCH[1]}"
  else
      echo "Could not extract GeoServer ${major}.x.y version from GS_VERSION=${GS_VERSION}" >&2
      return 1
fi

python3 /work/stable_plugins.py ${GS_VERSION} https://sourceforge.net/projects/geoserver/files/GeoServer

python3 /work/community_plugins.py \
  "${GS_VERSION_LATEST}" \
  "${COMMUNITY_EXTENSION_PLUGIN_BASE_URL}"

