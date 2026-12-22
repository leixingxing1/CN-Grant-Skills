#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
申请准备倒排时间表

用法：
  python timeline.py --deadline 2027-03-10                  # 依托单位内部截止日
  python timeline.py --deadline 2027-03-10 --fund 青B       # 青B、重点、联合基金会加入答辩准备
输出 Markdown 表格。仅依赖 Python 3.8+ 标准库。截止日期以当年通告和依托单位通知为准。
"""
from __future__ import annotations

import argparse
from datetime import date, timedelta

WEEK = "一二三四五六日"
STEPS = [
    (45, "核对资格、限项与人才互斥（quota_check.py）；下载当年最新模板和填报说明；确定申请代码和研究属性"),
    (30, "完成科学问题工作表和全文初稿；联系合作单位；启动伦理审查等材料准备"),
    (21, "模拟函评，按优先级修改；邀请同行预审"),
    (14, "完成预算（预算制项目）、代表作与简历、主要参与者信息；参考文献按 GB/T 7714—2025 整理"),
    (7, "去模板腔、文献核验、AI使用说明、诚信自查、形式审查"),
    (3, "在系统中生成PDF，逐页检查版式、图片、页数和水印；签署承诺"),
    (0, "提交依托单位审核，预留修改时间"),
]
DEFENSE = (10, "准备会评答辩材料：主线、关键图和问答（见 cn-grant-reviewer 的 defense-prep.md）")


def main() -> None:
    ap = argparse.ArgumentParser(description="申请准备倒排时间表")
    ap.add_argument("--deadline", required=True, help="依托单位内部截止日，YYYY-MM-DD")
    ap.add_argument("--fund", default="", help="资助类别，如 青C、青B、面上、重点、联合基金")
    args = ap.parse_args()
    end = date.fromisoformat(args.deadline)
    steps = list(STEPS)
    if args.fund in {"青B", "青A", "重点", "联合基金"}:
        steps.append(DEFENSE)
    steps.sort(key=lambda s: -s[0])
    today = date.today()
    title = f"（{args.fund}）" if args.fund else ""
    print(f"# 倒排时间表{title}\n\n依托单位截止日：{end}（星期{WEEK[end.weekday()]}）\n")
    print("| 时间 | 日期 | 任务 |\n|---|---|---|")
    for days, task in steps:
        d = end - timedelta(days=days)
        flag = "（已过，请尽快补上）" if d < today else ""
        label = f"T−{days}天" if days else "截止日"
        print(f"| {label} | {d}（周{WEEK[d.weekday()]}）{flag} | {task} |")
    print("\n说明：依托单位内部截止日通常早于官方截止日，请以两者中较早的为准。")


if __name__ == "__main__":
    main()
