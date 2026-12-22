#!/bin/sh
# Fetch the DOS/VS Release 34 "5-Pack" disks into work/dos (not in git). About 650 MB of download.
set -e
cd "$(dirname "$0")"; rm -rf work/dimg work/dtmp work/dos.new; mkdir -p work/dimg work/dtmp work/dos.new
# Docker Hub limits downloads; Google's mirror serves the same image, checked by its digest.
for host in docker.io mirror.gcr.io; do
  skopeo --insecure-policy copy --retry-times 0 docker://$host/fjankowski77/hercules-dosvs-5pk@sha256:cfaffcba10550466990b6de4b810a1b89816fa2c860f5456b990399b96e0dba3 dir:work/dimg && break
done
test -s work/dimg/manifest.json
L=$(jq -r '.layers[-2].digest' work/dimg/manifest.json | cut -d: -f2)
tar -xf work/dimg/$L -C work/dtmp --no-same-owner --exclude='*.mov' sim
for v in DOSR34 PWRR34 VSAM01 OPTLB1 WORK01; do mv work/dtmp/sim/DOSVS*/$v.3350.* work/dos.new/$v.cckd; done
rm -rf work/dimg work/dtmp; mv work/dos.new work/dos   # last, so that a failed download can simply be repeated
