"""Conexões com APIs públicas e abertas (sem chave privada).

Integra OpenStreetMap Nominatim (geocodificação) e Overpass API (busca de
refúgios calmos reais como bibliotecas, parques, praças e jardins públicos)
para apoiar o Modo Pausa com conforto sensorial.
"""

from __future__ import annotations

import json
import math
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import List, Optional, Tuple

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "RessonaNeuroinclusiveApp/1.0 (https://github.com/SouBeatrizKaroline/Demo_Ressona)"


@dataclass(frozen=True)
class CalmRefuge:
    """Local público calmo retornado pela Overpass API (OpenStreetMap)."""

    name: str
    category: str
    distance_m: int
    lat: float
    lon: float
    osm_url: str


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    """Calcula a distância aproximada em metros entre duas coordenadas."""
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return int(round(2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))))


def geocode_place(query: str, timeout: int = 8) -> Optional[Tuple[float, float, str]]:
    """Consulta a API pública Nominatim (OpenStreetMap) para obter latitude e longitude."""
    clean = (query or "").strip()
    if not clean:
        return None

    params = urllib.parse.urlencode(
        {"q": clean, "format": "json", "limit": 1, "accept-language": "pt-BR"}
    )
    req = urllib.request.Request(
        f"{NOMINATIM_URL}?{params}",
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if not data:
            return None
        first = data[0]
        return (
            float(first["lat"]),
            float(first["lon"]),
            str(first.get("display_name", clean)),
        )
    except Exception:
        return None


def find_calm_refuges(
    lat: float, lon: float, radius_m: int = 1800, limit: int = 6, timeout: int = 10
) -> List[CalmRefuge]:
    """Busca bibliotecas, parques, praças e jardins públicos via Overpass API aberta."""
    radius = max(300, min(4000, int(radius_m)))
    overpass_query = (
        f"[out:json][timeout:8];"
        f"("
        f'node["amenity"="library"](around:{radius},{lat},{lon});'
        f'way["amenity"="library"](around:{radius},{lat},{lon});'
        f'node["leisure"~"park|garden"](around:{radius},{lat},{lon});'
        f'way["leisure"~"park|garden"](around:{radius},{lat},{lon});'
        f");"
        f"out center 25;"
    )
    body = urllib.parse.urlencode({"data": overpass_query}).encode("utf-8")
    req = urllib.request.Request(
        OVERPASS_URL,
        data=body,
        headers={"User-Agent": USER_AGENT, "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return []

    refuges: List[CalmRefuge] = []
    seen_names = set()
    category_map = {
        "library": "Biblioteca pública",
        "park": "Parque ou praça",
        "garden": "Jardim",
    }

    for el in payload.get("elements", []):
        tags = el.get("tags") or {}
        name = str(tags.get("name", "")).strip()
        if not name or name.lower() in seen_names:
            continue
        el_lat = el.get("lat") or (el.get("center") or {}).get("lat")
        el_lon = el.get("lon") or (el.get("center") or {}).get("lon")
        if el_lat is None or el_lon is None:
            continue
        raw_cat = tags.get("amenity") or tags.get("leisure") or "park"
        category = category_map.get(raw_cat, "Espaço calmo")
        dist = haversine_meters(lat, lon, float(el_lat), float(el_lon))
        seen_names.add(name.lower())
        refuges.append(
            CalmRefuge(
                name=name,
                category=category,
                distance_m=dist,
                lat=float(el_lat),
                lon=float(el_lon),
                osm_url=f"https://www.openstreetmap.org/?mlat={el_lat}&mlon={el_lon}#map=17/{el_lat}/{el_lon}",
            )
        )

    refuges.sort(key=lambda item: item.distance_m)
    return refuges[: max(1, int(limit))]
