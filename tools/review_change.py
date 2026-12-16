"""Apply one reviewed, exact source edit. Run from the root of a trusted Git project."""
import argparse
import difflib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unicodedata


def safe_text(value):
    return isinstance(value, str) and all(
        c in '\n\t' or unicodedata.category(c) not in ('Cc', 'Cf', 'Cs', 'Zl', 'Zp') for c in value
    )


def prepare(root, filename, proposal):
    """The caller chooses a tracked source file. The proposal can only replace text."""
    rel = Path(filename)
    if (not safe_text(filename) or not rel.parts or rel.anchor or ':' in filename or
            any(part.startswith('.') or part.endswith((' ', '.')) for part in rel.parts) or
            rel.suffix not in {'.py', '.js', '.ts', '.jsx', '.tsx', '.kt', '.java', '.cpp', '.h', '.rs', '.go'}):
        raise ValueError('Choose one relative source file.')
    target = root / rel
    if target.resolve(strict=True) != target or not target.is_file() or target.stat().st_nlink != 1:
        raise ValueError('Use a regular source file without links.')
    if subprocess.run(['git', '--literal-pathspecs', 'ls-files', '--error-unmatch', '--', str(rel)],
                      cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        raise ValueError('Choose a tracked file.')
    if target.stat().st_size > 1_000_000 or len(proposal) > 64000:
        raise ValueError('Use a smaller file or change.')
    original = target.read_bytes()
    source = original.decode('utf-8')
    update = json.loads(proposal)
    if (not isinstance(update, dict) or set(update) != {'before', 'after'} or
            not all(map(safe_text, update.values())) or not safe_text(source.replace('\r\n', '\n'))):
        raise ValueError('Expected plain before and after strings only.')
    newline = '\r\n' if '\r\n' in source else '\n'
    before, after = (update[k].replace('\n', newline) for k in ('before', 'after'))
    if not before.strip() or before == after or source.find(before) < 0 or source.find(before) != source.rfind(before):
        raise ValueError('The original block must match exactly once and the change must differ.')
    edited = source.replace(before, after, 1)
    return target, original, edited.encode('utf-8')


def replace_checked(target, expected, data):
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
        path = Path(stream.name)
        stream.write(data)
    try:
        path.chmod(stat.S_IMODE(target.stat().st_mode))
        if target.resolve() != target or target.read_bytes() != expected:
            raise ValueError('The file changed during review. No overwrite attempted.')
        os.replace(path, target)
    finally:
        path.unlink(missing_ok=True)


def review(root, filename, proposal, tests, confirm=input):
    target, original, changed = prepare(root, filename, proposal)
    lines = lambda raw: raw.decode('utf-8').splitlines(keepends=True)
    for line in difflib.unified_diff(lines(original), lines(changed), 'current', 'proposed'):
        print(line.rstrip('\r\n'))
    if tests:
        print('Tests will run with your user permissions.', repr(tests))
    if confirm('Type APPLY to accept the edit and any tests shown above. ') != 'APPLY':
        return False
    replace_checked(target, original, changed)
    if tests:
        try:
            subprocess.run(tests, cwd=root, timeout=120, check=True, shell=False)
        except (OSError, subprocess.SubprocessError, KeyboardInterrupt):
            replace_checked(target, changed, original)
            print('Test run failed. Restored the edited file.', file=sys.stderr)
            raise
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    parser.add_argument('proposal', type=Path)
    parser.add_argument('--test', nargs=argparse.REMAINDER, default=[])
    args = parser.parse_args()
    try:
        if args.proposal.stat().st_size > 64000:
            raise ValueError('Proposal too large.')
        applied = review(Path.cwd().resolve(), args.file, args.proposal.read_text(encoding='utf-8'), args.test)
        print('Edit applied.' if applied else 'Cancelled.')
    except (ValueError, OSError, EOFError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
