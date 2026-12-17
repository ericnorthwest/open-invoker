#!/usr/bin/env python3
"""Конвертер декомпилированного Invoker 1.20.1 (SRG-имена) в open-invoker (Mojang-маппинги).

Читает каждый .java из invoker-1.20-decompiled/dev/pavel/invoker/, применяет
замены SRG->Mojang по словарю /tmp/srg_dict.tsv (формат: srg_name<TAB>class::mojangName),
правит package и modid, пишет в open-invoker/src/main/java/com/ericnorthwest/openinvoker/.

Правила из CHECKPOINT.md:
- код переносится "как есть", ничего не удаляется;
- modid = openinvoker (в т.ч. строковые литералы "invoker" -> "openinvoker");
- никаких угадываний: если SRG-имя не найдено в словаре — ошибка, а не замена.

Использование:
    python3 srg2mojang.py [--dict /tmp/srg_dict.tsv] [--dry-run]
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path("/mnt/storage6tb/AI-Projects/cleancode")
SRC_DIR = ROOT / "invoker-1.20-decompiled" / "dev" / "pavel" / "invoker"
DST_DIR = ROOT / "open-invoker" / "src" / "main" / "java" / "com" / "ericnorthwest" / "openinvoker"

OLD_PKG = "dev.pavel.invoker"
NEW_PKG = "com.ericnorthwest.openinvoker"
OLD_MODID = "invoker"
NEW_MODID = "openinvoker"

SRG_RE = re.compile(r"\b([mf]_\d+_)")


def load_dict(path: Path) -> dict[str, str]:
    """Словарь srg_name -> mojangName.

    Поддерживает два формата:
    - старый: srg<TAB>class::mojangName (имя — после '::');
    - новый (srg_dict_clean.tsv): srg<TAB>mojangName.
    """
    d: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        srg, target = line.rstrip("\n").split("\t")
        name = target.split("::", 1)[1] if "::" in target else target
        d[srg.strip()] = name.strip()
    return d


def convert(text: str, mapping: dict[str, str], unresolved: set[str]) -> str:
    # 1) package и импорты (включая подпакет .client)
    text = re.sub(rf"package {re.escape(OLD_PKG)}(\.client)?;", f"package {NEW_PKG}\\1;", text)
    text = re.sub(rf"import {re.escape(OLD_PKG)}(\.client)?\.", f"import {NEW_PKG}\\1.", text)

    # 2) SRG-имена -> Mojang (только идентификаторы, не внутри строк/комментариев —
    # но SRG-имена в строках не встречаются; проверка ниже всё равно поймает мусор)
    def repl(m: re.Match) -> str:
        srg = m.group(1)
        name = mapping.get(srg)
        if name is None:
            unresolved.add(srg)
            return srg
        return name

    text = SRG_RE.sub(repl, text)

    # 3) modid: строковые литералы "invoker" и "invoker:<path>"
    text = re.sub(r'"invoker(:|\b")', f'"{NEW_MODID}\\1', text)
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dict", default="/tmp/srg_dict_clean.tsv", type=Path)
    ap.add_argument("--dry-run", action="store_true", help="ничего не писать, только отчёт")
    args = ap.parse_args()

    if not args.dict.exists():
        print(f"ОШИБКА: словарь {args.dict} не найден. Пересобрать по CHECKPOINT.md (парсер output.tsrg).")
        return 1

    mapping = load_dict(args.dict)
    unresolved: set[str] = set()

    files = sorted(SRC_DIR.rglob("*.java"))
    if not files:
        print(f"ОШИБКА: в {SRC_DIR} нет .java файлов")
        return 1

    # бэкап целевой директории (там сейчас файлы с ошибками)
    backup = DST_DIR.parent.parent / "backup_buggy_java"
    if not args.dry_run and DST_DIR.exists():
        if backup.exists():
            shutil.rmtree(backup)
        shutil.copytree(DST_DIR, backup)
        print(f"Бэкап старых файлов: {backup}")

    total_repl = 0
    for src in files:
        rel = src.relative_to(SRC_DIR)  # например client/InvokerClient.java
        dst = DST_DIR / rel
        text = src.read_text(encoding="utf-8")
        n_before = len(SRG_RE.findall(text))
        out = convert(text, mapping, unresolved)
        n_after = len(SRG_RE.findall(out))
        total_repl += n_before - n_after
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(out, encoding="utf-8")
        print(f"  {rel}: SRG заменено {n_before - n_after}/{n_before}")

    print(f"\nВсего файлов: {len(files)}, всего замен SRG->Mojang: {total_repl}")
    if unresolved:
        print("НЕ РАЗРЕШЕНО (нет в словаре!):")
        for s in sorted(unresolved):
            print(f"  {s}")
        return 2

    # финальная проверка: в выводе не должно остаться ни SRG-имён, ни мусора от словаря
    leftovers = []
    for src in files:
        rel = src.relative_to(SRC_DIR)
        out = (DST_DIR / rel).read_text(encoding="utf-8") if not args.dry_run else None
        if out is None:
            continue
        for bad in SRG_RE.findall(out):
            leftovers.append((str(rel), bad))
        for line_no, line in enumerate(out.splitlines(), 1):
            if "net/minecraft" in line or " | " in line and "::" in line:
                leftovers.append((f"{rel}:{line_no}", line.strip()[:100]))
    if leftovers:
        print("ОСТАТОЧНЫЙ МУСОР В ВЫВОДЕ:")
        for where, bad in leftovers[:20]:
            print(f"  {where}: {bad}")
        return 3
    print("Все SRG-имена разрешены, мусора в выводе нет. OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())