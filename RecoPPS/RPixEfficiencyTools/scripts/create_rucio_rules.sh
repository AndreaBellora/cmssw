#!/bin/bash

RSE="T2_PL_Cyfronet"
LIFETIME=2592000

source /cvmfs/cms.cern.ch/rucio/setup-py3.sh
export RUCIO_ACCOUNT=$USER

while IFS= read -r lfn; do
    [[ -z "$lfn" ]] && continue

    echo "Requesting replication of $lfn"

    rucio --verbose add-rule \
        "cms:${lfn}" \
        1 "$RSE" \
        --lifetime "$LIFETIME" \
        --activity "User AutoApprove" \
        --ask-approval

done < das_files.txt