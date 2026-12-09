"""Shared DB helpers. Placeholders are '?'. Only the persistence layer may use SQL.

Funciona con SQLite y MySQL (según DB_ENGINE): los '?' se traducen a '%s' en MySQL.
"""
import os
import threading
from contextlib import closing, contextmanager

from src.persistence.connection import get_connection

_state = threading.local()


def _is_mysql():
    return os.getenv("DB_ENGINE", "sqlite").lower() == "mysql"


def _run(conn, sql, params=()):
    """Ejecuta una sentencia y devuelve un cursor (con rowcount y lastrowid)."""
    if _is_mysql():
        cur = conn.cursor()
        cur.execute(sql.replace("?", "%s"), params)
        return cur
    return conn.execute(sql, params)


def _active_conn():
    return getattr(_state, "conn", None)


def query(sql, params=(), one=False):
    """Run a SELECT. Returns a list of dicts, or one dict / None when one=True."""
    conn = _active_conn()
    if conn is not None:  # inside transaction(): reuse its connection
        rows = [dict(r) for r in _run(conn, sql, params).fetchall()]
    else:
        with closing(get_connection()) as c:
            rows = [dict(r) for r in _run(c, sql, params).fetchall()]
    if one:
        return rows[0] if rows else None
    return rows


def execute_write(sql, params=()):
    """Run INSERT/UPDATE/DELETE. Returns (affected_rows, last_insert_id)."""
    conn = _active_conn()
    if conn is not None:  # commit/rollback is decided by transaction()
        cur = _run(conn, sql, params)
        return cur.rowcount, cur.lastrowid
    with closing(get_connection()) as c:
        cur = _run(c, sql, params)  # autocommit
        return cur.rowcount, cur.lastrowid


@contextmanager
def transaction():
    """Atomic block: every query/execute_write inside shares one connection."""
    if _active_conn() is not None:  # nested: join the outer transaction
        yield
        return
    conn = get_connection()
    _state.conn = conn
    try:
        # SQLite toma el bloqueo de escritura de inmediato; MySQL inicia una transacción normal.
        _run(conn, "START TRANSACTION" if _is_mysql() else "BEGIN IMMEDIATE")
        yield
        _run(conn, "COMMIT")
    except BaseException:
        try:
            _run(conn, "ROLLBACK")
        except Exception:
            pass
        raise
    finally:
        _state.conn = None
        conn.close()
