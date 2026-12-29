# Paper Director · 纸片导演

一个面向 Codex / AI Agent 的开源视频制作 Skill，将真实口播拆解成有信息层级的纸片动态图解，而不是机械地给画面叠字幕。

> 从口播到逐镜时间线，再到真正可播放的 MP4。

## 能做什么

- 根据口播内容编排镜头、保留原声、设置人物全屏 / 画中画 / 纯图解。
- 内置标题、印章、对比、流程、清单、推近、纸片入场及分步反馈。
- 使用 JSON 描述时间轴，支持横屏与竖屏、字幕、动态人物裁剪、短音效。
- 使用 Python、Playwright Canvas 和 FFmpeg 实际渲染 MP4，并通过预览检查画面与音画同步。

它是一套可扩展的工作流和渲染工具，不是视频生成模型。Agent 仍须理解实际视频和文案、自行制定分镜；内置合成器不负责自动识别语音或生成事实。

## 安装

需要 Python 3.9+、中文字体、Chromium 或 Chrome/Edge。建议先克隆仓库，再复制 Skill 文件夹至 Codex 的 Skills 目录。macOS / Linux：

```bash
mkdir -p ~/.codex/skills
cp -R paper-director ~/.codex/skills/
cd ~/.codex/skills/paper-director
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python -B scripts/test_install.py
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.codex/skills" | Out-Null
Copy-Item -Recurse paper-director "$HOME/.codex/skills"
Set-Location "$HOME/.codex/skills/paper-director"
py -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m playwright install chromium
.venv/Scripts/python.exe -B scripts/test_install.py
```

在 Codex 新对话中调用 `$paper-director`，提供你拥有使用权的口播原片、文案和可选实拍素材。请它检查实拍、规划逐镜时间线、先输出小样，再检查并正式渲染。无需复制任何现有视频项目。

## 手动执行

在 Skill 根目录下：

```bash
python -B scripts/compose.py rough.mp4 timeline.json preview.mp4 --width 432
python -B scripts/compose.py rough.mp4 timeline.json final.mp4
```

完整字段见 [执行说明](paper-director/scripts/usage.md)；[4 秒示例时间线](paper-director/examples/study.json) 使用完全虚构的学习流程。自检会创建临时合成素材，不含客户视频、真人资料或第三方音乐。

## 文件结构

- `paper-director/SKILL.md`：Agent 创作与验收工作流
- `paper-director/scripts/compose.py`：合成与编码
- `paper-director/scripts/motion.js`、`stage.js`：画布绘制与动画
- `paper-director/scripts/cues.py`：分镜校验及音效合成
- `paper-director/assets/`：原创程序化短音效（可通过 generate_sfx.py 重建）
- `paper-director/examples/`：示例 JSON
- `paper-director/scripts/test_install.py`：独立端到端自检

## License

MIT. Source code, documentation and procedural effects included here are provided under MIT; third-party dependencies retain their respective licenses. No private project media is included.

---

Paper Director is a reusable agent skill for paper-cut motion graphics and educational talking-head editing. It combines semantic shot planning with deterministic Canvas rendering and FFmpeg export. The agent analyzes each new source video and writes a project-specific timeline; the renderer implements it. It does not reconstruct existing videos or guarantee automatic editing quality.
