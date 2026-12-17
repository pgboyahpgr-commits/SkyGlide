"""Summarize the app's recent Android frame timings without reading screenshots or logs."""
import argparse
import json
import math
import subprocess


def frame_report(dump):
    milliseconds = []
    for section in dump.split('---PROFILEDATA---')[1::2]:
        columns = None
        for row in section.splitlines():
            parts = row.strip().split(',')
            if parts[0] == 'Flags':
                columns = parts
            elif columns:
                fields = dict(zip(columns, parts))
                try:
                    if int(fields['Flags']) != 0:
                        continue
                    elapsed = int(fields['FrameCompleted']) - int(fields['IntendedVsync'])
                except (KeyError, ValueError):
                    continue
                if 0 < elapsed < 60_000_000_000:
                    milliseconds.append(elapsed / 1_000_000)
    if not milliseconds:
        raise ValueError('No complete frames. Open SkyGlide and interact with its controls first.')
    milliseconds.sort()
    n = len(milliseconds)
    return dict(frames=n, p50_ms=milliseconds[math.ceil(.50*n)-1],
                p95_ms=milliseconds[math.ceil(.95*n)-1],
                over_60hz_budget=sum(x > 1000/60 for x in milliseconds))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--serial')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        example = ('---PROFILEDATA---\nFlags,IntendedVsync,FrameCompleted,\n'
                   '0,1,12000001,\n1,1,40000001,\n0,5,21000005,\n0,5,2,\n---PROFILEDATA---')
        assert frame_report(example) == dict(frames=2, p50_ms=12, p95_ms=21, over_60hz_budget=1)
    else:
        adb = ['adb'] + (['-s', args.serial] if args.serial else [])
        dump = subprocess.check_output(adb + ['shell', 'dumpsys', 'gfxinfo', 'dev.glidecue',
                                             'framestats'], text=True)
        print(json.dumps(frame_report(dump), indent=2))
