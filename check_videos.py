# -*- coding: utf-8 -*-
"""
短视频上线前批量自动化质检工具（开源精简版）
零第三方 Python 依赖（仅调用系统 ffprobe），一键批量核查分辨率、帧率、码率、音轨缺失与音画时长偏差
输出 Excel 可双击打开不乱码的 UTF-8 质检红黑榜 video_qa_report.csv
作者：瑞凯AI商业实战室 (https://ifdian.net/a/ruikaiai)
协议：MIT License
"""
import csv
import json
import os
import shutil
import subprocess
import sys

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
TARGET_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
OUTPUT_CSV = os.path.join(TARGET_DIR, "video_qa_report.csv")


def probe_video(filepath):
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", filepath
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if res.returncode != 0 or not res.stdout.strip():
        return None
    return json.loads(res.stdout)


def parse_fps(rate_str):
    if not rate_str or "/" not in rate_str:
        return 0.0
    num, den = rate_str.split("/", 1)
    try:
        return round(float(num) / float(den), 2) if float(den) else 0.0
    except ValueError:
        return 0.0


def inspect_file(filepath):
    data = probe_video(filepath)
    if not data:
        return [os.path.basename(filepath), "解析失败", "-", "-", "-", "-", "-", "不通过(文件损坏或无法读取)"]

    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})

    if not v_stream:
        return [os.path.basename(filepath), "无视频轨", "-", "-", "-", "-", "-", "不通过(缺少视频流)"]

    w, h = int(v_stream.get("width", 0)), int(v_stream.get("height", 0))
    fps = parse_fps(v_stream.get("r_frame_rate", "0/1"))
    v_dur = float(v_stream.get("duration") or fmt.get("duration") or 0)
    a_dur = float(a_stream.get("duration") or 0) if a_stream else 0.0
    bitrate_kbps = round(float(fmt.get("bit_rate", 0)) / 1000, 1) if fmt.get("bit_rate") else 0.0
    av_diff = round(abs(v_dur - a_dur), 3) if a_stream and a_dur > 0 else -1.0

    issues = []
    if min(w, h) < 720:
        issues.append("分辨率低于720p")
    if fps < 23.9:
        issues.append(f"帧率偏低({fps}fps)")
    if not a_stream:
        issues.append("缺少音轨(静音风险)")
    elif av_diff > 0.3:
        issues.append(f"音画时长偏差({av_diff}s)")
    if bitrate_kbps and bitrate_kbps < 800:
        issues.append("码率偏低(画质可能发糊)")

    status = "通过" if not issues else "需返修: " + " / ".join(issues)
    orient = "竖屏" if h > w else ("横屏" if w > h else "方屏")
    return [
        os.path.basename(filepath),
        f"{w}x{h} ({orient})",
        fps,
        f"{bitrate_kbps} kbps",
        f"{v_dur:.2f}s",
        "有" if a_stream else "无",
        f"{av_diff}s" if av_diff >= 0 else "-",
        status,
    ]


def main():
    if not shutil.which("ffprobe"):
        print("[提示] 未检测到 ffprobe，请先安装 FFmpeg 并将其 bin 目录加入系统环境变量 PATH。")
        sys.exit(1)

    files = [
        os.path.join(TARGET_DIR, f) for f in sorted(os.listdir(TARGET_DIR))
        if os.path.splitext(f)[1].lower() in VIDEO_EXTS
    ]
    if not files:
        print(f"[提示] 目录 {TARGET_DIR} 下未找到视频文件（支持：{', '.join(sorted(VIDEO_EXTS))}）。")
        return

    rows = [["文件名", "分辨率与画幅", "帧率(FPS)", "总码率", "视频时长", "音轨", "音画时长差", "质检结论"]]
    for fp in files:
        rows.append(inspect_file(fp))

    with open(OUTPUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)

    print(f"质检完成！共检查 {len(files)} 条视频，报告已导出至：{OUTPUT_CSV}")


if __name__ == "__main__":
    main()
