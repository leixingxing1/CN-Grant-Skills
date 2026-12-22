#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
国家自然科学基金限项与资格初筛（规则初步自查，不是官方结论）

依据：2026年度国家自然科学基金项目指南“限项申请规定”，2026年修订的青C、青B、面上、
重点、联合基金项目管理办法，以及国家社科基金2026年公告。2027年以当年指南为准。

用法：
  python quota_check.py person.json               # 输出 Markdown 自查表
  python quota_check.py person.json --json        # 输出 JSON
输入示例见 examples/quota_example.json，字段说明：
  year                 申请年份，如 2027
  person.gender        男 / 女
  person.birth         YYYY-MM-DD
  person.senior_title  是否有高级职称 true/false
  person.postdoc       是否在站博士后 true/false
  person.graduate      无 / 在职 / 全日制（在读研究生身份）
  person.regional_awards_since_2016   2016年以来作为负责人获地区基金次数
  person.apply_nssfc_same_year        同年是否还想申报国家社科基金 true/false
  ongoing  在研项目列表：type 类型，role 负责人/参与，approved 批准年份，end 资助期满年份
  past_lead 已结束、作为负责人承担过的项目：type，approved
  apply    打算申请的项目：type，role 申请人/参与
类型可写：青C、青B（优青）、青A（杰青）、面上、地区、重点、联合基金、重大、重大研究计划、
重大仪器、创新研究群体、卓越研究群体、博士生项目 等。
仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

ALIAS = {
    "青C": ["青c", "青年c类", "青年科学基金c类", "青年科学基金项目（c类）", "青年科学基金", "青年基金", "小青年"],
    "青B": ["青b", "优青", "青年b类", "优秀青年", "青年科学基金项目（b类）"],
    "青A": ["青a", "杰青", "青年a类", "杰出青年", "青年科学基金项目（a类）"],
    "面上": ["面上", "面上项目"],
    "地区": ["地区", "地区基金", "地区科学基金"],
    "重点": ["重点", "重点项目"],
    "联合基金": ["联合基金", "联合", "联合基金项目"],
    "重大": ["重大", "重大项目"],
    "重大研究计划": ["重大研究计划"],
    "重大仪器": ["重大仪器", "仪器", "国家重大科研仪器研制项目"],
    "创新研究群体": ["创新研究群体", "创新群体"],
    "卓越研究群体": ["卓越研究群体", "卓越群体", "基础科学中心"],
    "博士生项目": ["博士生项目", "青年学生基础研究项目"],
}
LOOKUP = {a.lower(): k for k, v in ALIAS.items() for a in v}
COUNTED = {"面上", "重点", "重大", "重大研究计划", "联合基金", "青C", "青B", "青A", "地区",
           "重大仪器", "创新研究群体", "卓越研究群体"}
ONCE = {"青C", "青B", "青A", "创新研究群体", "卓越研究群体"}
PREV_YEAR = {"面上", "重大", "重大研究计划", "联合基金", "地区"}
JOINT_LIMIT = {"重大", "卓越研究群体", "重大仪器"}
BASIS = "2026年度指南限项申请规定（2027年以当年指南为准）"

OK, BAD, ASK = "通过", "违反", "需核对"


def norm(t: str) -> str:
    return LOOKUP.get(str(t).strip().lower(), str(t).strip())


def check(data: dict) -> dict:
    year = int(data.get("year", date.today().year))
    p = data.get("person", {})
    senior = bool(p.get("senior_title"))
    ongoing = [dict(x, type=norm(x["type"])) for x in data.get("ongoing", [])]
    past = [dict(x, type=norm(x["type"])) for x in data.get("past_lead", [])]
    applies = [dict(x, type=norm(x["type"]), role=x.get("role", "申请人")) for x in data.get("apply", [])]
    leads = [a for a in applies if a["role"] != "参与"]
    rows: list[dict] = []

    def add(level: str, rule: str, detail: str, basis: str = BASIS) -> None:
        rows.append({"level": level, "rule": rule, "detail": detail, "basis": basis})

    if not applies:
        add(ASK, "申请项目", "apply 为空，请填写打算申请的项目类型")

    # 1. 年龄
    birth = p.get("birth")
    limits = {"青C": {"男": 35, "女": 40}, "青B": {"男": 38, "女": 40}}
    for a in leads:
        if a["type"] in limits:
            basis = f"《青年科学基金项目（{'C' if a['type'] == '青C' else 'B'}类）管理办法》2026年修订"
            if not birth or p.get("gender") not in ("男", "女"):
                add(ASK, f"{a['type']}年龄", "未提供出生日期或性别，请自行核对", basis)
                continue
            b = date.fromisoformat(birth)
            n = limits[a["type"]][p["gender"]]
            cutoff = date(year - n, 1, 1)
            text = f"{p['gender']}性申请当年1月1日须未满{n}周岁，即{cutoff.isoformat()}以后出生"
            if b > cutoff:
                add(OK, f"{a['type']}年龄", f"{birth} 出生，符合（{text}）", basis)
            elif b == cutoff:
                add(ASK, f"{a['type']}年龄", f"恰好在界限日出生，是否含当日以{year}年指南为准", basis)
            else:
                add(BAD, f"{a['type']}年龄", f"{birth} 出生，超过年龄要求（{text}）", basis)

    # 2. 职称、博士后、研究生身份
    for a in leads:
        t = a["type"]
        if t == "重点" and not senior:
            add(BAD, "重点项目资格", "重点项目申请人须具有高级职称", "《重点项目管理办法》2026年修订")
        if p.get("postdoc") and t in {"青B", "重点", "联合基金"}:
            extra = "（年度指南另有规定的除外）" if t == "联合基金" else ""
            add(BAD, "在站博士后资格", f"在站博士后不得申请{t}{extra}", "2026年修订的项目管理办法")
        elif p.get("postdoc") and t in {"面上", "青C", "地区"}:
            add(OK, "在站博士后资格", f"可以申请{t}；承诺与聘期安排以指南和依托单位要求为准", BASIS)
        grad = p.get("graduate", "无")
        if grad == "全日制" and t not in {"博士生项目"}:
            if t == "青C":
                add(ASK, "在读研究生资格", "全日制在读研究生不得申请青C；仅青年学生基础研究项目（博士研究生）负责人在资助期满时例外", "《青年科学基金项目（C类）管理办法》2026年修订")
            else:
                add(BAD, "在读研究生资格", f"全日制在读研究生不得申请{t}", BASIS)
        elif grad == "在职" and t in {"面上", "青C", "地区"}:
            add(ASK, "在职研究生资格", "须经导师同意，通过受聘依托单位申请，并提交导师签字的函件，说明与学位论文的关系", BASIS)
        elif grad == "在职" and t not in {"博士生项目"}:
            add(BAD, "在职研究生资格", f"在职攻读研究生学位人员不得申请{t}", BASIS)

    # 3. 同年同类型
    for t in {a["type"] for a in leads}:
        k = sum(1 for a in leads if a["type"] == t)
        if k > 1:
            lvl = ASK if t == "联合基金" else BAD
            add(lvl, "同年同类型", f"同年申请 {k} 项{t}，只能申请1项" + ("（同一名称联合基金才算同类型，请核对）" if t == "联合基金" else ""))

    # 4. 上年度获资助
    for a in leads:
        if a["type"] in PREV_YEAR:
            prev = [x for x in ongoing if x.get("role") == "负责人" and x["type"] == a["type"] and int(x.get("approved", 0)) == year - 1]
            if prev:
                add(ASK if a["type"] == "联合基金" else BAD, "上年度获资助",
                    f"{year - 1}年获{a['type']}资助，{year}年不得作为申请人申请同类型项目" + ("（限同一名称联合基金）" if a["type"] == "联合基金" else ""))

    # 5. 只能获资助1次
    done_types = {x["type"] for x in past} | {x["type"] for x in ongoing if x.get("role") == "负责人"}
    for a in leads:
        if a["type"] in ONCE and a["type"] in done_types:
            add(BAD, "获资助次数", f"作为负责人承担过或正在承担{a['type']}，同类型只能获资助1次（延续资助另有规定）")
        if a["type"] == "青B" and ({"青A", "青B"} & done_types):
            add(BAD, "青B与青A互斥", "获得过青A或青B资助的，不得申请青B", "《青年科学基金项目（B类）管理办法》2026年修订")
    if any(a["type"] == "青B" for a in leads) and any(a["type"] == "青A" for a in leads):
        add(BAD, "青B与青A互斥", "当年申请青A的，不得申请青B", "《青年科学基金项目（B类）管理办法》2026年修订")
    if any(a["type"] in {"青A", "青B"} for a in leads):
        add(ASK, "人才计划衔接", "另需核对国家科技人才计划统筹衔接：同层次只能承担一项，同一年度只能申请一项")

    # 6. 地区基金次数
    if any(a["type"] == "地区" for a in leads):
        n = int(p.get("regional_awards_since_2016", 0))
        if n >= 3:
            add(BAD, "地区基金累计次数", f"2016年以来已获{n}次资助，累计不得超过3次")
        else:
            add(OK, "地区基金累计次数", f"2016年以来已获{n}次，未超过3次")
        if not senior and any(x["type"] == "地区" and x.get("role") == "负责人" and int(x.get("end", 9999)) > year for x in ongoing):
            add(BAD, "地区基金在研", "不具有高级职称、作为负责人正在承担地区基金的，不得申请", "《地区科学基金项目管理办法》")

    # 7. 总数限制
    def active(x: dict) -> bool:
        if x["type"] not in COUNTED or int(x.get("end", 9999)) <= year:
            return False
        if x.get("role") == "参与":
            return int(x.get("approved", year)) > (2019 if senior else 2022)
        return True

    on = [x for x in ongoing if active(x)]
    ap = [a for a in applies if a["type"] in COUNTED and a["type"] not in {"青A", "青B"}]
    names = lambda xs: "、".join(f"{x['type']}（{x.get('role', '申请人')}）" for x in xs) or "无"
    if senior:
        total = len(on) + len(ap)
        detail = f"在研计入 {len(on)} 项：{names(on)}；申请计入 {len(ap)} 项：{names(ap)}；合计 {total}，上限2项"
        add(BAD if total > 2 else OK, "总数（高级职称）", detail)
    else:
        lead_n = sum(1 for x in on if x.get("role") == "负责人") + sum(1 for a in ap if a["role"] != "参与")
        part_n = sum(1 for x in on if x.get("role") == "参与") + sum(1 for a in ap if a["role"] == "参与")
        add(BAD if lead_n > 1 else OK, "总数（非高级职称，负责）", f"作为申请人与负责人合计 {lead_n} 项，上限1项；计入在研：{names([x for x in on if x.get('role') == '负责人'])}")
        add(BAD if part_n > 2 else OK, "总数（非高级职称，参与）", f"作为主要参与者合计 {part_n} 项，上限2项")
    if any(a["type"] in {"青A", "青B"} for a in applies):
        add(ASK, "青A、青B计数", "青A、青B申请时不计入总数，正式接收申请后计入；请据此核对其他申请")
    if any(int(x.get("end", 9999)) <= year for x in ongoing):
        add(OK, "资助期满项目", f"{year}年及以前资助期满的在研项目未计入总数")

    # 8. 重点、联合基金的专门限制
    if any(a["type"] == "重点" for a in leads):
        k = sum(1 for x in ongoing if x["type"] == "重点" and x.get("role") == "负责人" and int(x.get("end", 9999)) > year)
        add(BAD if k else OK, "重点项目限1项", f"作为负责人在研重点项目 {k} 项；申请与在研合计限1项")
    if any(a["type"] == "联合基金" for a in applies):
        k = sum(1 for a in applies if a["type"] == "联合基金") + sum(1 for x in ongoing if x["type"] == "联合基金" and int(x.get("end", 9999)) > year)
        add(BAD if k > 2 else OK, "联合基金限2项", f"申请与在研的联合基金合计 {k} 项，上限2项")

    # 9. 跨部门与跨机构
    if any(a["type"] in JOINT_LIMIT for a in leads):
        add(ASK, "国家科技计划联合限项", "与国家重点研发计划、国家科技重大专项实施联合限项，同期申请和承担原则上不超过2项，请在国家科技管理信息系统中核对")
    if p.get("apply_nssfc_same_year") and leads:
        add(BAD, "与国家社科基金同年限制", "国自然申请人同年度不能申报国家社科基金项目，须二选一", "《2026年国家社会科学基金年度项目申报公告》（2027年以公告为准）")

    order = {BAD: 0, ASK: 1, OK: 2}
    rows.sort(key=lambda r: order[r["level"]])
    return {"year": year, "name": p.get("name", ""), "rows": rows,
            "violations": sum(r["level"] == BAD for r in rows),
            "to_confirm": sum(r["level"] == ASK for r in rows)}


def to_markdown(r: dict) -> str:
    who = r["name"] or "申请人"
    lines = [f"# 限项与资格初筛：{who}（{r['year']}年）", "",
             f"结论：发现 **{r['violations']}** 项违反、**{r['to_confirm']}** 项需核对。", "",
             "| 结果 | 规则 | 说明 | 依据 |", "|---|---|---|---|"]
    for x in r["rows"]:
        lines.append(f"| {x['level']} | {x['rule']} | {x['detail']} | {x['basis']} |")
    lines += ["", "说明：本结果按公开规则初步推断，未覆盖全部特殊情形；提交前以当年度指南、信息系统提示和依托单位审核为准。"]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="国自然限项与资格初筛（非官方结论）")
    ap.add_argument("input", help="个人情况 JSON 文件")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"JSON 格式错误：{exc}")
    result = check(data)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else to_markdown(result))


if __name__ == "__main__":
    main()
