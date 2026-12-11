"""Armazenamento leve estilo Dontpad para o MVP do Ressona.

Permite entrar em um espaço apenas digitando um nome (ex.: ?espaco=meu-espaco),
sem senha, sem e-mail e sem coleta de diagnóstico, com exclusão imediata
(direito de eliminação da LGPD).
"""

from __future__ import annotations

import json
import re
import tempfile
import unicodedata
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_STORE_PATH = Path(tempfile.gettempdir()) / "ressona_dontpad_spaces.json"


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


def _read_all(store_path: Path) -> Dict[str, Dict[str, Any]]:
    if not store_path.exists():
        return {}
    try:
        raw = store_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_all(store_path: Path, data: Dict[str, Dict[str, Any]]) -> None:
    store_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = store_path.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp_path.replace(store_path)


def load_space(
    slug: str, store_path: Optional[Path] = None
) -> Optional[Dict[str, Any]]:
    """Carrega os dados salvos de um espaço estilo Dontpad, se existir."""
    clean = normalize_space_slug(slug)
    if len(clean) < 2:
        return None
    path = store_path or DEFAULT_STORE_PATH
    all_spaces = _read_all(path)
    entry = all_spaces.get(clean)
    return entry if isinstance(entry, dict) else None


def save_space(
    slug: str, payload: Dict[str, Any], store_path: Optional[Path] = None
) -> str:
    """Salva ou atualiza um espaço estilo Dontpad e retorna o slug normalizado."""
    clean = normalize_space_slug(slug)
    if len(clean) < 2:
        raise ValueError("Escolha um nome de espaço com pelo menos 2 letras ou números.")
    path = store_path or DEFAULT_STORE_PATH
    all_spaces = _read_all(path)
    all_spaces[clean] = payload
    _write_all(path, all_spaces)
    return clean


def delete_space(slug: str, store_path: Optional[Path] = None) -> bool:
    """Exclui permanentemente um espaço salvo (LGPD)."""
    clean = normalize_space_slug(slug)
    if not clean:
        return False
    path = store_path or DEFAULT_STORE_PATH
    all_spaces = _read_all(path)
    if clean not in all_spaces:
        return False
    del all_spaces[clean]
    _write_all(path, all_spaces)
    return True
