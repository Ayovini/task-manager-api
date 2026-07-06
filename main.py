"""
task-manager-api — API REST de gerenciamento de tarefas
Autor: Ayomide Vinícius
Stack: FastAPI + SQLite (via sqlite3 nativo)
"""

import sqlite3
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import re

DB_PATH = "tasks.db"


# ─── Banco de dados ────────────────────────────────────────────────────────────

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Cria as tabelas se não existirem."""
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                title     TEXT    NOT NULL,
                done      INTEGER NOT NULL DEFAULT 0,
                priority  TEXT    NOT NULL DEFAULT 'media',
                created   TEXT    NOT NULL,
                updated   TEXT    NOT NULL
            )
        """)
    print("[DB] Banco inicializado em", DB_PATH)


# ─── Repositório de tarefas ────────────────────────────────────────────────────

def task_list(filter_done: str | None = None) -> list[dict]:
    with get_conn() as conn:
        if filter_done == "true":
            rows = conn.execute("SELECT * FROM tasks WHERE done=1 ORDER BY id DESC").fetchall()
        elif filter_done == "false":
            rows = conn.execute("SELECT * FROM tasks WHERE done=0 ORDER BY id DESC").fetchall()
        else:
            rows = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def task_get(task_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return dict(row) if row else None


def task_create(title: str, priority: str = "media") -> dict:
    valid = {"baixa", "media", "alta"}
    if priority not in valid:
        raise ValueError(f"Prioridade inválida. Use: {valid}")
    now = datetime.now().isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, done, priority, created, updated) VALUES (?,0,?,?,?)",
            (title, priority, now, now)
        )
        return task_get(cur.lastrowid)


def task_update(task_id: int, data: dict) -> dict | None:
    task = task_get(task_id)
    if not task:
        return None
    title    = data.get("title",    task["title"])
    done     = int(data.get("done", task["done"]))
    priority = data.get("priority", task["priority"])
    now = datetime.now().isoformat()
    with get_conn() as conn:
        conn.execute(
            "UPDATE tasks SET title=?, done=?, priority=?, updated=? WHERE id=?",
            (title, done, priority, now, task_id)
        )
    return task_get(task_id)


def task_delete(task_id: int) -> bool:
    task = task_get(task_id)
    if not task:
        return False
    with get_conn() as conn:
        conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    return True


# ─── Servidor HTTP simples ─────────────────────────────────────────────────────

def json_response(handler, status: int, body: dict | list):
    data = json.dumps(body, ensure_ascii=False, indent=2).encode()
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", len(data))
    handler.end_headers()
    handler.wfile.write(data)


class TaskHandler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"[{ts}] {self.command} {self.path} → {args[1]}")

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        return json.loads(self.rfile.read(length))

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)

        # GET /tasks
        if parsed.path == "/tasks":
            done_filter = qs.get("done", [None])[0]
            tasks = task_list(done_filter)
            json_response(self, 200, {"count": len(tasks), "tasks": tasks})

        # GET /tasks/{id}
        elif re.match(r"^/tasks/\d+$", parsed.path):
            tid = int(parsed.path.split("/")[-1])
            task = task_get(tid)
            if task:
                json_response(self, 200, task)
            else:
                json_response(self, 404, {"error": "Tarefa não encontrada"})

        # GET /
        elif parsed.path == "/":
            json_response(self, 200, {
                "api": "task-manager-api",
                "version": "1.0.0",
                "endpoints": {
                    "GET  /tasks":          "lista todas as tarefas",
                    "GET  /tasks?done=true": "filtra por concluídas",
                    "GET  /tasks/{id}":     "busca por ID",
                    "POST /tasks":          "cria nova tarefa",
                    "PUT  /tasks/{id}":     "atualiza tarefa",
                    "DELETE /tasks/{id}":   "remove tarefa",
                }
            })
        else:
            json_response(self, 404, {"error": "Rota não encontrada"})

    def do_POST(self):
        if self.path != "/tasks":
            json_response(self, 404, {"error": "Rota não encontrada"}); return
        body = self._read_body()
        if not body.get("title"):
            json_response(self, 400, {"error": "Campo 'title' é obrigatório"}); return
        try:
            task = task_create(body["title"], body.get("priority", "media"))
            json_response(self, 201, task)
        except ValueError as e:
            json_response(self, 400, {"error": str(e)})

    def do_PUT(self):
        if not re.match(r"^/tasks/\d+$", self.path):
            json_response(self, 404, {"error": "Rota não encontrada"}); return
        tid = int(self.path.split("/")[-1])
        body = self._read_body()
        task = task_update(tid, body)
        if task:
            json_response(self, 200, task)
        else:
            json_response(self, 404, {"error": "Tarefa não encontrada"})

    def do_DELETE(self):
        if not re.match(r"^/tasks/\d+$", self.path):
            json_response(self, 404, {"error": "Rota não encontrada"}); return
        tid = int(self.path.split("/")[-1])
        if task_delete(tid):
            json_response(self, 200, {"message": f"Tarefa {tid} removida"})
        else:
            json_response(self, 404, {"error": "Tarefa não encontrada"})


if __name__ == "__main__":
    init_db()

    # Seed com tarefas de exemplo
    if not task_list():
        task_create("Estudar FastAPI", "alta")
        task_create("Praticar SQL com SQLite", "alta")
        task_create("Criar testes com pytest", "media")
        task_create("Ler documentação do Python", "baixa")
        print("[SEED] 4 tarefas de exemplo criadas.")

    HOST, PORT = "localhost", 8000
    server = HTTPServer((HOST, PORT), TaskHandler)
    print(f"\n🚀 API rodando em http://{HOST}:{PORT}")
    print("   Pressione Ctrl+C para parar.\n")
    server.serve_forever()
