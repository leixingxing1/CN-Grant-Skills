#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基金申请书年度研究计划甘特图生成器

用法：
  python gantt.py plan.json -o gantt.png
  python gantt.py plan.csv  -o gantt.svg --title 年度研究计划
  python gantt.py plan.json -o gantt.pdf --font /path/to/NotoSansCJKsc-Regular.otf
  python gantt.py plan.json -o gantt.png --palette okabe-ito      # 色盲友好配色
  python gantt.py plan.json -o gantt.png --palette gray --hatch   # 灰度打印

输入格式（JSON，示例见 examples/plan.json）：
  {"title": "年度研究计划",
   "tasks": [
     {"group": "研究内容一", "name": "平台搭建", "start": "2027-01", "end": "2027-06"},
     {"group": "里程碑", "name": "中期检查", "start": "2028-12", "milestone": true}
   ]}
CSV 列名：group,name,start,end,milestone（milestone 填 1/true/是 表示里程碑）
日期写成 YYYY-MM 或 YYYY-MM-DD；结束月份包含在内。

依赖：matplotlib（pip install matplotlib）。安装了 PyYAML 时也可读取 .yaml。
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
except ImportError:
    sys.exit("需要先安装 matplotlib：pip install matplotlib")

PALETTES = {
    "default": ["#2563eb", "#0d9488", "#7c3aed", "#d97706", "#db2777", "#64748b"],
    "okabe-ito": ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"],
    "gray": ["#1f2937", "#4b5563", "#6b7280", "#9ca3af", "#374151", "#d1d5db"],
}
MILESTONE_COLORS = {"default": "#b91c1c", "okabe-ito": "#D55E00", "gray": "#111827"}
HATCHES = ["", "//", "..", "xx", "\\\\", "--"]
CJK_CANDIDATES = [
    "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Source Han Sans CN",
    "PingFang SC", "Microsoft YaHei", "SimHei", "Heiti SC", "STHeiti",
    "WenQuanYi Micro Hei", "WenQuanYi Zen Hei", "Sarasa Gothic SC",
    "Noto Sans CJK JP", "Noto Sans CJK TC", "Noto Sans CJK KR",
]


def setup_font(font_path: str | None) -> str | None:
    """返回使用的中文字体名；找不到时返回 None 并给出提示。"""
    if font_path:
        font_manager.fontManager.addfont(font_path)
        name = font_manager.FontProperties(fname=font_path).get_name()
        plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
        plt.rcParams["axes.unicode_minus"] = False
        return name
    available = {f.name for f in font_manager.fontManager.ttflist}
    for cand in CJK_CANDIDATES:
        if cand in available:
            plt.rcParams["font.sans-serif"] = [cand] + plt.rcParams["font.sans-serif"]
            plt.rcParams["axes.unicode_minus"] = False
            return cand
    print("提示：未找到中文字体，中文可能显示为方框。请安装 Noto Sans CJK，"
          "或用 --font 指定字体文件路径。", file=sys.stderr)
    return None


def parse_month(value: str) -> tuple[int, int]:
    parts = str(value).strip().replace("/", "-").replace(".", "-").split("-")
    if len(parts) < 2:
        raise ValueError(f"日期格式应为 YYYY-MM：{value}")
    year, month = int(parts[0]), int(parts[1])
    if not 1 <= month <= 12:
        raise ValueError(f"月份不合法：{value}")
    return year, month


def truthy(value) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y", "是", "√"}


def load(path: Path) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
    elif suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError:
            sys.exit("读取 YAML 需要 PyYAML：pip install pyyaml；或改用 JSON/CSV。")
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    elif suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        data = {"tasks": [
            {"group": r.get("group", ""), "name": r.get("name", ""),
             "start": r.get("start", ""), "end": r.get("end") or r.get("start", ""),
             "milestone": truthy(r.get("milestone", ""))}
            for r in rows if r.get("name")]}
    else:
        sys.exit("只支持 .json / .csv / .yaml 输入")
    if isinstance(data, list):
        data = {"tasks": data}
    if not data.get("tasks"):
        sys.exit("输入中没有 tasks")
    return data


def build(data: dict, out: Path, title: str | None, dpi: int, width: float,
          palette: str = "default", hatch: bool = False) -> None:
    tasks = data["tasks"]
    starts = [parse_month(t["start"]) for t in tasks]
    ends = [parse_month(t.get("end") or t["start"]) for t in tasks]
    y0, m0 = min(starts)
    y1, m1 = max(ends)

    def idx(ym: tuple[int, int]) -> int:
        return (ym[0] - y0) * 12 + (ym[1] - m0)

    total = idx((y1, m1)) + 1

    groups: list[str] = []
    for t in tasks:
        g = t.get("group", "") or "其他"
        if g not in groups and not t.get("milestone"):
            groups.append(g)
    colors = PALETTES[palette]
    color_of = {g: colors[i % len(colors)] for i, g in enumerate(groups)}
    hatch_of = {g: (HATCHES[i % len(HATCHES)] if hatch else "") for i, g in enumerate(groups)}
    ms_color = MILESTONE_COLORS.get(palette, "#b91c1c")

    n = len(tasks)
    fig_h = max(2.6, 0.42 * n + 1.5)
    fig, ax = plt.subplots(figsize=(width, fig_h))

    for row, (t, s, e) in enumerate(zip(tasks, starts, ends)):
        if t.get("milestone"):
            ax.scatter(idx(s) + 0.5, row, marker="D", s=70, color=ms_color, zorder=3)
        else:
            g = t.get("group", "") or "其他"
            ax.barh(row, idx(e) - idx(s) + 1, left=idx(s), height=0.55,
                    color=color_of[g], alpha=0.9, edgecolor="white", linewidth=0.8, zorder=2,
                    hatch=hatch_of[g])

    ax.set_yticks(range(n))
    ax.set_yticklabels([t["name"] for t in tasks], fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, total)

    # 年份刻度与季度网格
    year_ticks, year_labels = [], []
    for k in range(total + 1):
        y = y0 + (m0 - 1 + k) // 12
        m = (m0 - 1 + k) % 12 + 1
        if (m == 1 or k == 0) and k < total:
            year_ticks.append(k)
            year_labels.append(f"{y}年")
        if m in (1, 4, 7, 10):
            ax.axvline(k, color="#cbd5e1" if m != 1 else "#64748b",
                       linewidth=0.6 if m != 1 else 1.0, zorder=1)
    ax.set_xticks(year_ticks)
    ax.set_xticklabels(year_labels, fontsize=10, ha="left")
    ax.tick_params(axis="x", length=0, pad=6)
    ax.xaxis.tick_top()
    for side in ("right", "bottom", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["top"].set_color("#94a3b8")

    handles = [Patch(facecolor=color_of[g], edgecolor="white", hatch=hatch_of[g], label=g) for g in groups]
    if any(t.get("milestone") for t in tasks):
        handles.append(Line2D([0], [0], marker="D", color="w", markerfacecolor=ms_color,
                              markersize=8, label="里程碑"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.02),
              ncol=min(len(handles), 5), frameon=False, fontsize=9)

    final_title = title or data.get("title")
    if final_title:
        ax.set_title(final_title, fontsize=13, pad=24, loc="left")
    fig.tight_layout()
    fig.savefig(out, dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description="基金申请书甘特图生成器")
    ap.add_argument("input", help="计划文件（.json/.csv/.yaml）")
    ap.add_argument("-o", "--output", default="gantt.png", help="输出文件（.png/.svg/.pdf）")
    ap.add_argument("--title", help="图标题（默认读取输入中的 title）")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--width", type=float, default=10.0, help="图宽（英寸）")
    ap.add_argument("--font", help="中文字体文件路径（自动查找失败时使用）")
    ap.add_argument("--palette", choices=sorted(PALETTES), default="default",
                    help="配色：default、okabe-ito（色盲友好）、gray（灰度打印）")
    ap.add_argument("--hatch", action="store_true", help="为各组加填充纹理，便于黑白打印区分")
    args = ap.parse_args()

    used = setup_font(args.font)
    data = load(Path(args.input))
    out = Path(args.output)
    build(data, out, args.title, args.dpi, args.width, args.palette, args.hatch)
    print(f"已生成：{out}" + (f"（字体：{used}）" if used else ""))


if __name__ == "__main__":
    main()
