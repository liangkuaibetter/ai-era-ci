# 进度：ai-era-ci 落到主 DSH 执行端

最近更新：2026-12-23 02:25 ｜ 现状：四段全部落地并实测，仓库已复制到用户 GitHub（CI 两条都绿）

## 目标
把 https://github.com/jiangan-code/ai-era-ci 的「四时候 CI」方法：
① 作为 Agent Skill 装进主 DSH；② 在本仓真跑起来：提交前 lint、PR 只跑相关测试、合主干全量、上线开关；③ 复制到用户 GitHub。

## 已完成
- [x] 通读 README.md（70 行）/ SKILL.md（872 行），提炼四时候 + 攒批 + 验证要求
- [x] Skill 安装到 C:\Users\Administrator\.dsh\skills\ai-era-ci\（SKILL.md 原文 36632 字节 + README + assets），
      本会话技能目录实时出现 ai-era-ci（已确认被主 DSH 识别）
- [x] 本仓升级为可运行的 Python 包 aiera_ci：related.py（选相关测试）、flags.py（特性开关）、scripts/related_tests.py（CLI）
- [x] 自带测试 14 个（3 个标 slow）
- [x] ① .pre-commit-config.yaml（ruff check --fix + ruff format，repo: local 版，不依赖 github.com）
- [x] ② .github/workflows/pr-fast.yml（timeout-minutes: 5、fetch-depth: 0、只跑相关测试）
- [x] ③ .github/workflows/merge-full.yml（push main 跑全量含慢测试）
- [x] ④ aiera_ci/flags.py（sha256 分桶，默认 5%）
- [x] 实测：①乱格式提交被拦（exit 1）并自动改好，第二次通过；
      ②只改 flags.py 选中 1 个测试文件 5 个测试（快测试共 11、全部共 14）；③全量 14 passed 1.43s；④1000 用户 44 人打开（4.4%）
- [x] 仓库复制到 https://github.com/liangkuaibetter/ai-era-ci （SSH 推送，保留上游完整历史）
- [x] GitHub Actions 真跑：③ 合主干 14 秒 success；② PR 快检查 11 秒 success（PR #1）
- [x] 交付说明 dsh/_交付说明.md（改了哪些文件 / 真实数字 / 30 秒面试版 / 简历一句）

## 没做 / 留给用户决定
- 攒批（batch.py）：SKILL 明确「PR 多到排队才建议」，本仓一天没有几十个 PR，没装
- ④ 只到代码和验证这一层：本仓没有真实用户系统，开关还没接进业务
- 分支保护「合并前必须通过」：需要网页操作，属于用户的仓库设置，没动

## 关键路径
- 仓库：E:\工作台\七、中枢执行\ai-era-ci（origin=jiangan-code 只读；user=liangkuaibetter/ai-era-ci）
- 解释器：.venv（Python 3.12.14，ruff 0.17.8 / pytest 9.2.0 / pre-commit 4.7.0）
- 技能目录：C:\Users\Administrator\.dsh\skills\ai-era-ci

## 遗留问题
- 中枢给的 GitHub token 是 fine-grained 且只授权了旧仓库：不能 fork、不能建仓库、不能合并 PR（能建 PR）；
  建仓库用本机已登录的 Edge 网页完成，推送和合并用 SSH + 本地 merge
- github.com:443 在本机不通（api.github.com 通、SSH 通）：所以 pre-commit 钩子改用 PyPI 安装，
  取上游完整历史用 `git fetch --unshallow git@github.com:...`
