#!/usr/bin/env python3
"""ハンドブックの漏れを機械的に調べる。

使い方:
  python3 check_coverage.py <作業フォルダ>              全体を調べる（段階4）
  python3 check_coverage.py <作業フォルダ> --only <ID>   1つの項目だけ調べる（段階3の終わり）。
                                                        まとめる前の断片（_meta/fragments/<ID>.*.md）を優先して読む
  python3 check_coverage.py --selftest

調べること:
  - inventory.md の部品と matrix.md の行が一致するか。小さなリソースの所属が部品の一覧にあるか
  - 表のマスが「書いた」「該当なし: 理由」「不明 U-<ページID>-<2桁>」のどれかで始まっているか
  - 部品と流れのページがあり、先頭の記録（sources と checked）と決まった見出しがそろっているか
  - 部品の §3 に図（.svg）と行番号付きの引用（L12 など）が、流れの「全体の図」に図があるか
  - ページから参照している SVG のファイルがあるか
  - README の目次に、すべての部品と流れのページへのリンクがあるか
  - 本文と表で使っている U 番号が unverified.md にあるか（一覧にあって使われていないものは注意として出す）
エラーが1件でもあれば終了コード 1 で終わる。
"""
import glob
import os
import re
import sys
import tempfile

COMPONENT_HEADINGS = [
    "1. 三行で説明", "2. なぜ必要", "3. 仕組み", "4. 設定", "5. 環境とデプロイ",
    "6. 監視と壊れたとき", "7. 運用作業の手順", "8. 権限・制限・コスト",
    "関連する項目", "未確認の事項", "出典",
]
FLOW_HEADINGS = ["三行で説明", "全体の図", "ステップ", "失敗したとき", "関連する項目", "未確認の事項", "出典"]
U_ID = re.compile(r"U-[A-Za-z0-9._-]+-\d{2}(?!\d)")
MARK = re.compile(r"【未確認\s*([^】]*)】")
SVG_REF = re.compile(r"\(([^)\s]+\.svg)\)")


def read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def sections(text):
    """'## 見出し' ごとに本文を分ける（### の小見出しは親の節に含める）。"""
    out, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            out[name] = []
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def table_rows(text):
    """Markdown の表のデータの行をセルのリストで返す。区切りの行（|---|）の直前の行は見出しとして除く。"""
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            if rows:
                rows.pop()
            continue
        rows.append(cells)
    return [r for r in rows if r[0]]


def check_cell(cell):
    if cell.startswith("書いた"):
        return None
    if cell.startswith("該当なし"):
        return None if re.match(r"該当なし\s*[:：]\s*\S", cell) else "「該当なし」に理由がない"
    if cell.startswith("不明"):
        return None if U_ID.search(cell) else "「不明」に U 番号（U-<ページID>-<2桁>）がない"
    return "空欄か、決まった値で始まっていない"


def check(root, only=None):
    errors, notes, used = [], [], set()
    err = errors.append
    p = lambda *parts: os.path.join(root, *parts)
    frag = p("_meta", "fragments")

    if not only:
        for name in ("inventory.md", "matrix.md", "unverified.md", "README.md", "glossary.md"):
            if not os.path.exists(p(name)):
                err(f"{name} がない")
    inv = sections(read(p("inventory.md")))
    comps = [r[0] for r in table_rows(inv.get("部品", ""))]
    flows = [r[0] for r in table_rows(inv.get("流れ", ""))]
    if only:
        if only not in comps + flows:
            err(f"inventory: {only} が部品にも流れにもない")
        comps = [c for c in comps if c == only]
        flows = [f for f in flows if f == only]
    else:
        if not comps:
            err("inventory: 「## 部品」の表が見つからない")
        for r in table_rows(inv.get("小さなリソース", "")):
            owner = r[2] if len(r) > 2 else ""
            if owner not in comps:
                err(f"inventory: 小さなリソース {r[0]} の所属 {owner!r} が部品の一覧にない")

    # 表。--only のときは、まとめる前の断片を優先する
    matrix = {r[0]: r[1:] for r in table_rows(read(p("matrix.md")))}
    unverified_text = read(p("unverified.md"))
    if only:
        matrix.update({r[0]: r[1:] for r in table_rows(read(os.path.join(frag, f"{only}.matrix.md")))})
        unverified_text += "\n" + read(os.path.join(frag, f"{only}.unverified.md"))
    counts = {"書いた": 0, "該当なし": 0, "不明": 0}
    for c in comps:
        cells = matrix.get(c)
        if cells is None:
            err(f"matrix: 部品 {c} の行がない")
            continue
        if len(cells) != 12:
            err(f"matrix: {c} のマスが {len(cells)} 個ある（12個にする）")
        for i, cell in enumerate(cells[:12], 1):
            problem = check_cell(cell)
            if problem:
                err(f"matrix: {c} の V{i}: {problem}（{cell!r}）")
            else:
                counts[next(k for k in counts if cell.startswith(k))] += 1
            used.update(U_ID.findall(cell))
    if not only:
        for extra in sorted(set(matrix) - set(comps)):
            err(f"matrix: {extra} は inventory の部品にない")

    def scan(path):
        text, rel = read(path), os.path.relpath(path, root)
        for ref in SVG_REF.findall(text):
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), ref))):
                err(f"{rel}: 図 {ref} がない")
        for mark in MARK.findall(text):
            if not U_ID.match(mark.strip()):
                err(f"{rel}: 印「【未確認 {mark}】」の番号が U-<ページID>-<2桁> の形でない")
        used.update(U_ID.findall(text))

    pages = 0
    for kind, ids, headings, fig in (("components", comps, COMPONENT_HEADINGS, "3. 仕組み"),
                                     ("flows", flows, FLOW_HEADINGS, "全体の図")):
        for i in ids:
            main = p(kind, f"{i}.md")
            if not os.path.exists(main):
                err(f"{kind}/{i}.md がない")
                continue
            pages += 1
            text = read(main)
            fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
            if not (fm and re.search(r"^sources:", fm.group(1), re.M) and re.search(r"^checked:", fm.group(1), re.M)):
                err(f"{kind}/{i}.md: 先頭に sources と checked の記録がない")
            secs = sections(text)
            for h in headings:
                if h not in secs:
                    err(f"{kind}/{i}.md: 見出し「## {h}」がない")
            body = secs.get(fig, "")
            if ".svg" not in body:
                err(f"{kind}/{i}.md「{fig}」: 図（.svg）がない")
            if kind == "components" and not re.search(r"L\d+", body):
                err(f"{kind}/{i}.md「{fig}」: 行番号付きの引用（L12 など）がない")
            for path in [main] + sorted(glob.glob(p(kind, glob.escape(i) + ".*.md"))):  # 子ページも
                scan(path)

    if not only:
        readme = read(p("README.md"))
        for kind, ids in (("components", comps), ("flows", flows)):
            for i in ids:
                if f"{kind}/{i}.md" not in readme:
                    err(f"README.md: 目次に {kind}/{i}.md へのリンクがない")
        for name in ("README.md", "glossary.md"):
            scan(p(name))

    listed = []
    for r in table_rows(unverified_text):
        if U_ID.fullmatch(r[0]):
            listed.append(r[0])
        else:
            err(f"unverified.md: {r[0]!r} は U-<ページID>-<2桁> の形でない")
    for u in sorted({u for u in listed if listed.count(u) > 1}):
        err(f"unverified.md: {u} が2回以上ある")
    for u in sorted(used - set(listed)):
        err(f"unverified.md: {u} が一覧にない（本文か表で使っている）")
    if not only:
        for u in sorted(set(listed) - used):
            notes.append(f"unverified.md の {u} は本文でも表でも使われていない（解決したなら状態を「解決」にする）")

    print(f"部品 {len(comps)}、流れ {len(flows)}、ページ {pages}")
    print(f"マス: 書いた {counts['書いた']}、該当なし {counts['該当なし']}、不明 {counts['不明']}")
    print(f"未確認: 一覧 {len(set(listed))}、本文と表で使っている {len(used)}")
    for n in notes:
        print("注意:", n)
    for e in errors:
        print("エラー:", e)
    print(f"エラー {len(errors)} 件")
    return errors


def selftest():
    def write(root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    head = "| ID | " + " | ".join(f"V{i}" for i in range(1, 13)) + " |\n|" + "---|" * 13 + "\n"
    row = "| db | " + " | ".join(["書いた §1"] * 11 + ["不明 U-db-01"]) + " |\n"
    fm = "---\nid: {0}\nsources:\n  - infra@abc1234:{0}.tf\nchecked: 2026-12-02\n---\n"
    comp = fm.format("db") + "# db\n" + "".join(f"## {h}\nx\n" for h in COMPONENT_HEADINGS)
    comp = comp.replace("## 3. 仕組み\nx\n", "## 3. 仕組み\n![図](../diagrams/db-1.svg)\n（出典: infra@abc1234:db.tf L3）【未確認 U-db-01】\n")
    flow = fm.format("f") + "".join(f"## {h}\nx\n" for h in FLOW_HEADINGS)
    flow = flow.replace("## 全体の図\nx\n", "## 全体の図\n![図](../diagrams/db-1.svg)\n")
    with tempfile.TemporaryDirectory() as root:
        write(root, "inventory.md", "## 部品\n| ID | 種類 |\n|---|---|\n| db | DB |\n"
              "## 小さなリソース\n| 名前 | 種類 | 所属 |\n|---|---|---|\n| db-sg | SG | db |\n"
              "## 流れ\n| ID | 名前 |\n|---|---|\n| f | 流れ |\n")
        write(root, "matrix.md", head + row)
        write(root, "unverified.md", "| ID | 内容 |\n|---|---|\n| U-db-01 | 理由 |\n")
        write(root, "README.md", "[db](components/db.md) [f](flows/f.md)\n")
        write(root, "glossary.md", "| 言葉 | 意味 |\n|---|---|\n")
        write(root, "components/db.md", comp)
        write(root, "flows/f.md", flow)
        write(root, "diagrams/db-1.svg", "<svg/>")
        assert check(root) == [], "正しいフォルダでエラーが出た"
        # 空欄のマス、欠けた見出し、一覧にない印を見つける
        write(root, "matrix.md", head + row.replace("書いた §1 | 不明", " | 不明"))
        write(root, "components/db.md", comp.replace("## 8. 権限・制限・コスト\n", "") + "【未確認 U-db-02】\n")
        errs = check(root)
        assert any("V11" in e for e in errs), "空欄のマスを見つけられない"
        assert any("8. 権限・制限・コスト" in e for e in errs), "欠けた見出しを見つけられない"
        assert any("U-db-02" in e for e in errs), "一覧にない印を見つけられない"
        # --only は、まとめる前の断片を優先して読む
        write(root, "components/db.md", comp)
        write(root, "_meta/fragments/db.matrix.md", head + row)
        assert check(root, only="db") == [], "--only で断片を読めていない"
    print("selftest: OK")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        selftest()
        sys.exit(0)
    if not args or args[0].startswith("--") or ("--only" in args and args.index("--only") + 1 >= len(args)):
        print(__doc__)
        sys.exit(2)
    only = args[args.index("--only") + 1] if "--only" in args else None
    sys.exit(1 if check(args[0], only) else 0)
