# 进度：ai-era-ci 落到主 DSH 执行端

最近更新：2026-12-23 02:05 ｜ 现状：①②③④ 文件已落地，正在实测数字

## 目标
把 https://github.com/jiangan-code/ai-era-ci 的「四时候 CI」方法，
① 作为 Agent Skill 装进主 DSH；② 在本仓真跑起来：提交前 lint、PR 只跑相关测试、合主干全量、上线开关。

## 已完成
- [x] 通读 README.md（70 行）/ SKILL.md（872 行），提炼四时候 + 攒批 + 验证要求
- [x] Skill 安装：C:\Users\Administrator\.dsh\skills\ai-era-ci\（SKILL.md 原文 + README + assets），
      本会话技能目录已实时出现 ai-era-ci，确认被主 DSH 识别
- [x] 把仓库从「只有模板文档」升级为可运行的 Python 包 aiera_ci：
      related.py（选相关测试）、flags.py（特性开关/按比例放量）、scripts/related_tests.py（命令行入口）
- [x] 自带测试 14 个（含 3 个 slow 标记），pytest 全绿 1.33s
- [x] ① .pre-commit-config.yaml（ruff-check + ruff-format）
- [x] ② .github/workflows/pr-fast.yml（fetch-depth: 0、timeout-minutes: 5、只跑相关测试）
- [x] ③ .github/workflows/merge-full.yml（push main 跑全量含慢测试）
- [x] ④ aiera_ci/flags.py（sha256 分桶，默认 5%）

## 未完成 / 下一步
- [ ] ① 实测：故意写乱格式提交，应被拦下并自动改好
- [ ] ② 实测：只改 aiera_ci/flags.py，记录「跑几个/共几个/耗时 vs 全量」
- [ ] ③ 实测：全量（含 slow）真实耗时
- [ ] ④ 实测：1000 个用户里多少人打开（期望 50 上下）
- [ ] 交付说明：改哪些文件、真实数字、30 秒面试版、简历一句
- [ ] 复制仓库到用户 GitHub（liangkuaibetter）

## 关键路径
- 仓库：E:\工作台\七、中枢执行\ai-era-ci（origin=jiangan-code/ai-era-ci，只读用途，不 push 回去）
- 解释器：.venv（Python 3.12.14，ruff 0.17.8 / pytest 9.2.0 / pre-commit 4.7.0）
- 技能目录：C:\Users\Administrator\.dsh\skills\ai-era-ci

## 遗留问题
- 中枢试 fork 得 403；改用「新建仓库 + push」路线，待验 token 是否有 repo 创建权限
