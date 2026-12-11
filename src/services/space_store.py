"""Armazenamento leve estilo Dontpad para o MVP do Ressona.

Permite entrar em um espaço apenas digitando um nome (ex.: ?espaco=meu-espaco),
sem senha, sem e-mail e sem coleta de diagnóstico, com exclusão imediata
(direito de eliminação da LGPD).
"""

from __future__ import annotations

import json
import re
import os
import sqlite3
import tempfile
from contextlib import closing, contextmanager
import unicodedata
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_STORE_PATH = Path(os.getenv("RESSONA_DB_PATH", "data/ressona.sqlite3"))
LEGACY_PATH = Path(tempfile.gettempdir()) / "ressona_dontpad_spaces.json"


def normalize_space_slug(raw: str) -> str:
    """Normaliza o nome do espaço para um slug seguro (a-z, 0-9, hífen)."""
    text = (raw or "").strip().lower()
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:40]


@contextmanager
def _database(store_path):
    path = Path(store_path or DEFAULT_STORE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS spaces (name TEXT PRIMARY KEY, payload TEXT NOT NULL, expires REAL)")
        if store_path is None and LEGACY_PATH.exists():
            legacy = json.loads(LEGACY_PATH.read_text(encoding="utf-8"))
            for name, payload in legacy.items():
                db.execute("INSERT OR IGNORE INTO spaces VALUES (?, ?, NULL)", (name, json.dumps(payload)))
            db.commit()
            LEGACY_PATH.unlink(missing_ok=True)
            db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM spaces WHERE expires <= unixepoch()")
        yield db


def load_space(slug: str, store_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    clean = normalize_space_slug(slug)
    if len(clean) < 2:
        return None
    with _database(store_path) as db:
        row = db.execute("SELECT payload FROM spaces WHERE name=?", (clean,)).fetchone()
        return json.loads(row[0]) if row else None


def save_space(slug: str, payload: Dict[str, Any], store_path: Optional[Path] = None) -> str:
    clean = normalize_space_slug(slug)
    if len(clean) < 2:
        raise ValueError("Escolha um nome de espaço com pelo menos 2 letras ou números.")
    days = max(0, int(os.getenv("RESSONA_TTL_DAYS", "0")))
    with _database(store_path) as db:
        db.execute(
            "INSERT OR REPLACE INTO spaces VALUES (?, ?, CASE WHEN ? > 0 THEN unixepoch() + ? END)",
            (clean, json.dumps(payload, ensure_ascii=False), days, days * 86400),
        )
    return clean


def delete_space(slug: str, store_path: Optional[Path] = None) -> bool:
    with _database(store_path) as db:
        return db.execute("DELETE FROM spaces WHERE name=?", (normalize_space_slug(slug),)).rowcount > 0
