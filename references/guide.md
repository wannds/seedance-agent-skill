# Rcola 视频 API 与 Agent 接入指南

本版覆盖 13 个对外模型 ID。**安装一个 Skill 即可选用多个模型，但各自的密钥分组和权限仍然生效。** 可灵与 Muse 目前为试用适配；请求通过客户端检查不代表已验证真实出片。表中价格为分组倍率 1 时的估算，个人折扣及最终扣费以站点为准。

## 1. 安装与使用

解压后将完整的 `rcola-video-generation` 文件夹放到 Agent 的 skills 目录。例如 Codex 可放在用户目录下的 `.codex/skills/`，重新加载客户端。Python 3.10 及以上，无需安装第三方库。在运行 Agent 的环境设置 `RCOLA_API_KEY`，或者在 Skill 文件夹新建本机专用 `.env`，写 `RCOLA_API_KEY=你的站点密钥`。不要把 `.env` 发给别人。

在 Rcola 选择对应分组创建密钥。若密钥被限定模型，还需要勾选目标型号。切换分组后请重新运行 `models`。直接使用 HTTP 接口无需安装 Skill。

| 分组 | 型号 | 默认参数 | 可选规格 | 标准单价（美元额度） |
|---|---|---|---|---|
| seedance视频分组 | `seedance2.0-A` | 4 秒 480p | 4–15 秒；480p / 720p / 1080p | 0.36 / 0.60 / 1.10（视频参考 1.44） |
| seedance视频分组 | `seedance2.5-A` | 4 秒 480p | 4–30 秒；480p / 720p / 1080p / 4k | 0.42 / 0.78 / 1.20（视频 1.68）/ 2.91（视频 4.08） |
| seedance视频分组 | `seedance2.6-A` | 4 秒 720p | 4–30 秒；720p / 1080p / 4k | 普通 0.68 / 2.10 / 3.26；视频 0.84 / 2.64 / 4.08 |
| seedance视频分组 | `seedance2.6-flash-A` | 4 秒 720p | 4–30 秒；720p / 1080p | 普通 0.24 / 0.60；视频 0.30 / 0.75 |
| happywan | `happywan` | 4 秒 480p | 4–45 秒；480p / 720p / 1080p | 0.18 / 0.33 / 0.55 |
| happywan | `happywan-nv` | 4 秒 480p | 同上；不支持视频参考 | 0.09 / 0.27 / 0.41 |
| happywan | `happywan-fixed-nv` | 4 秒 480p | 同上；不支持视频参考 | **按条** 4.30 / 9.00 / 16.00 |
| minimaxh3 | `xysnai-minimax-h3` | 4 秒 480p | 4–15 秒；480p / 720p / 1080p / 2K / 4K | 0.08 / 0.12 / 0.22 / 0.28 / 0.35 |
| 万相视频 | `wan3.0` | 5 秒 720p | 5–30 秒；480p / 720p / 1080p | 0.45 / 0.80 / 1.60 |
| 可灵视频 | `kling4.5-A` | 5 秒 480p | 试用脚本仅 5 秒、16:9；480p / 1080p | 0.28 / 0.80 |
| Muse视频 | `muse-video-2.0-A` | 5 秒 720p | 试用脚本仅 5 秒、16:9 | 0.06 |
| Muse视频 | `muse-video-2.0-edit-A` | 需指定原片秒数 | 试用脚本 720p、16:9，需一段视频 | 0.06 |
| Muse视频 | `muse-video-2.0-extend-A` | 需指定新增秒数 | 试用脚本 720p、16:9，需一段视频 | 0.06 |

除固定按条版，预估费用为单价乘以指定秒数。试用脚本限制是保守的客户端策略，并非已实测的完整平台边界。Muse 编辑和延长设置了 1–30 秒的本地保护范围，服务端实际接受范围尚待确认。

## 2. 自然语言示例

> 用 Rcola 视频 Skill，使用 SD2.6 Flash，参考这张照片生成 8 秒、720p、9:16 的视频。镜头缓慢向前推进，保留原图色调。先告诉我估价，提交一次并下载 MP4。

> 用万相 3.0 参考本地照片和我提供的音频，生成 10 秒横屏视频，下载到当前文件夹。

> 继续查询我给出的任务 ID，完成后只下载原任务，不重新生成。

## 3. 命令行操作

以下命令在解压后的 Skill 根目录运行。`--dry-run` 只校验参数和估价，输出会隐藏提示词和素材地址。本地素材路径需真实存在。**去掉该参数才会产生真实上传和生成请求**。同一个需求不要重复提交。

```powershell
python scripts/video.py models
python scripts/video.py generate --model seedance2.6-flash-A --prompt '山谷清晨，镜头缓缓推进' --seconds 8 --ratio 9:16 --out valley.mp4 --dry-run
python scripts/video.py generate --model wan3.0 --prompt '跟随节奏轻轻转身' --seconds 10 --image ./photo.jpg --audio ./beat.mp3 --dry-run
python scripts/video.py generate --model happywan-fixed-nv --seconds 20 --resolution 1080p --prompt '晚霞映照街道' --dry-run
python scripts/video.py generate --model xysnai-minimax-h3 --seconds 6 --resolution 720p --ratio 9:16 --image ./photo.jpg --prompt '沿街向前移动' --dry-run
python scripts/video.py generate --model seedance2.5-A --mode extend --video ./original.mp4 --seconds 5 --resolution 720p --prompt '从片尾延长 5 秒' --dry-run
python scripts/video.py generate --model muse-video-2.0-edit-A --video ./original.mp4 --seconds 6 --prompt '把蓝色汽车改为红色' --dry-run
python scripts/video.py generate --model kling4.5-A --resolution 1080p --prompt '暮色中的高山' --dry-run
```

可灵和 Muse 未做真实付费验证，实提还需 `--experimental`。只提交不等待可加 `--submit-only`。生成后自动保存回执，例如 `valley.task.json`；它不含密钥、提示词或参考素材链接。等待上限默认 3600 秒，可用 `--timeout` 指定；轮询约每 8 秒一次。下载超时 300 秒，临时错误最多尝试 3 次。`resume` 默认在当前工作目录恢复原文件名，也可以指定 `--out`。

```powershell
python scripts/video.py status '原任务ID'
python scripts/video.py wait '原任务ID' --out recovered.mp4
python scripts/video.py resume ./valley.task.json --out valley-recovered.mp4
python scripts/video.py download '原任务ID' --out saved.mp4
```

## 4. HTTP 接口

根地址 `https://api.rcolaapi.top`。所有接口都使用 `Authorization: Bearer <Rcola API Key>`。服务端保管密钥。密钥不要写入浏览器前端或分享链接。

| 方法 | 路径 | 操作 |
|---|---|---|
| GET | `/v1/models` | 查询可用模型 |
| POST | `/v1/media/upload` | multipart 表单 `file` 上传一项素材，取响应的 `url` |
| POST | `/v1/videos` | JSON 创建任务，立即保存 `id` |
| GET | `/v1/videos/{id}` | 轮询 `queued`、`in_progress`、`completed`、`failed` |
| GET | `/v1/videos/{id}/content` | 完成后认证下载 MP4，不是匿名分享地址 |

### 万相图片和音频参考

`wan3.0` 使用整数秒，最多 10 张图和 5 段音频，不接受普通视频参考。`ratio` 与 `aspect_ratio`、`duration` 与 `seconds` 分别选一种即可。同一对参数同时传入时值必须一致。下例替换成自己的素材直链。

```json
{"model":"wan3.0","prompt":"参考画面进行稳定运镜","seconds":10,"resolution":"720p","aspect_ratio":"16:9","references":[{"type":"image","role":"reference_image","source":"https://media.example.org/scene.png"},{"type":"audio","role":"reference_audio","source":"https://media.example.org/sound.mp3"}]}
```

### Seedance 与 HappyWan

普通参考使用 `references`，每项为 `type`、`role: reference` 和 `source`。SD2.0 最多 9 图、3 视频、3 音频，合计 12；SD2.5 和 2.6 标准版最多 30/10/10；2.6 Flash 最多 10/5/5。HappyWan 最多 50/10/10，NV 两款不允许输入视频。CLI 可重复指定 `--image`、`--audio`、`--video`，每项可用本地文件或公网可读 HTTPS 直链。

```json
{"model":"seedance2.6-flash-A","prompt":"山谷日出","seconds":4,"resolution":"720p","aspect_ratio":"16:9"}
```

SD2.5、2.6 标准和 Flash 可使用 `task_mode: extend` 或 `edit`。只传一段视频，延长填新增秒数，编辑填原片秒数；不能混传图片、音频。示例为续拍 5 秒。

```json
{"model":"seedance2.5-A","prompt":"从片尾平稳续拍","task_mode":"extend","duration":5,"resolution":"720p","references":[{"type":"video","source":"https://media.example.org/original.mp4"}]}
```

### MiniMax H3

H3 用 `size`，不使用 `resolution`。脚本将三种常用分辨率转换为 `864x480`、`1376x768`、`1920x1088`，竖屏交换宽高；2K、4K 直接填 `2K`、`4K` 且不指定方向。脚本支持一张参考图。

```json
{"model":"xysnai-minimax-h3","prompt":"湖面晨光","seconds":6,"size":"768x1376","input_reference":"https://media.example.org/lake.jpg"}
```

### 可灵和 Muse（试用）

可灵只选择 480p 或 1080p。Muse 的编辑和延长通过独立模型 ID 选择，**不要传 Seedance 的 task_mode**。源视频使用 `references` 的 `video` 项。以下是网关插件接受的请求格式，实际出片能力仍需小额验证。

```json
{"model":"kling4.5-A","prompt":"暮色中的高山","seconds":5,"resolution":"480p","aspect_ratio":"16:9"}
```

```json
{"model":"muse-video-2.0-edit-A","prompt":"更换车身颜色","seconds":6,"resolution":"720p","references":[{"type":"video","role":"reference","source":"https://media.example.org/source.mp4"}]}
```

## 5. 常见问题

- 401 / 403：检查密钥是否启用以及任务归属。模型不可见时检查对应分组、密钥限制和额度。
- 素材错误：使用无需登录的 HTTPS 直链，签名有效期需要覆盖排队和读取。CLI 每个本地素材保守限制为 100 MiB，H3 图片为 20 MiB，实际以站点限制为准。
- 回执为 `preparing`：尚未调用生成接口。`submitting` 且没有 ID：结果不明确，先查任务历史，避免重复扣费。
- 超过 60 分钟时，服务端任务仍可能继续。用原 ID 恢复。下载失败仅重试下载，不重新生成。不要把 300 秒下载超时当作生成时长上限。
- 自建中转站需单独适配密钥、上传、异步任务 ID 映射和认证下载。本版 CLI 直连 Rcola；自建站不能把渠道密钥下发给终端用户。
