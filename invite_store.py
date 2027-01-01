"""친구 궁합 초대 저장소(30일 보관).

저장하는 것: 초대한 사람의 계산된 기둥(pillars)과 오행 개수, 언어, 띠/원소 키, 무작위 번호 2개(초대용·내 결과용).
친구가 입력한 생년월일·기둥은 저장하지 않는다. 친구별로는 (띠, 원소, 패턴 이름, 개수) 요약만 저장한다.
DATABASE_URL이 있으면 Postgres, 없으면 메모리(테스트·로컬).
"""
import json
import threading
import time

import orders_store

TTL_SECONDS = 30 * 24 * 3600
MAX_MATCHES = 20

_MEM = {}  # invite_token -> {"owner": str, "calc": dict, "lang": str, "animal": int, "element": str, "created": float, "matches": [dict]}
_LOCK = threading.Lock()
_schema_ready = False


def _ensure(conn):
    global _schema_ready
    if _schema_ready:
        return
    with conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS invites ("
            "invite_token TEXT PRIMARY KEY, owner_token TEXT UNIQUE NOT NULL, calc JSONB NOT NULL, "
            "lang TEXT NOT NULL, animal INTEGER NOT NULL, element TEXT NOT NULL, "
            "created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS invite_matches ("
            "id SERIAL PRIMARY KEY, invite_token TEXT NOT NULL REFERENCES invites(invite_token) ON DELETE CASCADE, "
            "data JSONB NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
    _schema_ready = True


def _row_to_invite(row):
    return {"invite": row[0], "owner": row[1], "calc": row[2] if isinstance(row[2], dict) else json.loads(row[2]),
            "lang": row[3], "animal": row[4], "element": row[5]}


def sweep():
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute("DELETE FROM invites WHERE created_at < now() - (%s || ' seconds')::interval", (TTL_SECONDS,))
        finally:
            conn.close()
        return
    cutoff = time.time() - TTL_SECONDS
    with _LOCK:
        for t in [t for t, v in _MEM.items() if v["created"] < cutoff]:
            _MEM.pop(t, None)


def create(invite_token, owner_token, calc, lang, animal, element):
    calc = {"pillars": calc["pillars"], "element_counts": calc["element_counts"]}
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO invites (invite_token, owner_token, calc, lang, animal, element) VALUES (%s,%s,%s,%s,%s,%s)",
                    (invite_token, owner_token, json.dumps(calc), lang, int(animal), element))
        finally:
            conn.close()
        return
    with _LOCK:
        _MEM[invite_token] = {"owner": owner_token, "calc": calc, "lang": lang, "animal": int(animal),
                              "element": element, "created": time.time(), "matches": []}


def get_by_invite(invite_token):
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT invite_token, owner_token, calc, lang, animal, element FROM invites "
                    "WHERE invite_token=%s AND created_at > now() - (%s || ' seconds')::interval", (invite_token, TTL_SECONDS))
                row = cur.fetchone()
            return _row_to_invite(row) if row else None
        finally:
            conn.close()
    with _LOCK:
        v = _MEM.get(invite_token)
        if not v or v["created"] < time.time() - TTL_SECONDS:
            return None
        return {"invite": invite_token, "owner": v["owner"], "calc": v["calc"], "lang": v["lang"],
                "animal": v["animal"], "element": v["element"]}


def get_by_owner(owner_token):
    """(초대 정보, 친구 요약 목록) 또는 None."""
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT invite_token, owner_token, calc, lang, animal, element FROM invites "
                    "WHERE owner_token=%s AND created_at > now() - (%s || ' seconds')::interval", (owner_token, TTL_SECONDS))
                row = cur.fetchone()
                if not row:
                    return None
                inv = _row_to_invite(row)
                cur.execute("SELECT data FROM invite_matches WHERE invite_token=%s ORDER BY id DESC", (inv["invite"],))
                ms = [r[0] if isinstance(r[0], dict) else json.loads(r[0]) for r in cur.fetchall()]
            return inv, ms
        finally:
            conn.close()
    with _LOCK:
        for t, v in _MEM.items():
            if v["owner"] == owner_token and v["created"] >= time.time() - TTL_SECONDS:
                inv = {"invite": t, "owner": owner_token, "calc": v["calc"], "lang": v["lang"],
                       "animal": v["animal"], "element": v["element"]}
                return inv, list(reversed(v["matches"]))
    return None


def add_match(invite_token, data):
    """친구 요약 1건 추가. 한도(MAX_MATCHES)를 넘으면 False."""
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM invite_matches WHERE invite_token=%s", (invite_token,))
                if cur.fetchone()[0] >= MAX_MATCHES:
                    return False
                cur.execute("INSERT INTO invite_matches (invite_token, data) VALUES (%s,%s)", (invite_token, json.dumps(data)))
            return True
        finally:
            conn.close()
    with _LOCK:
        v = _MEM.get(invite_token)
        if not v or len(v["matches"]) >= MAX_MATCHES:
            return False
        v["matches"].append(data)
        return True


def match_count(invite_token):
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM invite_matches WHERE invite_token=%s", (invite_token,))
                return cur.fetchone()[0]
        finally:
            conn.close()
    with _LOCK:
        v = _MEM.get(invite_token)
        return len(v["matches"]) if v else 0


def delete_by_owner(owner_token):
    if orders_store._use_db():
        conn = orders_store._get_conn()
        try:
            _ensure(conn)
            with conn.cursor() as cur:
                cur.execute("DELETE FROM invites WHERE owner_token=%s", (owner_token,))
                return cur.rowcount > 0
        finally:
            conn.close()
    with _LOCK:
        for t in [t for t, v in _MEM.items() if v["owner"] == owner_token]:
            _MEM.pop(t, None)
            return True
    return False


def reset_for_tests():
    with _LOCK:
        _MEM.clear()
