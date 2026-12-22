# ai-era-ci：把 CI 改成跟得上 AI 写代码的速度

AI 一天能开几十、上百个 PR。每个 PR 都把全部测试跑一遍，CI 就排长队、烧额度。

这是一份 **Agent Skill**：交给你项目里的 AI，它会把检查拆成四个时候；PR 多到排队时，再帮你「攒批」。全程边做边用大白话讲，最后给你一段面试 30 秒版。

![有什么用：以前每个 PR 都全跑、排长队；装上以后只跑相关的测试](assets/what-it-does.svg)

| | 什么时候 | 查什么 | 要多快 |
|---|---|---|---|
| ① | 每次 commit 之前 | 格式、lint | 几秒，本地 |
| ② | 开 PR 时 | 只跑和改动相关的测试 | 限时 5 分钟（建议值） |
| ③ | 合进主分支后 | 全部测试，包括慢的 | 可以慢 |
| ④ | 上线后 | 特性开关先开给 5% 的用户（建议值） | 没问题再放大 |
| 攒批 | PR 多到排队时（可选） | 几个分支攒成一个 PR，只跑一趟重检查 | 一批一趟 |

**底线：只有全绿的版本才能发给用户。**

## 安装（选一种）

**Claude Code，在项目根目录执行：**

```bash
mkdir -p .claude/skills/ai-era-ci && curl -fsSL https://raw.githubusercontent.com/jiangan-code/ai-era-ci/main/SKILL.md -o .claude/skills/ai-era-ci/SKILL.md
```

想让所有项目都能用，就装到个人目录：

```bash
git clone https://github.com/jiangan-code/ai-era-ci ~/.claude/skills/ai-era-ci
```

**Cursor、Codex、ChatGPT 等其他 AI：** 打开 [SKILL.md](SKILL.md)，复制全文发给它。

装好以后，对 AI 说：

> 帮我把 CI 拆成 4 个时候

## 它会做什么

![怎么工作：你说一句，它看项目、装 ①②、亲手验证、先问你、交付说明](assets/how-it-works.svg)

1. **先看你的项目：** 用什么语言、测试框架；有没有 CI；测试要跑多久。
2. **装好 ① 和 ②，然后亲手验证：**
   - 故意写乱格式再提交，看会不会被拦下；
   - 只改一个文件，看是不是只跑了相关测试。
3. **③、④ 和攒批先问你再装。** 攒批之前会先问你三个问题，判断你到底需不需要。
4. **最后交给你：**
   - 改了哪些文件；
   - 真实的验证数字；
   - 面试 30 秒版；
   - 一句能写进简历的话。

它不会替你 push，也不会改仓库设置。已有 CI 每个 PR 都全跑的，它会拆开；测试一个都不丢，只是挪到合适的时候跑。

**支持：**
- **Python：** pre-commit + ruff + pytest；
- **JS/TS：** husky + lint-staged，Vitest 或 Jest；
- **Go：** 只有做法说明，没有现成脚本；
- 以 GitHub Actions 为主，GitLab 也能照着做。

## 想先看效果

示例仓库 [ai-ci-demo](https://github.com/jiangan-code/ai-ci-demo) 是一个小网店项目，四个时候和攒批都已经装好了：
- `git checkout ep1`：四个时候；
- `git checkout ep2`：攒批。


## 本仓已经把它自己跑起来了（2026-12-23 实测）

上面讲的是做法，下面是这份做法在本仓的落地：`aiera_ci/` 里是可运行的实现，
`.github/workflows/` 里是 ②③，`.pre-commit-config.yaml` 是 ①，`aiera_ci/flags.py` 是 ④。

```
python -m venv .venv && .venv\Scripts\activate
pip install -e ".[dev]"
pre-commit install              # ① 每次提交前自动查格式和 lint
python scripts/related_tests.py main --run   # ② 只跑和改动相关的测试
pytest                          # ③ 全部测试（含慢测试）
```

| 时候 | 怎么验的 | 真实结果 |
|---|---|---|
| ① | 故意把格式写乱再提交 | 第 1 次提交被拦下（ruff format 自动改好，exit 1），第 2 次通过 |
| ② | 只改 `aiera_ci/flags.py` | 只选中 1 个测试文件、5 个测试（快测试共 11 个、全部共 14 个） |
| ③ | 合主干后全量 | 14 passed，1.43s |
| ④ | 1000 个用户试开关 | 44 人打开（4.4%，设定 5%），同一用户每次结果一致 |

推到 GitHub 后两条 workflow 都真跑过：PR 快检查 11 秒、合主干全量 14 秒（大部分时间花在装依赖上）。

更多细节见 [dsh/_交付说明.md](dsh/_交付说明.md)。

## License

MIT
