#!/usr/bin/env python3
"""Insert a row into 01-学习计划.md tracker table. Idempotent."""
import sys, json, argparse

def update_tracker(filepath, date, week, framework, question, score, note):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    if '| ' + date + ' |' in content:
        return {'status': 'skipped', 'message': date + ' already exists'}
    lines = content.split('
')
    insert_pos = None
    for i in range(len(lines)-1, -1, -1):
        if lines[i].strip().startswith('|') and not lines[i].strip().startswith('|---'):
            insert_pos = i + 1
            break
    if insert_pos:
        new_row = '| ' + date + ' | ' + week + ' | ' + framework + ' | ' + question + ' | ' + score + ' | ' + note + ' |'
        lines.insert(insert_pos, new_row)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('
'.join(lines))
        return {'status': 'inserted', 'message': 'Row inserted for ' + date}
    return {'status': 'error', 'message': 'Cannot find insert position'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('filepath')
    parser.add_argument('--date', required=True)
    parser.add_argument('--week', required=True)
    parser.add_argument('--framework', default='')
    parser.add_argument('--question', default='')
    parser.add_argument('--score', default='')
    parser.add_argument('--note', default='')
    args = parser.parse_args()
    r = update_tracker(args.filepath, args.date, args.week, args.framework, args.question, args.score, args.note)
    print(json.dumps(r, ensure_ascii=False))
