# 网球训练复盘 Skill

用原片里的正手和双反，从「我感觉哪里不对」走到「下一筐球怎么练，下一段录像怎么验」。

- 每个判断有原片时间和带原声的回放。
- 每次收束成最多两项练习，给出拍摄人、喂球人和目标区的位置。
- 交付可离线打开的 HTML 复盘和一到两支有现场原声的高光。

## 使用

把仓库整个文件夹命名为 `tennis-practice-skill`，放到 Cindy 可发现的 `~/.agents/skills/` 或项目的 `.agents/skills/`，然后在新任务中使用 `/tennis-practice-skill`。也可以直接把 [SKILL.md](SKILL.md) 指给能操作本地视频的 Agent。

例如：「复盘这个训练视频的正手与双反。看前踩、后撤、触球位置、肩线和随挥。给我一页离线 HTML、一段原声高光和下次的复拍办法。」

[示例 HTML](examples/index.html) 可下载后在浏览器中打开。数据为示意。[渲染用 JSON](examples/demo.json) 和 [HTML 与短片说明](references/delivery.md) 随仓库提供。Python 3 可离线生成报告。实拍处理可使用本机的 FFmpeg、姿态模型和球轨迹工具。

在仓库根目录重建示例，需 Python 3.9 或以上。

```sh
python3 scripts/render_report.py examples/demo.json examples/index.html
```

把实拍报告和素材生成在仓库外的工作目录。移动报告时保留媒体子目录。

## 方法来源

参考 [zakezhang/tennis-video-private-coach](https://github.com/zakezhang/tennis-video-private-coach) 的候选筛选、逐帧核对和跨次对照思路。报告版式参考花叔 Design 的设计方法及知识杂志的阅读层次。
