#!/usr/bin/env python3
"""Update weekly output checklist (replace ⬜ with ✅)."""
import sys, json, argparse

def mark_output_done(filepath, day):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = content.split('
')
    found = False
    for i, line in enumerate(lines):
        if 'Day ' + str(day) in line and '⬜' in line:
            lines[i] = line.replace('⬜', '✅')
            found = True
            break
    if found:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('
'.join(lines))
        return {'status': 'updated', 'message': 'Day ' + str(day) + ' marked done'}
    return {'status': 'skipped', 'message': 'Day ' + str(day) + ' not found or already done'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('filepath')
    parser.add_argument('--day', required=True)
    args = parser.parse_args()
    r = mark_output_done(args.filepath, args.day)
    print(json.dumps(r, ensure_ascii=False))
