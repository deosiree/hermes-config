#!/usr/bin/env python3
"""
Read 01-学习计划.md tracker table, output current progress.
Usage: python3 read-progress.py <plan.md>
Output JSON: {currentWeek, currentDay, lastRecordDate, skipCount, ...}
"""

import re
import sys
import json

def parse_plan_tracker(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    tracker_start = None
    tracker_end = None
    for i, line in enumerate(lines):
        if line.find('✈️') > -1 and line.find('打卡表') > -1:
            tracker_start = i + 3
        if tracker_start and line.startswith('## ') and i > tracker_start:
            tracker_end = i
            break
    if tracker_end is None:
        tracker_end = len(lines)
    if tracker_start is None:
        return {'error': 'Tracker table not found'}
    table_rows = []
    for i in range(tracker_start, tracker_end):
        line = lines[i].strip()
        if line.startswith('|') and not line.startswith('|---'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) >= 5 and cells[0]:
                table_rows.append({
                    'date': cells[0], 'week': cells[1],
                    'framework': cells[2], 'question': cells[3],
                    'score': cells[4],
                    'note': cells[5] if len(cells) > 5 else ''
                })
    if not table_rows:
        return {'currentWeek': 1, 'currentDay': 1, 'lastRecordDate': '',
                'skipCount': 0, 'totalDaysCompleted': 0, 'progressPercent': 0}
    last = table_rows[-1]
    skip_count = sum(1 for r in table_rows[-7:]
                     if '跳过' in r.get('note','') or '休息' in r.get('note',''))
    total = len(table_rows)
    progress = round(total / 42 * 100, 1)
    return {
        'currentWeek': int(last['week']) if last['week'].isdigit() else 1,
        'currentDay': total % 7 + 1,
        'lastRecordDate': last['date'],
        'skipCount': skip_count,
        'totalDaysCompleted': total,
        'progressPercent': progress
    }

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: read-progress.py <plan.md>')
        sys.exit(1)
    result = parse_plan_tracker(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
