#!/usr/bin/env python3
"""
Utilitas koneksi PostgreSQL fleksibel (Aiven Cloud, PostgreSQL lokal, maupun Docker).
Mendukung mode:
- auto   : gunakan psycopg2/TCP jika DW_PASSWORD diset valid, jika tidak fallback ke
           Docker container (DW_DOCKER_CONTAINER) atau psql lokal.
- tcp    : koneksi langsung ke PostgreSQL (Aiven Cloud/lokal/Docker via port TCP + SSL).
- docker : eksekusi psql melalui container Docker (default: postgres-db).
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

CLOUD_SSL_SUFFIXES = (".aivencloud.com", ".neon.tech", ".supabase.co")


def load_env_file() -> dict[str, str]:
    env = dict(os.environ)
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            env.setdefault(k, v)
    return env


def get_db_config() -> dict[str, str]:
    env = load_env_file()
    host = env.get("DW_HOST", "localhost")
    default_ssl = "require" if host.endswith(CLOUD_SSL_SUFFIXES) else "prefer"
    return {
        "mode": env.get("DW_CONNECTION_MODE", "auto").lower(),
        "host": host,
        "port": env.get("DW_PORT", "5432"),
        "db": env.get("DW_DB", "dwbi_logistics"),
        "schema": env.get("DW_SCHEMA", "dw_logistics"),
        "user": env.get("DW_USER", "admin"),
        "password": env.get("DW_PASSWORD", ""),
        "sslmode": env.get("DW_SSLMODE", default_ssl),
        "container": env.get("DW_DOCKER_CONTAINER", "postgres-db"),
    }


def _docker_container_running(container: str) -> bool:
    if not shutil.which("docker"):
        return False
    res = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", container],
        capture_output=True,
        text=True,
    )
    return res.returncode == 0 and res.stdout.strip() == "true"


def _has_psycopg2() -> bool:
    try:
        import psycopg2  # noqa: F401
        return True
    except ImportError:
        return False


def resolve_connection_mode(cfg: dict[str, str] | None = None) -> str:
    cfg = cfg or get_db_config()
    mode = cfg["mode"]
    if mode in ("docker", "tcp", "psql"):
        return mode

    has_real_pw = bool(cfg["password"]) and cfg["password"] != "CHANGE_ME"
    if has_real_pw and _has_psycopg2():
        return "tcp"
    if _docker_container_running(cfg["container"]):
        return "docker"
    if _has_psycopg2():
        return "tcp"
    if shutil.which("psql"):
        return "psql"
    raise RuntimeError(
        "Tidak ditemukan jalur koneksi PostgreSQL aktif. "
        "Isi .env (Aiven Cloud / PostgreSQL lokal) lalu install psycopg2/psql, atau jalankan container Docker."
    )


def run_sql_query(sql: str, db: str | None = None) -> str:
    cfg = get_db_config()
    target_db = db or cfg["db"]
    mode = resolve_connection_mode(cfg)

    if mode == "docker":
        res = subprocess.run(
            ["docker", "exec", cfg["container"], "psql", "-U", cfg["user"], "-d", target_db, "-Atc", sql],
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout.strip()

    if mode == "tcp":
        import psycopg2

        conn = psycopg2.connect(
            host=cfg["host"],
            port=int(cfg["port"]),
            dbname=target_db,
            user=cfg["user"],
            password=cfg["password"],
            sslmode=cfg["sslmode"],
        )
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
                if cur.description is None:
                    return ""
                rows = cur.fetchall()
                return "\n".join("|".join("" if c is None else str(c) for c in row) for row in rows)
        finally:
            conn.close()

    # mode == "psql" (native psql CLI)
    env = os.environ.copy()
    if cfg["password"]:
        env["PGPASSWORD"] = cfg["password"]
    if cfg["sslmode"]:
        env["PGSSLMODE"] = cfg["sslmode"]
    res = subprocess.run(
        [
            "psql",
            "-h", cfg["host"],
            "-p", str(cfg["port"]),
            "-U", cfg["user"],
            "-d", target_db,
            "-Atc", sql,
        ],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )
    return res.stdout.strip()


def execute_sql_file(sql_path: Path, db: str | None = None) -> None:
    cfg = get_db_config()
    target_db = db or cfg["db"]
    mode = resolve_connection_mode(cfg)
    sql_content = sql_path.read_text(encoding="utf-8")

    if mode == "docker":
        subprocess.run(
            ["docker", "exec", "-i", cfg["container"], "psql", "-v", "ON_ERROR_STOP=1", "-U", cfg["user"], "-d", target_db],
            input=sql_content,
            text=True,
            check=True,
        )
        return

    if mode == "tcp":
        import psycopg2

        conn = psycopg2.connect(
            host=cfg["host"],
            port=int(cfg["port"]),
            dbname=target_db,
            user=cfg["user"],
            password=cfg["password"],
            sslmode=cfg["sslmode"],
        )
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                cur.execute(sql_content)
        finally:
            conn.close()
        return

    env = os.environ.copy()
    if cfg["password"]:
        env["PGPASSWORD"] = cfg["password"]
    if cfg["sslmode"]:
        env["PGSSLMODE"] = cfg["sslmode"]
    subprocess.run(
        [
            "psql",
            "-v", "ON_ERROR_STOP=1",
            "-h", cfg["host"],
            "-p", str(cfg["port"]),
            "-U", cfg["user"],
            "-d", target_db,
            "-f", str(sql_path),
        ],
        env=env,
        check=True,
    )


def ping_database() -> str:
    """Cek konektivitas PostgreSQL tanpa hardcode database 'postgres' (kompatibel Aiven defaultdb)."""
    cfg = get_db_config()
    try:
        return run_sql_query("SELECT version();", db=cfg["db"])
    except Exception:
        if cfg["db"] != "postgres":
            return run_sql_query("SELECT version();", db="postgres")
        raise


def ensure_database_exists() -> bool:
    """Pastikan database DW_DB ada. Mengembalikan True jika baru dibuat."""
    cfg = get_db_config()
    db_name = cfg["db"]
    try:
        if run_sql_query("SELECT 1;", db=db_name) == "1":
            return False
    except Exception:
        pass

    exists = run_sql_query(
        f"SELECT 1 FROM pg_database WHERE datname = '{db_name}';",
        db="postgres",
    )
    if exists == "1":
        return False
    run_sql_query(f'CREATE DATABASE "{db_name}";', db="postgres")
    return True
