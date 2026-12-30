# Batch Short-Video Pre-Release QA Checker（短视频上线前批量自动化质检工具）

> **不会装 Python / FFmpeg？不想敲黑框命令？**
> 已打包好 **Windows 绿色免装可视化工具箱 v1.0**（合二为一：**批量视频质检 + 16:9 横屏转 9:16 竖屏高斯模糊**，内置 FFmpeg，解压双击 `.exe` 直接用）：
> **[👉 点此获取 Windows 双击即用免装版（¥9.9 买断）](https://ifdian.net/item/60662bf803f511f2883052540083324c)**

零第三方 Python 依赖（纯标准库 + 系统 `ffprobe`），帮短视频剪辑师、电商运营、MCN 与 AI 视频工具测试团队 **1 秒批量扫出成片技术隐患**，告别逐条肉眼翻看。

## 核心检测项
- **分辨率与横竖屏核查**：自动识别 `横屏 / 竖屏 / 方屏`，标记低于 720p 的低清素材；
- **帧率与码率体检**：自动抓出低于 `24fps` 卡顿风险或低于 `800 kbps` 的发糊压缩片；
- **音轨与音画同步预警**：一键揪出**无音轨静音废片**，并精确计算视频流与音频流时长偏差（超过 `0.3s` 即触发音画不同步预警）；
- **Excel 直出报告**：导出 UTF-8 带 BOM 的 `video_qa_report.csv`，Windows Excel 双击直接打开不乱码。

## 快速运行
```bash
# 检查当前目录下所有视频文件（支持 .mp4 / .mov / .mkv / .avi / .webm）
python check_videos.py

# 或指定任意成片文件夹路径
python check_videos.py "D:\exports\douyin_batch"
```
> 前置要求：本机安装 Python 3.8+ 与 FFmpeg（确保命令行可直接运行 `ffprobe`）。

## 更多商业实战工具与支持作者
如果你需要 **批量黑场/静音片段检测、自定义商业审片清单导出、多平台电商表格清洗脚本**，或者对 **1:1 保真 AI 商业产品大片工作流** 感兴趣，欢迎访问我的爱发电创作者主页交流与支持：

- **爱发电主页（瑞凯AI商业实战室）**：https://ifdian.net/a/ruikaiai
- **商业视觉与视频作品集**：https://ruikai-video-studio.pages.dev/?lang=zh
