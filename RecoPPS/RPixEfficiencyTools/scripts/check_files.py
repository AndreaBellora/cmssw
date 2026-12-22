#!/usr/bin/env python3
"""Check which files of a LFN list can actually be read over xrootd.

For each LFN:
  1. xrdfs locate : does any server know the file?
  2. xrdfs stat   : is the size non-zero?
  3. --deep       : open it with edmFileUtil (needs cmsenv) and count events,
                    which catches truncated or corrupted files.

Writes <list>_ok.txt and <list>_bad.txt (with the reason as a comment).
Needs a grid proxy: voms-proxy-init --voms cms

Examples:
  check_files.py inputfiles_run297050.txt
  check_files.py inputfiles_run297050.txt --deep -j 8
  check_files.py inputfiles_run297050.txt --redirector root://eoscms.cern.ch/
  check_files.py inputfiles_run297050.txt --redirector root://xrootd-cms.infn.it/   # other global redirector
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor


def run(cmd, timeout):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -1, '', 'timeout after %ds' % timeout


def split_url(name, default_redirector):
    """Return (host, path) from an LFN or a full root:// URL."""
    if name.startswith('/store/'):
        host, path = default_redirector, name
    else:
        m = re.match(r'(root://[^/]+)/+(/?.*)', name)
        if not m:
            return None, name
        host, path = m.group(1), '/' + m.group(2).lstrip('/')
    return host.rstrip('/'), path


def check(name, args):
    host, path = split_url(name, args.redirector)
    if host is None:
        return name, False, 'cannot parse', None
    url = '%s/%s' % (host, path)  # root://host//store/...
    last = ''
    for attempt in range(args.retries + 1):
        rc, out, err = run(['xrdfs', host, 'locate', path], args.timeout)
        if rc != 0:
            last = 'locate failed: ' + (err.strip().splitlines() or ['?'])[-1]
            time.sleep(1)
            continue
        server = out.split()[0] if out.split() else '?'

        rc, out, err = run(['xrdfs', host, 'stat', path], args.timeout)
        if rc != 0:
            last = 'stat failed on %s: %s' % (server, (err.strip().splitlines() or ['?'])[-1])
            time.sleep(1)
            continue
        m = re.search(r'Size:\s+(\d+)', out)
        size = int(m.group(1)) if m else 0
        if size == 0:
            return name, False, 'zero size on %s' % server, None

        if args.deep:
            rc, out, err = run(['edmFileUtil', url], args.deep_timeout)
            m = re.search(r'(\d+)\s+events', out)
            if rc != 0 or not m:
                last = 'cannot open with edmFileUtil: ' + \
                       ((err or out).strip().splitlines() or ['?'])[-1]
                time.sleep(1)
                continue
            return name, True, '%s, %.2f GB, %s events' % (server, size / 1e9, m.group(1)), size
        return name, True, '%s, %.2f GB' % (server, size / 1e9), size
    return name, False, last, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('filelist')
    ap.add_argument('--redirector', default='root://cms-xrd-global.cern.ch/')
    ap.add_argument('-j', '--jobs', type=int, default=8)
    ap.add_argument('--deep', action='store_true', help='also open each file with edmFileUtil')
    ap.add_argument('--retries', type=int, default=2)
    ap.add_argument('--timeout', type=int, default=60, help='seconds per xrdfs call')
    ap.add_argument('--deep-timeout', type=int, default=300, help='seconds per edmFileUtil call')
    args = ap.parse_args()

    if not shutil.which('xrdfs'):
        sys.exit('xrdfs not found (use lxplus, or a shell with the CMSSW/grid environment)')
    if args.deep and not shutil.which('edmFileUtil'):
        sys.exit('--deep needs edmFileUtil: run cmsenv first')
    if subprocess.run(['voms-proxy-info', '--exists', '--valid', '1:00'],
                      capture_output=True).returncode != 0:
        sys.exit('No valid grid proxy (>1h): voms-proxy-init --voms cms --valid 192:00')

    with open(args.filelist) as f:
        names = [l.strip() for l in f if l.strip() and not l.startswith('#')]

    results = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for i, r in enumerate(pool.map(lambda n: check(n, args), names), 1):
            results.append(r)
            print('[%d/%d] %s  %s  %s' % (i, len(names), 'OK ' if r[1] else 'BAD', r[0], r[2]), flush=True)

    base = os.path.splitext(args.filelist)[0]
    good = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    with open(base + '_ok.txt', 'w') as f:
        f.writelines(r[0] + '\n' for r in good)
    with open(base + '_bad.txt', 'w') as f:
        f.writelines('%s  # %s\n' % (r[0], r[2]) for r in bad)

    print('\n%d files: %d OK, %d BAD' % (len(results), len(good), len(bad)))
    print('Wrote %s_ok.txt and %s_bad.txt' % (base, base))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()