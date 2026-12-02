#!/usr/bin/env python3
"""Quality checker for project interview-prep Markdown documents.

Usage:
    python scripts/verify_interview_doc.py docs/项目面试准备.md

Checks:
  1. Required sections exist.
  2. Basic/deep questions have answers.
  3. Duplicate questions.
  4. Code fences are balanced.
  5. Obvious secrets / private keys are not pasted into the doc.
  6. Resume block has a reasonable number of bullets.
  7. Warns about unresolved placeholders and missing sources.

Exit code: 0 = pass (warnings allowed), 1 = structural failure.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def reconfigure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


REQUIRED_SECTIONS = [
    ("简历", "简历怎么写"),
    ("项目亮点", "项目亮点"),
    ("项目难点", "项目难点"),
    ("个人参与", "个人参与"),
    ("高频题", "高频面试题"),
    ("深挖题", "深挖"),
    ("速记", "速记"),
    ("参考来源", "参考来源"),
]

QUESTION_RE = re.compile(r"^\*\*([QD])(\d+)[.、]\s*(.+?)\*\*\s*$")
ANSWER_RE = re.compile(r"^\s*(?:\*\*)?(?:A|答)\s*[:：]\s*")
URL_RE = re.compile(r"https?://\S+")
SECRET_PATTERNS = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"(?i)\b(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
PLACEHOLDER_PATTERNS = [
    re.compile(r"【[^】]*(?:按实际|待补充)[^】]*】"),
    re.compile(r"\[(?:按实际|待补充|TODO)[^\]]*\]"),
]


def section_content(text: str, keyword: str) -> str:
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("## ") and keyword in line:
            start = i + 1
            break
    if start is None:
        return ""
    end = len(lines)
    for i in range(start, len(lines)):
        if lines[i].startswith("## "):
            end = i
            break
    return "\n".join(lines[start:end])


def subsection_content(text: str, keyword: str) -> str:
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("### ") and keyword in line:
            start = i + 1
            break
    if start is None:
        return ""
    end = len(lines)
    for i in range(start, len(lines)):
        if lines[i].startswith("## ") or lines[i].startswith("### "):
            end = i
            break
    return "\n".join(lines[start:end])


def count_bullets(content: str) -> int:
    return sum(1 for line in content.splitlines() if re.match(r"^\s*-\s+\S", line))


def main() -> int:
    reconfigure_stdio()
    if len(sys.argv) != 2:
        print(__doc__)
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"[FAIL] 文件不存在: {path}")
        return 1

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    failures: list[str] = []
    warnings: list[str] = []

    # 1. required sections
    for label, keyword in REQUIRED_SECTIONS:
        if not any(line.startswith("## ") and keyword in line for line in lines):
            failures.append(f"缺少章节: {label}（应包含“{keyword}”）")

    # 2. code fences
    fences = sum(1 for line in lines if line.strip().startswith("```"))
    if fences % 2:
        failures.append(f"代码围栏未闭合: {fences} 个 ```")

    # 3. questions and answers
    questions: list[tuple[int, str, str]] = []
    for idx, line in enumerate(lines):
        m = QUESTION_RE.match(line.strip())
        if not m:
            continue
        qtype, _num, question = m.groups()
        answered = False
        for j in range(idx + 1, min(idx + 9, len(lines))):
            if lines[j].startswith("## ") or QUESTION_RE.match(lines[j].strip()):
                break
            if ANSWER_RE.match(lines[j]):
                answered = True
                break
        questions.append((idx + 1, qtype, question.strip()))
        if not answered:
            failures.append(f"第 {idx + 1} 行问题没有 A/答: {question[:40]}")

    basic = sum(1 for _, qtype, _ in questions if qtype == "Q")
    deep = sum(1 for _, qtype, _ in questions if qtype == "D")

    if basic == 0:
        failures.append("没有找到基础题（Q1/Q2...）")
    elif basic < 15:
        warnings.append(f"基础题只有 {basic} 道，建议 20-30 道")
    if deep == 0:
        warnings.append("没有找到深挖题（D1/D2...），建议补 15-25 道")
    elif deep < 10:
        warnings.append(f"深挖题只有 {deep} 道，建议 15-25 道")
    if len(questions) < 30:
        warnings.append(f"总题量 {len(questions)} 道，建议 35-55 道")

    # 4. duplicate questions
    seen: dict[str, int] = {}
    for line_no, _qtype, question in questions:
        key = re.sub(r"[\s，。！？、,.!?：:；;\-—_（）()【】\[\]]", "", question).lower()
        if key in seen:
            warnings.append(f"疑似重复问题（第 {seen[key]} 行与第 {line_no} 行）: {question[:40]}")
        else:
            seen[key] = line_no

    # 5. secrets
    for pattern in SECRET_PATTERNS:
        m = pattern.search(text)
        if m:
            failures.append(f"疑似真实密钥/私钥，请删除或替换: {m.group(0)[:40]}")

    # 6. resume block bullet counts (prefer the ready-to-paste block)
    resume_block = subsection_content(text, "简历块")
    if not resume_block:
        resume_block = subsection_content(text, "1.3")
    if not resume_block:
        resume_block = section_content(text, "简历怎么写")

    def labeled_bullets(content: str, label: str) -> int:
        lines = content.splitlines()
        start = None
        for i, line in enumerate(lines):
            if label in line and line.strip().endswith(("：", ":")):
                start = i + 1
                break
        if start is None:
            return 0
        end = len(lines)
        for i in range(start, len(lines)):
            stripped = lines[i].strip()
            if stripped in ("项目亮点：", "项目难点：", "个人参与："):
                end = i
                break
        return count_bullets("\n".join(lines[start:end]))

    highlight_count = labeled_bullets(resume_block, "项目亮点")
    difficulty_count = labeled_bullets(resume_block, "项目难点")
    contribution_count = labeled_bullets(resume_block, "个人参与")
    if 0 < highlight_count < 3:
        warnings.append(f"项目亮点只有 {highlight_count} 条，建议 4-6 条")
    if highlight_count > 8:
        warnings.append(f"项目亮点有 {highlight_count} 条，可能过多，建议 4-6 条")
    if 0 < difficulty_count < 2:
        warnings.append(f"项目难点只有 {difficulty_count} 条，建议 2-3 条")
    if difficulty_count > 5:
        warnings.append(f"项目难点有 {difficulty_count} 条，可能过多，建议 2-3 条")
    if 0 < contribution_count < 2:
        warnings.append(f"个人参与只有 {contribution_count} 条，建议 3-4 条")

    # 7. placeholders / sources
    placeholders = sum(len(p.findall(text)) for p in PLACEHOLDER_PATTERNS)
    if placeholders:
        warnings.append(f"仍有 {placeholders} 处占位符（【按实际填】等），提交前请替换")
    if not URL_RE.search(text):
        warnings.append("参考来源中没有 URL；如果未联网，请在文档中说明")

    if len(lines) > 1200:
        warnings.append(f"文档 {len(lines)} 行，可能过长，建议压缩到 400-800 行")

    print(f"文件: {path}")
    print(f"基础题: {basic}  深挖题: {deep}  总题量: {len(questions)}")
    print(f"亮点: {highlight_count}  难点: {difficulty_count}  个人参与: {contribution_count}")

    for warning in warnings:
        print(f"[WARN] {warning}")
    for failure in failures:
        print(f"[FAIL] {failure}")

    if failures:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
