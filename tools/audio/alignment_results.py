"""The results an `alignment` job leaves behind (tools/audio/METHOD.md, "Where it runs"), for its commit step.

    python3 tools/audio/alignment_results.py tools/works/<work>/audio/<source> <video id> [<video id> …]

Prints, one per line, the result files that exist (<source>/alignment/<video id>.json), so the job commits every
recording it finished or began, and names on stderr each recording that left none. Exit code 0 when every recording has
its result, 3 when one has none: the job saves what it has first and fails after, so a job that ran out of time loses
nothing it did and still shows red.

    python3 tools/audio/alignment_results.py --work-folder tools/works/<work>/audio/<source>

Prints the folder of the source's work in the library (library/<tradition>/<shelf>/<work>), for the job to check out
beside the source folder: the aligner reads the work's lines there.
"""
import json, os, sys

STAGES = ('alignment', 'repair', 'voice')

def stage():
    """The stage a run works for (the environment's STAGE; alignment unless said): the alignment of a recording's
    windows, the repair stage's second look in its small windows (repair_rhythm.py), or where the voice stops and starts
    over the whole recording (voice_mms.py)."""
    s = os.environ.get('STAGE') or 'alignment'
    if s not in STAGES: sys.exit(f'STAGE is {s!r}: one of {", ".join(STAGES)}')
    return s

def windows_path(source):
    """The windows a run aligns: <source>/<stage>/windows.json."""
    return os.path.join(source, stage(), 'windows.json')

def result_path(source, vid):
    """Where a recording's raw result is kept: the one place that says so (alignment_mms.py writes it there,
    alignment_merge.py and repair_rhythm.py read it there, the workflow commits it from there): <source>/<stage>/<video id>.json."""
    return os.path.join(source, stage(), vid + '.json')

def work_folder(source):
    """The source's work in the library, from the repository's root: library/<the work of source.json>."""
    return 'library/' + json.load(open(os.path.join(source, 'source.json'), encoding='utf-8'))['work']

def work_file(source):
    """The work's file in the checkout that holds the source folder (<root>/tools/works/<work>/audio/<source>). A job
    has the scripts in one checkout and the source in another; the work is read beside the source, from the same
    branch as its windows."""
    root = os.path.abspath(os.path.join(source, *['..'] * 5))
    return os.path.join(root, *work_folder(source).split('/'), 'work.json')

def results(source, ids):
    """(the result files that exist, the ids that have none), in the order given."""
    found, missing = [], []
    for v in ids:
        f = result_path(source, v)
        (found if os.path.isfile(f) else missing).append(f if os.path.isfile(f) else v)
    return found, missing

def main(argv):
    if len(argv) == 2 and argv[0] == '--work-folder': print(work_folder(argv[1])); return
    if len(argv) < 2: sys.exit(__doc__)
    found, missing = results(argv[0], argv[1:])
    for f in found: print(f)
    for v in missing: print(f'::error::no result for {v}: {result_path(argv[0], v)} is missing', file=sys.stderr)
    sys.exit(3 if missing else 0)

if __name__ == '__main__': main(sys.argv[1:])
