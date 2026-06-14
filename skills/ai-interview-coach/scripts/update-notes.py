#!/usr/bin/env python3
"""Append today's learning record to weekly output template."""
import sys, json, argparse

def append_note(filepath, day, date, questions_json, learning_content):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    questions = json.loads(questions_json)
    marker = '📝 学习笔记区'
    if marker not in content:
        return {'status': 'error', 'message': 'Notes section not found'}
    block = '
'
    block += '### Day ' + str(day) + ': 学习记录
'
    block += '
'
    block += '**学习时间**：' + str(date) + '
'
    block += '**产出状态**：✅
'
    block += '
'
    block += '**模拟考试**：
'
    for q in questions:
        block += '- Q' + str(q['id']) + '：' + q.get('title', '') + '
'
        block += '- 用户回答摘要：' + q.get('answer', '') + '
'
        block += '- 评分：' + str(q.get('score', '')) + '/5
'
        block += '- 改进建议：' + q.get('suggestion', '') + '
'
    if learning_content:
        block += '
'
        block += '**今日学习内容**：' + learning_content + '
'
    block += '
'
    marker_pos = content.find(marker)
    rest = content[marker_pos + len(marker):]
    next_h = rest.find('
## ')
    insert_pos = len(content) if next_h == -1 else marker_pos + len(marker) + next_h
    new_content = content[:insert_pos] + block + content[insert_pos:]
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    return {'status': 'appended', 'message': 'Note appended for Day ' + str(day)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('filepath')
    parser.add_argument('--day', required=True)
    parser.add_argument('--date', required=True)
    parser.add_argument('--questions', required=True)
    parser.add_argument('--learning-content', default='')
    args = parser.parse_args()
    r = append_note(args.filepath, args.day, args.date, args.questions, args.learning_content)
    print(json.dumps(r, ensure_ascii=False))
