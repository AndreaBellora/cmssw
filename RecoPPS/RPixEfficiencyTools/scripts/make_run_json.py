#!/usr/bin/env python3
"""Extract one run from a certification JSON. Run after cmsenv."""
import argparse
from FWCore.PythonUtilities.LumiList import LumiList

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--json', default='/eos/project-c/ctpps/Operations/DataExternalConditions/2017/'
                                      'combined_RPIN_CMS_EraB_150.json')
parser.add_argument('--run', default='297050')
parser.add_argument('--output', default=None)
args = parser.parse_args()

certified = LumiList(filename=args.json).getCompactList()
if args.run not in certified:
    raise SystemExit('Run %s is not in %s' % (args.run, args.json))

output = args.output or 'run%s.json' % args.run
LumiList(compactList={args.run: certified[args.run]}).writeJSON(output)
print('Wrote %s: %s' % (output, certified[args.run]))