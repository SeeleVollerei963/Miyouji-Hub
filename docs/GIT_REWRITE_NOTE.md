# 历史重写后的 Git 使用约定（2026-12-10 01:36）

远端 `main` 与全部 tag 已在 2026-12-10 完成 `filter-branch` 重写并强推。
**任何持有重写前 HEAD 的会话/终端，都不要直接 `git push`，更不要 `--force` 推送旧历史**，
否则会把旧历史推回去，重写白做。

## 旧 clone / 旧 HEAD 必须先同步

```bash
git fetch --all --tags --force        # tag 也已重写，必须 --force 覆盖本地旧 tag
git stash push -u -m "pre-reset"      # 如有未提交改动（否则 reset --hard 会丢弃）
git reset --hard origin/main
```

确认无误后再继续工作：

```bash
git rev-parse --short HEAD origin/main   # 两者应相同
git log --oneline -3
```

## 本地保险已装

`.git/hooks/pre-push`（未纳入版本库，只在本机 clone 生效）会拒绝：

- 非快进的分支推送（旧历史强推 main）；
- 覆盖已存在、且对象不同的 tag。

被拒绝时的提示会告诉你先 `fetch` + `reset --hard origin/main`、`fetch --tags --force`。
确实需要覆盖时（例如再改写一次历史）用：`GIT_ALLOW_REWRITE_PUSH=1 git push ...`。

## 校验记录（2026-12-10 01:40）

- `HEAD` = `origin/main` = `a1a497b`；单 worktree，无其他 checkout。
- 本地 30 个 tag 与远端逐一比对：0 处不一致。
- hook 自测：快进推送放行、旧提交推 `main` 拒绝、tag 覆盖拒绝。
