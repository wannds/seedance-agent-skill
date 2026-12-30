# Rcola 视频生成 Skill

用一个 Agent Skill 调用 Rcola 的 Seedance、HappyWan、MiniMax H3、可灵、Muse 和万相视频服务。支持本地素材上传、费用预估、异步查询、续查和 MP4 下载。具体可用型号取决于你的 Rcola 密钥分组。

[下载 Skill 安装包](https://github.com/wannds/seedance-agent-skill/raw/refs/heads/rcola-video-generation/downloads/Rcola-Video-Skill.zip) · [模型、价格与调用示例](references/guide.md) · [网页版指南](https://github.com/wannds/seedance-agent-skill/raw/refs/heads/rcola-video-generation/downloads/Rcola-Video-Guide.html)

## 安装

需要 Python 3.10 或以上版本，无需额外安装 Python 库。下载并解压安装包，将包含 `SKILL.md` 的 `rcola-video-generation` 目录放到 Agent 的 skills 目录，重新加载客户端。Codex 用户也可以直接安装：

```powershell
git clone --single-branch --branch rcola-video-generation https://github.com/wannds/seedance-agent-skill.git "$HOME/.codex/skills/rcola-video-generation"
```

如果已经使用 Git 安装，在仓库中执行 `git pull --ff-only` 更新即可。手动安装的用户先保留本机 `.env` 和自己的改动，再更新文件。

在 Agent 的运行环境设置 `RCOLA_API_KEY`，或在 Skill 根目录新建 `.env`，仅在自己电脑上配置 `RCOLA_API_KEY=你的站点密钥`。使用 [Rcola](https://rcolaapi.top) 签发的密钥，不要把密钥贴到聊天、Issue 或提交记录中。

## 先预览，再提交

在 Skill 根目录运行。第一条命令不联网、不上传、不创建任务；第二条仅查询当前密钥可用的型号。

```powershell
python scripts/video.py generate --model seedance2.6-flash-A --prompt "日出时的湖面，镜头缓慢推进" --seconds 8 --ratio 9:16 --dry-run
python scripts/video.py models
```

也可以直接告诉 Agent：

> 用 Rcola 视频 Skill，参考我提供的照片，用万相 3.0 生成 10 秒 720p 横屏视频。先告诉我预估费用，等我确认后只提交一次，完成后下载 MP4。

- 去掉 `--dry-run` 会实际提交并可能扣费。可灵和 Muse 处于试用适配阶段，实际提交还需要 `--experimental`。未对全部型号进行付费实测。
- 默认等待 60 分钟。等待超时不代表任务失败。用 `python scripts/video.py resume 文件名.task.json` 继续原任务，避免重复扣费。
- 如果提交超时且没有拿到任务 ID，先查站点任务历史。下载失败时仅执行 `download`，不要再次生成。
- Skill 只连接 `https://api.rcolaapi.top`。本地参考素材只会在实际生成时上传。分享成片请发送 MP4，不要分享密钥或私有素材地址。
