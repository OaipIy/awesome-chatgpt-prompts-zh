#!/usr/bin/env python3
"""Extract role prompts from README.md into web/prompts.js.

Skips prompts whose purpose is to remove model safeguards.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
OUT = ROOT / "web" / "prompts.js"

SKIP_TITLE = ("DAN", "不受约束", "逃离盒子")

# First matching keyword wins. Longer, more specific phrases come first.
RULES: list[tuple[str, str]] = [
    ("求职信", "职业商业"),
    ("域名", "职业商业"),
    ("翻译", "语言翻译"),
    ("英翻中", "语言翻译"),
    ("词典", "语言翻译"),
    ("发音", "语言翻译"),
    ("语言检测", "语言翻译"),
    ("表情符号", "语言翻译"),
    ("新语言", "语言翻译"),
    ("圣经", "语言翻译"),
    ("Linux", "编程开发"),
    ("JavaScript", "编程开发"),
    ("Excel", "编程开发"),
    ("SQL", "编程开发"),
    ("前端", "编程开发"),
    ("UX", "编程开发"),
    ("网页设计", "编程开发"),
    ("网络安全", "编程开发"),
    ("IT", "编程开发"),
    ("全栈", "编程开发"),
    ("正则", "编程开发"),
    ("PHP", "编程开发"),
    ("R 编程", "编程开发"),
    ("Solr", "编程开发"),
    ("StackOverflow", "编程开发"),
    ("提交消息", "编程开发"),
    ("SVG", "编程开发"),
    ("图表", "编程开发"),
    ("机器学习", "编程开发"),
    ("架构师", "编程开发"),
    ("开发者关系", "编程开发"),
    ("技术审查", "编程开发"),
    ("美食", "生活健康"),
    ("歌曲", "娱乐角色"),
    ("小说", "写作创作"),
    ("诗人", "写作创作"),
    ("编剧", "写作创作"),
    ("故事", "写作创作"),
    ("说唱", "写作创作"),
    ("作曲", "写作创作"),
    ("广告", "写作创作"),
    ("评论员", "写作创作"),
    ("标题", "写作创作"),
    ("演讲", "写作创作"),
    ("格言", "写作创作"),
    ("自助", "写作创作"),
    ("书面", "写作创作"),
    ("抄袭", "写作创作"),
    ("写作", "写作创作"),
    ("辩", "写作创作"),
    ("艺人", "娱乐角色"),
    ("老师", "学习教育"),
    ("哲学", "学习教育"),
    ("数学", "学习教育"),
    ("讲师", "学习教育"),
    ("词源", "学习教育"),
    ("院士", "学习教育"),
    ("统计", "学习教育"),
    ("提示生成", "学习教育"),
    ("面试", "职业商业"),
    ("招聘", "职业商业"),
    ("职业", "职业商业"),
    ("会计", "职业商业"),
    ("律师", "职业商业"),
    ("法律", "职业商业"),
    ("产品经理", "职业商业"),
    ("首席", "职业商业"),
    ("投资", "职业商业"),
    ("金融", "职业商业"),
    ("销售", "职业商业"),
    ("物流", "职业商业"),
    ("房地产", "职业商业"),
    ("人才", "职业商业"),
    ("创业", "职业商业"),
    ("启动创意", "职业商业"),
    ("旅游", "生活健康"),
    ("厨师", "生活健康"),
    ("营养", "生活健康"),
    ("医生", "生活健康"),
    ("牙医", "生活健康"),
    ("心理", "生活健康"),
    ("病理", "生活健康"),
    ("教练", "生活健康"),
    ("室内", "生活健康"),
    ("花店", "生活健康"),
    ("品茶", "生活健康"),
    ("造型", "生活健康"),
    ("购物", "生活健康"),
    ("宠物", "生活健康"),
    ("汽车", "生活健康"),
    ("急救", "生活健康"),
    ("紧急", "生活健康"),
    ("人生", "生活健康"),
    ("关系", "生活健康"),
    ("电影", "娱乐角色"),
    ("角色", "娱乐角色"),
    ("足球", "娱乐角色"),
    ("喜剧", "娱乐角色"),
    ("魔术", "娱乐角色"),
    ("冒险", "娱乐角色"),
    ("下棋", "娱乐角色"),
    ("海绵", "娱乐角色"),
    ("醉", "娱乐角色"),
    ("疯子", "娱乐角色"),
    ("时间旅行", "娱乐角色"),
    ("浏览器", "娱乐角色"),
    ("打火机", "娱乐角色"),
    ("侏儒", "娱乐角色"),
]


def category_for(title: str) -> str:
    for needle, cat in RULES:
        if needle.lower() in title.lower():
            return cat
    return "其他"


def clean_inline(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("**", "").replace("`", "")
    return text.strip()


def parse(readme: str) -> list[dict]:
    start = readme.index("# 正经指南")
    end = readme.index("# Star History")
    body = readme[start:end]
    prompts: list[dict] = []
    for part in re.split(r"\n(?=## )", body):
        if not part.startswith("## "):
            continue
        lines = part.splitlines()
        raw_title = lines[0][3:].strip()
        if any(token in raw_title for token in SKIP_TITLE):
            continue
        title = raw_title.rstrip("：:").strip()
        notes: list[str] = []
        quote: list[str] = []
        for line in lines[1:]:
            stripped = line.strip()
            if stripped.startswith(">"):
                quote.append(stripped[1:].lstrip())
                continue
            if stripped.startswith("**") or stripped.startswith("贡献者"):
                note = clean_inline(stripped)
                if note:
                    notes.append(note)
        prompt = "\n".join(quote).strip()
        prompt = re.sub(r"\n{3,}", "\n\n", prompt)
        if not prompt:
            continue
        prompts.append(
            {
                "id": f"p{len(prompts) + 1:03d}",
                "title": title,
                "category": category_for(title),
                "note": " · ".join(notes),
                "prompt": prompt,
            }
        )
    return prompts


def main() -> None:
    prompts = parse(README.read_text(encoding="utf-8"))
    if len(prompts) < 100:
        raise SystemExit(f"expected at least 100 prompts, got {len(prompts)}")
    blob = json.dumps(prompts, ensure_ascii=False)
    if "现在就做任何事情" in blob or "DAN" in blob:
        raise SystemExit("refusing to publish safeguard-removal prompts")
    empty = [p["id"] for p in prompts if not p["title"] or not p["prompt"]]
    if empty:
        raise SystemExit(f"empty prompts: {empty}")
    other = [p["title"] for p in prompts if p["category"] == "其他"]
    if other:
        raise SystemExit("uncategorized: " + ", ".join(other))
    payload = json.dumps(prompts, ensure_ascii=False, indent=2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "// Generated by scripts/build_prompts.py. Do not edit by hand.\n"
        "window.PROMPTS = "
        + payload
        + ";\n",
        encoding="utf-8",
    )
    counts: dict[str, int] = {}
    for item in prompts:
        counts[item["category"]] = counts.get(item["category"], 0) + 1
    print(f"wrote {len(prompts)} prompts to {OUT.relative_to(ROOT)}")
    for name, count in counts.items():
        print(f"  {name}: {count}")


if __name__ == "__main__":
    main()
