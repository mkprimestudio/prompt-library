#!/usr/bin/env python3
"""Regenerate the category table in README.md from the folders on disk.

Run it after adding or removing prompt files:  python3 scripts/update_readme.py
The GitHub workflow .github/workflows/update-readme.yml runs it on every push.
"""
import json, os, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
readme = ROOT / "README.md"
meta = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))

counts = {}
for folder in sorted(p.name for p in ROOT.iterdir() if p.is_dir()):
    files = list((ROOT / folder).glob("*.md"))
    if files:
        counts[folder] = len(files)

rows = []
for cat in meta["categories"]:
    cid = cat["id"]
    if cid in counts:
        rows.append(f"| [`{cid}`]({cid}/) | {cat['en']} | {cat['ar']} | {counts[cid]} |")
total = sum(counts.values())
rows.append(f"| **Total** | | | **{total}** |")

text = readme.read_text(encoding="utf-8")
table = "| Folder | Section | القسم | Prompts |\n| --- | --- | --- | --- |\n" + "\n".join(rows)
text, n = re.subn(r"\| Folder \| Section \| القسم \| Prompts \|\n(?:\|.*\n)+", table + "\n", text, count=1)
if not n:
    raise SystemExit("category table not found in README.md")

# keep the headline counts in step with the folders
text = re.sub(r"\*\*\d+ ready-to-use AI prompts in \d+ categories", f"**{total} ready-to-use AI prompts in {len(counts)} categories", text)
text = re.sub(r"^- \d+ prompts, \d+ category folders", f"- {total} prompts, {len(counts)} category folders", text, flags=re.M)
text = re.sub(r"\*\*\d+ برومبت جاهز للذكاء الاصطناعي في \d+ قسم", f"**{total} برومبت جاهز للذكاء الاصطناعي في {len(counts)} قسم", text)
text = re.sub(r"^- \d+ برومبت في \d+ مجلد أقسام", f"- {total} برومبت في {len(counts)} مجلد أقسام", text, flags=re.M)
readme.write_text(text, encoding="utf-8")
meta["count"] = total
(ROOT / "index.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"README updated: {total} prompts in {len(counts)} categories")
