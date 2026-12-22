#!/bin/bash
# Pileup profile of the HLT_ZeroBias sample. Run after cmsenv and compute_lumi.sh.
# Usage: compute_pileup.sh [run.json]
set -e

JSON=${1:-run297050.json}
TAG=$(basename "$JSON" .json)
CSV="lumi_ZeroBias_${TAG}_byls.csv"
PU_JSON=${PU_JSON:-/eos/user/c/cmsdqm/www/CAF/certification/Collisions17/13TeV/PileUp/UltraLegacy/pileup_latest.txt}
XSEC=${XSEC:-69200}   # minimum bias cross section in ub

for f in "$JSON" "$CSV" "$PU_JSON"; do
  [ -f "$f" ] || { echo "Missing $f"; exit 1; }
done

# Weight each lumisection by the ZeroBias effective lumi (accounts for prescale changes)
pileupReCalc_HLTpaths.py -i "$CSV" --inputLumiJSON "$PU_JSON" \
  -o "pileup_input_ZeroBias_${TAG}.txt" --runperiod Run2

for MODE in true observed; do
  pileupCalc.py -i "$JSON" --inputLumiJSON "pileup_input_ZeroBias_${TAG}.txt" \
    --calcMode "$MODE" --minBiasXsec "$XSEC" --maxPileupBin 100 --numPileupBins 100 \
    "pileup_${MODE}_ZeroBias_${TAG}.root"
done