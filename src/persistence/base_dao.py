"""Shared DB helpers. Placeholders are '?'. Only the persistence layer may use SQL."""
import threading
from contextlib import closing, contextmanager

from src.persistence.connection import get_connection

_state = threading.local()


def _active_conn():
    return getattr(_state, "conn", None)


def query(sql, params=(), one=False):
    """Run a SELECT. Returns a list of dicts, or one dict / None when one=True."""
    conn = _active_conn()
    if conn is not None:  # inside transaction(): reuse its connection
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    else:
        with closing(get_connection()) as c:
            rows = [dict(r) for r in c.execute(sql, params).fetchall()]
    if one:
        return rows[0] if rows else None
    return rows


def execute_write(sql, params=()):
    """Run INSERT/UPDATE/DELETE. Returns (affected_rows, last_insert_id)."""
    conn = _active_conn()
    if conn is not None:  # commit/rollback is decided by transaction()
        cur = conn.execute(sql, params)
        return cur.rowcount, cur.lastrowid
    with closing(get_connection()) as c:
        cur = c.execute(sql, params)  # autocommit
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
        conn.execute("BEGIN IMMEDIATE")  # take the write lock before checking seats
        yield
        conn.execute("COMMIT")
    except BaseException:
        try:
            conn.execute("ROLLBACK")
        except Exception:
            pass
        raise
    finally:
        _state.conn = None
        conn.close()
