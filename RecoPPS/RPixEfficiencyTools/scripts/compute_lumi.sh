#!/bin/bash
# Prescale-corrected lumi for HLT_ZeroBias. Run in a shell WITHOUT cmsenv.
# Usage: compute_lumi.sh [run.json]
shopt -s expand_aliases
source /cvmfs/cms-bril.cern.ch/cms-lumi-pog/brilws-docker/brilws-env
set -e

JSON_FULLYEAR="/eos/project-c/ctpps/Operations/DataExternalConditions/2017/combined_RPIN_CMS.json"
JSON=${1:-run297050.json}
TAG=$(basename "$JSON" .json)
[ -f "$JSON" ] || { echo "Missing $JSON: run make_run_json.py first"; exit 1; }

COMMON=(-b "STABLE BEAMS"
        --normtag /cvmfs/cms-bril.cern.ch/cms-lumi-pog/Normtags/normtag_PHYSICS.json
        -u /pb)

echo "=== CMS recorded lumi (full 2017, no trigger) ==="
brilcalc lumi "${COMMON[@]}" -i "$JSON_FULLYEAR"

echo "=== CMS recorded lumi (selected JSON, no trigger) ==="
brilcalc lumi "${COMMON[@]}" -i "$JSON"

echo "=== HLT_ZeroBias effective lumi (selected JSON) ==="
brilcalc lumi "${COMMON[@]}" -i "$JSON" --hltpath "HLT_ZeroBias_v*" | tee "lumi_ZeroBias_${TAG}.txt"

# Per lumisection, needed by the pileup script
brilcalc lumi "${COMMON[@]}" -i "$JSON" --hltpath "HLT_ZeroBias_v*" --byls -o "lumi_ZeroBias_${TAG}_byls.csv"