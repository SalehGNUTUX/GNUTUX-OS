#!/bin/bash
# sign-image.sh IMAGE SHA256:DIGEST
# Sign an image that is already in the registry, the way BlueBuild does it, and
# check the signature with the repository's public key. The public signing log
# (rekor.sigstore.dev) sometimes refuses requests for some minutes: an image
# without a signature is refused by every installed system, so keep trying.
# Needs cosign 3, COSIGN_PRIVATE_KEY, and GH_TOKEN with "packages: write".
set -euo pipefail
image="$1"; digest="$2"
[[ "$image" =~ ^ghcr\.io/salehgnutux/gnutux-os[a-z0-9-]*$ && "$digest" =~ ^sha256:[0-9a-f]{64}$ ]] || { echo "::error::not an image of this project: $image@$digest"; exit 1; }
export COSIGN_PASSWORD="" COSIGN_YES=true
cosign login ghcr.io -u "$GITHUB_ACTOR" --password-stdin <<<"$GH_TOKEN"
for wait in 0 30 60 120 240 300 300; do
  sleep "$wait"
  if cosign sign --key env://COSIGN_PRIVATE_KEY --new-bundle-format=false --use-signing-config=false --recursive "$image@$digest" &&
     cosign verify --key cosign.pub --new-bundle-format=false "$image@$digest" >/dev/null; then
    echo "Signed: $image@$digest"; exit 0
  fi
  echo "::warning::$image: not signed yet, trying again"
done
echo "::error::$image@$digest has no signature: installed systems will refuse it"; exit 1
