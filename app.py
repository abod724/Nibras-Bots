import os, hmac, uuid
from flask import Flask, request, jsonify
from psycopg_pool import ConnectionPool
from psycopg.types.json import Jsonb
from psycopg.rows import dict_row
from psycopg.errors import UniqueViolation

key = os.environ["GAME_DB_KEY"]
if len(key) < 32:
    raise RuntimeError("GAME_DB_KEY must have at least 32 characters")
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 65536
pool = ConnectionPool("", min_size=0, max_size=5, timeout=5, kwargs={"row_factory":dict_row,"options":"-c statement_timeout=5000"}, open=True)

@app.before_request
def authenticate():
    if not hmac.compare_digest(request.headers.get("Authorization","").encode(), ("Bearer "+key).encode()):
        return jsonify(error="unauthorized"), 401

@app.get("/health")
def health():
    with pool.connection() as c:
        c.execute("SELECT 1")
    return jsonify(database="connected")

@app.route("/v1/<kind>/<uuid:record_id>", methods=["GET","POST","PUT","DELETE"])
def record(kind, record_id):
    if kind not in ("players","rooms"):
        return jsonify(error="not_found"),404
    with pool.connection() as c:
        if request.method == "GET":
            row=c.execute("SELECT * FROM game.records WHERE kind=%s AND id=%s",(kind,record_id)).fetchone()
        elif request.method == "POST":
            data=request.get_json()
            if not isinstance(data,dict):
                return jsonify(error="object_required"),400
            try:
                row=c.execute("INSERT INTO game.records(kind,id,data) VALUES (%s,%s,%s) RETURNING *",(kind,record_id,Jsonb(data))).fetchone()
            except UniqueViolation:
                c.rollback()
                return jsonify(error="already_exists"),409
            return jsonify(row),201
        else:
            try:
                version=int(request.headers.get("If-Match",""))
                if version < 1: raise ValueError()
            except ValueError:
                return jsonify(error="version_required"),428
            if request.method == "PUT":
                data=request.get_json()
                if not isinstance(data,dict):
                    return jsonify(error="object_required"),400
                row=c.execute("UPDATE game.records SET data=%s,version=version+1,updated_at=now() WHERE kind=%s AND id=%s AND version=%s RETURNING *",(Jsonb(data),kind,record_id,version)).fetchone()
            else:
                row=c.execute("DELETE FROM game.records WHERE kind=%s AND id=%s AND version=%s RETURNING id",(kind,record_id,version)).fetchone()
            if row is None:
                return jsonify(error="missing_or_version_conflict"),409
        return (jsonify(row),200) if row else (jsonify(error="not_found"),404)

@app.errorhandler(500)
def internal_error(e):
    return jsonify(error="internal_error"),500
