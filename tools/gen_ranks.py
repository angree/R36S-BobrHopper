#!/usr/bin/env python3
"""docs/RANGI.txt (the user's approved rank list) -> src/ui/ranks.cpp.

    python tools/gen_ranks.py

Lines look like "1-1 | Egg on Legs | Jajko na nozkach", one per level, and the last one ("8-1+") is the single
maximum rank every level from 8-1 on carries. Regenerate after editing the list; the file is checked in.
"""
import os
import re
import sys

LINE = re.compile(r"^\s*(\d+)-(\d+)(\+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*$")


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = os.path.join(root, "docs", "RANGI.txt")
    ranks, top = [], None
    for line in open(src, encoding="utf-8"):
        # the file ends with a "was -> is" table whose rows start with a level too; stop before it
        if line.startswith("====") and "BYLO" in line.upper().replace("Ł", "L"):
            break
        m = LINE.match(line)
        if not m or "->" in line:
            continue
        world, stage, plus, english, polish = m.groups()
        if plus:
            top = (english, polish)
        else:
            level = (int(world) - 1) * 5 + int(stage)
            if level != len(ranks) + 1:
                print(f"gen_ranks: {src} jumps from level {len(ranks)} to {world}-{stage}")
                return 1
            ranks.append((english, polish))
    if top is None or not ranks:
        print(f"gen_ranks: {src} has no ranks")
        return 1

    # Spanish and Latin, from docs/RANGI_ES_LA.txt in the same format, level by level
    src2 = os.path.join(root, "docs", "RANGI_ES_LA.txt")
    more, more_top = [], None
    for line in open(src2, encoding="utf-8"):
        m = LINE.match(line)
        if not m:
            continue
        world, stage, plus, spanish, latin = m.groups()
        if plus:
            more_top = (spanish, latin)
        else:
            more.append((spanish, latin))
    if len(more) != len(ranks) or more_top is None:
        print(f"gen_ranks: {src2} has {len(more)} ranks, {src} has {len(ranks)}")
        return 1
    ranks = [r + m for r, m in zip(ranks, more)]
    top = top + more_top

    # O26: Italian, German, French, Portuguese and Dutch, from docs/RANGI_IT_DE_FR_PT_NL.txt, five columns
    src3 = os.path.join(root, "docs", "RANGI_IT_DE_FR_PT_NL.txt")
    five = re.compile(r"^\s*(\d+)-(\d+)(\+?)\s*\|" + r"\s*(.+?)\s*\|" * 4 + r"\s*(.+?)\s*$")
    more, more_top = [], None
    for line in open(src3, encoding="utf-8"):
        m = five.match(line)
        if not m:
            continue
        names = m.groups()[3:]
        if m.group(3):
            more_top = names
        else:
            more.append(names)
    if len(more) != len(ranks) or more_top is None:
        print(f"gen_ranks: {src3} has {len(more)} ranks, {src} has {len(ranks)}")
        return 1
    ranks = [r + m for r, m in zip(ranks, more)]
    top = top + more_top

    # O27: Turkish, Indonesian, Swedish and Czech, from docs/RANGI_TR_ID_SV_CS.txt, four columns. Turkish goes into
    # capitals the Turkish way (i -> İ, ı -> I): the font draws capitals for every case and has no dotless ı.
    def turkish_upper(text):
        return text.replace("i", "İ").replace("ı", "I").upper()

    src4 = os.path.join(root, "docs", "RANGI_TR_ID_SV_CS.txt")
    four = re.compile(r"^\s*(\d+)-(\d+)(\+?)\s*\|" + r"\s*(.+?)\s*\|" * 3 + r"\s*(.+?)\s*$")
    more, more_top = [], None
    for line in open(src4, encoding="utf-8"):
        m = four.match(line)
        if not m:
            continue
        names = (turkish_upper(m.group(4)),) + m.groups()[4:]
        if m.group(3):
            more_top = names
        else:
            more.append(names)
    if len(more) != len(ranks) or more_top is None:
        print(f"gen_ranks: {src4} has {len(more)} ranks, {src} has {len(ranks)}")
        return 1
    ranks = [r + m for r, m in zip(ranks, more)]
    top = top + more_top

    # O28: Filipino, Finnish and Hungarian, from docs/RANGI_FIL_FI_HU.txt, three columns
    src5 = os.path.join(root, "docs", "RANGI_FIL_FI_HU.txt")
    three = re.compile(r"^\s*(\d+)-(\d+)(\+?)\s*\|" + r"\s*(.+?)\s*\|" * 2 + r"\s*(.+?)\s*$")
    more, more_top = [], None
    for line in open(src5, encoding="utf-8"):
        m = three.match(line)
        if not m:
            continue
        if m.group(3):
            more_top = m.groups()[3:]
        else:
            more.append(m.groups()[3:])
    if len(more) != len(ranks) or more_top is None:
        print(f"gen_ranks: {src5} has {len(more)} ranks, {src} has {len(ranks)}")
        return 1
    ranks = [r + m for r, m in zip(ranks, more)]
    top = top + more_top

    # O29: Swahili, from docs/RANGI_SW.txt, one column
    src6 = os.path.join(root, "docs", "RANGI_SW.txt")
    one = re.compile(r"^\s*(\d+)-(\d+)(\+?)\s*\|\s*(.+?)\s*$")
    more, more_top = [], None
    for line in open(src6, encoding="utf-8"):
        m = one.match(line)
        if not m:
            continue
        if m.group(3):
            more_top = (m.group(4),)
        else:
            more.append((m.group(4),))
    if len(more) != len(ranks) or more_top is None:
        print(f"gen_ranks: {src6} has {len(more)} ranks, {src} has {len(ranks)}")
        return 1
    ranks = [r + m for r, m in zip(ranks, more)]
    top = top + more_top
    cols = len(top)

    out = ['// generated by tools/gen_ranks.py from docs/RANGI.txt - do not edit', '#include "ui/ranks.h"', "",
           '#include "ui/lang.h"', "", "namespace cr {", "",
           "// { English, Polish, Spanish, Latin, Italian, German, French, Portuguese, Dutch, Turkish, Indonesian,",
           "//   Swedish, Czech, Filipino, Finnish, Hungarian, Swahili } for levels 1-1 up",
           "// (index = level - 1)",
           f"static const char *const kRanks[{len(ranks)}][{cols}] = {{"]
    for r in ranks:
        out.append("    {" + ", ".join(f'"{x}"' for x in r) + "},")
    out.append("};")
    out.append(f"static const char *const kTopRank[{cols}] = {{" + ", ".join(f'"{x}"' for x in top) + "};")
    out.append("")
    out.append(f"int rankCount() {{ return {len(ranks)}; }}")
    out.append("")
    out.append("const char *rankName(int level)")
    out.append("{")
    out.append("    const int i = level - 1;")
    out.append(f"    return i < 0 ? kRanks[0][lang::current()] : i < {len(ranks)} ? kRanks[i][lang::current()]")
    out.append("                                                                 : kTopRank[lang::current()];")
    out.append("}")
    out.append("")
    out.append("} // namespace cr")
    dst = os.path.join(root, "src", "ui", "ranks.cpp")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print(f"gen_ranks: {len(ranks)} ranks + one maximum -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
