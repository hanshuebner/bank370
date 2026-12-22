#!/bin/sh
# Fetch VM/370 "SixPack" 1.3 disks from a public container image into work/ (not in git).
# Needs: skopeo jq hercules   (apt-get install hercules skopeo jq)
set -e
cd "$(dirname "$0")"; mkdir -p work/img work/clean
skopeo --insecure-policy copy docker://docker.io/rbanffy/vm370@sha256:9ca3100bebc9104ccde3272becea6c145d6118365de1da904e550dc41b2b851d dir:work/img
for l in $(jq -r '.layers[].digest' work/img/manifest.json | cut -d: -f2); do
  tar -xf work/img/$l -C work/clean --no-same-owner --wildcards 'home/hercules/*' 2>/dev/null || true
done
mv work/clean/home/hercules/disks/shadows work/shadows
rm -rf work/machine; mv work/clean/home/hercules work/machine; rm -rf work/img work/clean
mkdir -p work/machine/disks/shadows
sed -i -E 's/^HTTPPORT.*//' work/machine/sixpack.conf
