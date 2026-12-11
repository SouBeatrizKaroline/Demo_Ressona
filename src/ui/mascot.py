"""Mascote Onda: guia visual fofa, calma e literal em SVG com animações suaves opcionais.

Respeita o conforto sensorial de pessoas com TEA e neurodivergentes:
animações lentas e suaves só são ativadas quando o usuário opta por elas,
sem qualquer efeito piscante ou brusco.
"""

from __future__ import annotations

import html
from typing import Dict

MOOD_EYES: Dict[str, str] = {
    "acolhedor": (
        '<path d="M40 53 Q44 57 48 53" fill="none" stroke="#1E4A46" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M62 53 Q66 57 70 53" fill="none" stroke="#1E4A46" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M51 60 Q55 64 59 60" fill="none" stroke="#1E4A46" stroke-width="2.5" stroke-linecap="round"/>'
    ),
    "focado": (
        '<circle cx="44" cy="53" r="3.1" fill="#1E4A46"/>'
        '<circle cx="66" cy="53" r="3.1" fill="#1E4A46"/>'
        '<circle cx="45.2" cy="51.8" r="1.0" fill="#FFFFFF"/>'
        '<circle cx="67.2" cy="51.8" r="1.0" fill="#FFFFFF"/>'
        '<path d="M51 61 Q55 63.5 59 61" fill="none" stroke="#1E4A46" stroke-width="2.4" stroke-linecap="round"/>'
    ),
    "sintonia": (
        '<path d="M40 54 Q44 49 48 54" fill="none" stroke="#1E4A46" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M62 54 Q66 49 70 54" fill="none" stroke="#1E4A46" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M49 60 Q55 66 61 60" fill="none" stroke="#1E4A46" stroke-width="2.6" stroke-linecap="round"/>'
    ),
    "pausa": (
        '<path d="M40 54 Q44 57 48 54" fill="none" stroke="#1E4A46" stroke-width="2.5" stroke-linecap="round"/>'
        '<path d="M62 54 Q66 57 70 54" fill="none" stroke="#1E4A46" stroke-width="2.5" stroke-linecap="round"/>'
        '<circle cx="55" cy="61.5" r="2.2" fill="#1E4A46" opacity="0.75"/>'
    ),
}


def render_onda_svg(
    mood: str = "acolhedor", size: int = 72, animated: bool = False
) -> str:
    """Retorna o SVG acessível da mascote Onda com expressão e movimento suave opcional."""
    face = MOOD_EYES.get(mood, MOOD_EYES["acolhedor"])
    body_class = ""
    star_class = ""
    if animated:
        body_class = "onda-breathe" if mood == "pausa" else "onda-float"
        star_class = "onda-star-glow"

    return f"""
<svg class="{body_class}" width="{size}" height="{size}" viewBox="0 0 110 110" role="img" aria-label="Onda, mascote do Ressona" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="55" cy="67" rx="44" ry="15" transform="rotate(-14 55 67)" fill="none" stroke="#5A879C" stroke-width="2.4" opacity="0.8"/>
  <path d="M55 16 C48 26, 31 39, 31 58 C23 63, 21 76, 30 84 C36 89, 44 88, 48 86 C52 91, 61 91, 66 86 C71 89, 80 88, 84 82 C91 74, 88 61, 79 57 C79 39, 63 26, 55 16 Z" fill="#6EA398"/>
  <ellipse cx="38" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.85"/>
  <ellipse cx="72" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.85"/>
  {face}
  <path class="{star_class}" d="M89 43 L91.2 48.8 L97 51 L91.2 53.2 L89 59 L86.8 53.2 L81 51 L86.8 48.8 Z" fill="#C48A2C"/>
</svg>
""".strip()


def render_onda_guide(
    title: str, message: str, mood: str = "acolhedor", animated: bool = False
) -> str:
    """Gera o cartão acolhedor da mascote Onda guiando o usuário passo a passo."""
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    svg = render_onda_svg(mood=mood, size=68, animated=animated)
    return f"""
<div class="onda-card">
  <div class="onda-avatar">{svg}</div>
  <div class="onda-copy">
    <div class="onda-title">{safe_title}</div>
    <div class="onda-text">{safe_msg}</div>
  </div>
</div>
""".strip()
