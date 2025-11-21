"""Table administration helpers for developer UI."""
from __future__ import annotations

import re
from typing import Any, Dict, List

TEXT_TYPES = {
    "char",
    "varchar",
    "text",
    "tinytext",
    "mediumtext",
    "longtext",
    "enum",
    "set",
}


class TableAdmin:
    @staticmethod
    def _sanitize_table(table: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_]+", table):
            raise ValueError("Invalid table name")
        return table

    @staticmethod
    def _current_schema(db) -> str:
        with db.cursor() as cur:
            cur.execute("SELECT DATABASE() AS dbname;")
            row = cur.fetchone()
            if not row or not row.get("dbname"):
                raise ValueError("No database selected")
            return row["dbname"]

    @staticmethod
    def list_tables(db) -> List[str]:
        schema = TableAdmin._current_schema(db)
        sql = (
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema=%s AND table_type='BASE TABLE' ORDER BY table_name"
        )
        try:
            with db.cursor() as cur:
                cur.execute(sql, (schema,))
                rows = cur.fetchall()
            names = [row.get("table_name") or row.get("TABLE_NAME") for row in rows]
            names = [name for name in names if name]
            if names:
                return names
        except Exception:
            # Fall back to SHOW FULL TABLES when information_schema is restricted.
            pass

        with db.cursor() as cur:
            cur.execute("SHOW FULL TABLES WHERE Table_type='BASE TABLE'")
            rows = cur.fetchall()

        names: List[str] = []
        for row in rows:
            table_name = None
            for key, value in row.items():
                if key.lower().startswith("tables_in"):
                    table_name = value
                    break
            if table_name:
                names.append(table_name)
        names.sort()
        return names

    @staticmethod
    def describe_table(db, table: str) -> List[Dict[str, Any]]:
        table = TableAdmin._sanitize_table(table)
        schema = TableAdmin._current_schema(db)
        sql = (
            "SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_DEFAULT "
            "FROM information_schema.columns "
            "WHERE table_schema=%s AND table_name=%s "
            "ORDER BY ORDINAL_POSITION"
        )
        try:
            with db.cursor() as cur:
                cur.execute(sql, (schema, table))
                rows = cur.fetchall()
            if rows:
                return rows
        except Exception:
            pass

        describe_sql = f"DESCRIBE `{table}`"
        with db.cursor() as cur:
            cur.execute(describe_sql)
            rows = cur.fetchall()
        if not rows:
            raise ValueError(f"Table '{table}' not found")

        normalized: List[Dict[str, Any]] = []
        for row in rows:
            data_type = row.get("Type", "")
            base_type = data_type.split("(", 1)[0].strip().lower()
            normalized.append(
                {
                    "COLUMN_NAME": row.get("Field"),
                    "DATA_TYPE": base_type,
                    "IS_NULLABLE": "YES" if str(row.get("Null", "")).upper() == "YES" else "NO",
                    "COLUMN_KEY": row.get("Key", ""),
                    "COLUMN_DEFAULT": row.get("Default"),
                }
            )
        return normalized

    @staticmethod
    def _primary_keys(columns: List[Dict[str, Any]]) -> List[str]:
        return [col["COLUMN_NAME"] for col in columns if col["COLUMN_KEY"] == "PRI"]

    @staticmethod
    def fetch_table_data(db, table: str, search: str | None = None, limit: int = 100, offset: int = 0):
        table = TableAdmin._sanitize_table(table)
        columns = TableAdmin.describe_table(db, table)
        sql = f"SELECT * FROM `{table}`"
        params: List[Any] = []
        if search:
            text_columns = [col["COLUMN_NAME"] for col in columns if col["DATA_TYPE"].lower() in TEXT_TYPES]
            if text_columns:
                like_clauses = [f"`{col}` LIKE %s" for col in text_columns]
                sql += " WHERE " + " OR ".join(like_clauses)
                params.extend([f"%{search}%" for _ in text_columns])
        sql += " LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        with db.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    @staticmethod
    def insert_row(db, table: str, values: Dict[str, Any]):
        table = TableAdmin._sanitize_table(table)
        if not values:
            raise ValueError("No values provided")
        columns_meta = TableAdmin.describe_table(db, table)
        valid_cols = {col["COLUMN_NAME"] for col in columns_meta}
        cols = [c for c in values if c in valid_cols]
        if not cols:
            raise ValueError("No valid columns to insert")
        placeholders = ",".join(["%s"] * len(cols))
        col_clause = ",".join(f"`{c}`" for c in cols)
        sql = f"INSERT INTO `{table}` ({col_clause}) VALUES ({placeholders})"
        with db.cursor() as cur:
            cur.execute(sql, [values[c] for c in cols])
        db.commit()

    @staticmethod
    def update_row(db, table: str, pk_values: Dict[str, Any], new_values: Dict[str, Any]):
        table = TableAdmin._sanitize_table(table)
        columns = TableAdmin.describe_table(db, table)
        pk_cols = TableAdmin._primary_keys(columns)
        if not pk_cols:
            raise ValueError("Table has no primary key")
        if not all(pk in pk_values for pk in pk_cols):
            raise ValueError("Missing primary key values")
        valid_cols = {col["COLUMN_NAME"] for col in columns}
        set_items = [(col, new_values[col]) for col in new_values if col in valid_cols and col not in pk_cols]
        if not set_items:
            return
        set_clause = ", ".join(f"`{col}`=%s" for col, _ in set_items)
        where_clause = " AND ".join(f"`{pk}`=%s" for pk in pk_cols)
        params = [val for _, val in set_items] + [pk_values[pk] for pk in pk_cols]
        sql = f"UPDATE `{table}` SET {set_clause} WHERE {where_clause}"
        with db.cursor() as cur:
            cur.execute(sql, params)
        db.commit()

    @staticmethod
    def delete_row(db, table: str, pk_values: Dict[str, Any]):
        table = TableAdmin._sanitize_table(table)
        columns = TableAdmin.describe_table(db, table)
        pk_cols = TableAdmin._primary_keys(columns)
        if not pk_cols:
            raise ValueError("Table has no primary key")
        if not all(pk in pk_values for pk in pk_cols):
            raise ValueError("Missing primary key values")
        where_clause = " AND ".join(f"`{pk}`=%s" for pk in pk_cols)
        sql = f"DELETE FROM `{table}` WHERE {where_clause}"
        with db.cursor() as cur:
            cur.execute(sql, [pk_values[pk] for pk in pk_cols])
        db.commit()

    @staticmethod
    def global_search(db, term: str, limit_per_column: int = 5, overall_limit: int = 50):
        term = term.strip()
        if not term:
            return []
        results = []
        tables = TableAdmin.list_tables(db)
        for table in tables:
            columns = TableAdmin.describe_table(db, table)
            pk_cols = TableAdmin._primary_keys(columns)
            if not pk_cols:
                continue
            text_columns = [col for col in columns if col["DATA_TYPE"].lower() in TEXT_TYPES]
            for col in text_columns:
                if len(results) >= overall_limit:
                    return results
                select_cols = pk_cols + [col["COLUMN_NAME"]]
                col_clause = ",".join(f"`{c}`" for c in select_cols)
                sql = f"SELECT {col_clause} FROM `{table}` WHERE `{col['COLUMN_NAME']}` LIKE %s LIMIT %s"
                with db.cursor() as cur:
                    cur.execute(sql, (f"%{term}%", limit_per_column))
                    rows = cur.fetchall()
                    for row in rows:
                        pk_repr = ", ".join(f"{pk}={row[pk]}" for pk in pk_cols)
                        results.append(
                            {
                                "Table": table,
                                "Column": col["COLUMN_NAME"],
                                "Value": row[col["COLUMN_NAME"]],
                                "PrimaryKey": pk_repr,
                            }
                        )
                        if len(results) >= overall_limit:
                            return results
        return results
