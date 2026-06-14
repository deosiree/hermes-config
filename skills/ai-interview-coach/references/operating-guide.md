# 操作指南

## 只读文件

以下文件**绝不修改**：
- `01-AI万能表达框架-实战面经.md` —— 题库文件
- `02-录音练习指引.md` —— 练习指引

## 质量门禁

每日学习完成后检查：
- [ ] 已更新打卡表
- [ ] 已追加学习记录到周产出模版
- [ ] 评分已给出且合理
- [ ] 今日学习引导已输出
- [ ] 连续跳过≥3天已提醒

## 更新约束

- 打卡表：幂等插入，同一天不重复添加
- 周产出模版：只追加不篡改
- 学习记录：追加在 `## 📝 学习笔记区` 下

## cron 自动提醒

本 skill 支持 cron 每日提醒（默认 21:00），检查当天是否已有打卡记录：
- 有记录 → 不提醒
- 无记录 → 推送 "今天的面试学习还没开始哦，快去练习吧！"

Cron 配置位置：`crontab -e`，查找 `ai-interview-coach` 相关行


## cron 自动提醒设置

本 skill 支持每日定时提醒（默认 21:00）。

### 安装方式

```bash
# 1. 安装 cron（如未安装）
sudo apt-get install cron

# 2. 启动 cron 服务
sudo service cron start

# 3. 编辑 crontab
crontab -e

# 4. 添加以下行（每晚9点提醒）
0 21 * * * cd /home/hy/.hermes && python3 -c "import os,datetime;path='/mnt/c/Documents/Repertory/Hermes-Obsidian/AI面试/01-学习计划.md';today=datetime.date.today().strftime('%m/%d');with open(path) as f: content=f.read();found='| '+today.lstrip('0')+' |' in content;print('今日已学习' if found else '提醒：今天的面试学习还没开始哦，快去练习吧！')
"" 2>/dev/null || echo '提醒：今天的面试学习还没开始哦，快去练习吧！'

# 5. 确认生效
crontab -l | grep ai-interview-coach
```

### 解除方式

```bash
crontab -e   # 删除或注释 ai-interview-coach 相关行
```


### 提醒脚本位置

提醒脚本已创建在 提醒：今天的面试学习还没开始哦，快去练习吧！ 💪
Crontab 模板：

手动安装：

