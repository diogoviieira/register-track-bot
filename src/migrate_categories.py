#!/usr/bin/env python3
"""
Passa os registos antigos para as categorias novas.

    python src/migrate_categories.py            só simula, não escreve nada
    python src/migrate_categories.py --apply    faz uma cópia da base e escreve

Para o bot antes de usar --apply.
"""
import argparse
import math
import os
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from categories import (
    INCOME_CATEGORY,
    INVEST_CATEGORY,
    LEGACY_MAP,
    LEGACY_SUBSCRIPTIONS,
    SUBCATEGORIES,
    flatten,
    fold,
    match_subscription,
)

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "finance_tracker.db"
TABLES = ("expenses", "incomes", "investments")

FOLDED_MAP = {(cat, fold(sub)): (cat, sub) for cat, sub in LEGACY_MAP}
# Quantos nomes antigos diferentes se juntam em cada nome novo
SOURCES_PER_TARGET = Counter(new for new, _ in {(new, old[1]) for old, new in LEGACY_MAP.items()})
# Categoria nova de cada categoria antiga, para saber quando um registo muda de grupo
HOME_CATEGORY = {
    "Home": "Casa", "Car": "Carro", "Lazer": "Lazer", "Travel": "Viagens",
    "Needs": "Necessidades", "Health": "Saúde", "Others": "Outros",
    INCOME_CATEGORY: INCOME_CATEGORY, INVEST_CATEGORY: INVEST_CATEGORY,
}


def convert(category: str, subcategory: str):
    """Devolve (categoria, subcategoria, nome antigo a guardar) ou None se não houver correspondência."""
    if category == LEGACY_SUBSCRIPTIONS:
        return "Subscrições", match_subscription(subcategory) or subcategory, None

    # Já está na estrutura nova (as subscrições aceitam qualquer nome)
    if category == "Subscrições" or subcategory in flatten(SUBCATEGORIES.get(category, [])):
        return category, subcategory, None

    old = FOLDED_MAP.get((category, fold(subcategory)))
    if old is None:
        return None

    new = LEGACY_MAP[old]
    label = None
    if SOURCES_PER_TARGET[new] > 1:
        label = old[1] if HOME_CATEGORY[old[0]] == new[0] else f"{old[0]}/{old[1]}"
    return new[0], new[1], label


def add_label(description: str, label: str) -> str:
    """Põe o nome antigo no início da descrição."""
    if not description or description == "N/A":
        return f"[{label}]"
    return f"[{label}] {description}"


def build_plan(conn):
    """Calcula as alterações sem escrever nada."""
    updates, changes, unmatched = [], Counter(), Counter()
    for table in TABLES:
        rows = conn.execute(f"SELECT id, category, subcategory, description FROM {table} ORDER BY id")
        for row_id, category, subcategory, description in rows:
            result = convert(category, subcategory)
            if result is None:
                unmatched[(table, category, subcategory)] += 1
                continue
            new_category, new_subcategory, label = result
            if (new_category, new_subcategory) == (category, subcategory):
                continue
            new_description = add_label(description, label) if label else description
            updates.append((table, new_category, new_subcategory, new_description, row_id))
            changes[(table, category, subcategory, new_category, new_subcategory, label)] += 1
    return updates, changes, unmatched


def snapshot(conn):
    """Número de registos e soma dos valores de cada tabela."""
    result = {}
    for table in TABLES:
        amounts = [row[0] for row in conn.execute(f"SELECT amount FROM {table}")]
        result[table] = (len(amounts), math.fsum(amounts))
    return result


def print_plan(changes, unmatched, totals):
    for table in TABLES:
        print(f"\n{table}: {totals[table][0]} registos")
        lines = [(key, n) for key, n in sorted(changes.items(), key=lambda item: str(item[0])) if key[0] == table]
        for (_, cat, sub, new_cat, new_sub, label), count in lines:
            note = f"   (descrição começa por [{label}])" if label else ""
            print(f"  {count:>5}  {cat} > {sub}  ->  {new_cat} > {new_sub}{note}")
        if not lines:
            print("         nada a mudar")

    print("\nSem correspondência (ficam como estão):")
    for (table, cat, sub), count in sorted(unmatched.items()):
        print(f"  {count:>5}  {table}: {cat} > {sub}")
    if not unmatched:
        print("         nenhum")


def make_backup(db_path: Path, expected) -> Path:
    """Copia a base pela API de backup do SQLite e confirma a cópia."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = db_path.with_name(f"{db_path.stem}-antes-categorias-{stamp}.db")
    # Uma base tem dados pessoais: só o dono a pode ler
    os.close(os.open(backup_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    source = sqlite3.connect(db_path)
    target = sqlite3.connect(backup_path)
    try:
        source.backup(target)
        if target.execute("PRAGMA integrity_check").fetchone()[0] != "ok" or snapshot(target) != expected:
            raise RuntimeError("a cópia de segurança não ficou igual à base")
    finally:
        target.close()
        source.close()
    return backup_path


def apply_migration(conn, db_path: Path) -> int:
    """Escreve tudo numa única transação, ou nada."""
    conn.execute("BEGIN IMMEDIATE")  # ninguém mais escreve entre a cópia e o fim
    try:
        before = snapshot(conn)
        updates, changes, unmatched = build_plan(conn)
        print_plan(changes, unmatched, before)
        if not updates:
            conn.execute("ROLLBACK")
            print("\nNada a mudar. A base não foi alterada.")
            return 0

        print(f"\nCópia de segurança: {make_backup(db_path, before)}")
        for table, *values in updates:
            cursor = conn.execute(
                f"UPDATE {table} SET category = ?, subcategory = ?, description = ? WHERE id = ?", values
            )
            if cursor.rowcount != 1:
                raise RuntimeError(f"{table}: um registo não foi atualizado como esperado")

        if snapshot(conn) != before:
            raise RuntimeError("o número de registos ou a soma dos valores mudou")
        if build_plan(conn)[0]:
            raise RuntimeError("ainda ficaram registos por migrar")
        conn.execute("COMMIT")
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise

    print(f"\nFeito: {len(updates)} registos alterados. Contagens e somas iguais em todas as tabelas.")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Migra os registos antigos para as categorias novas.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="caminho da base de dados")
    parser.add_argument("--apply", action="store_true", help="escreve as alterações (por omissão só simula)")
    args = parser.parse_args(argv)

    if not args.db.is_file():
        print(f"Erro: não encontrei a base de dados {args.db}", file=sys.stderr)
        return 1

    mode = "rw" if args.apply else "ro"
    conn = None
    try:
        conn = sqlite3.connect(f"{args.db.resolve().as_uri()}?mode={mode}", uri=True, isolation_level=None)
        if args.apply:
            return apply_migration(conn, args.db.resolve())
        updates, changes, unmatched = build_plan(conn)
        print("SIMULAÇÃO: nada é escrito.")
        print_plan(changes, unmatched, snapshot(conn))
        print(f"\n{len(updates)} registos mudariam. Para escrever, usa --apply.")
        return 0
    except (sqlite3.Error, OSError, RuntimeError) as error:
        print(f"\nErro: {error}. A base não foi alterada.", file=sys.stderr)
        return 1
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
