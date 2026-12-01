"""The results an `alignment` job leaves behind (tools/audio/METHOD.md, "Where it runs"), for its commit step.

    python3 tools/audio/alignment_results.py tools/works/<work>/audio/<source> <video id> [<video id> …]

Prints, one per line, the result files that exist (<source>/alignment/<video id>.json), so the job commits every
recording it finished or began, and names on stderr each recording that left none. Exit code 0 when every recording has
its result, 3 when one has none: the job saves what it has first and fails after, so a job that ran out of time loses
nothing it did and still shows red.
"""
import os, sys

def result_path(source, vid):
    """Where a recording's raw result is kept: the one place that says so (alignment_mms.py writes it there,
    alignment_merge.py reads it there, the workflow commits it from there)."""
    return os.path.join(source, 'alignment', vid + '.json')

def results(source, ids):
    """(the result files that exist, the ids that have none), in the order given."""
    found, missing = [], []
    for v in ids:
        f = result_path(source, v)
        (found if os.path.isfile(f) else missing).append(f if os.path.isfile(f) else v)
    return found, missing

def main(argv):
    if len(argv) < 2: sys.exit(__doc__)
    found, missing = results(argv[0], argv[1:])
    for f in found: print(f)
    for v in missing: print(f'::error::no result for {v}: {result_path(argv[0], v)} is missing', file=sys.stderr)
    sys.exit(3 if missing else 0)

if __name__ == '__main__': main(sys.argv[1:])
