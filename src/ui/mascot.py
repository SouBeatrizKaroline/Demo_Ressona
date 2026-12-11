"""Mascote Onda: companheira flutuante e interativa em SVG.

A Onda acompanha o usuário discretamente no canto da tela, reagindo ao nível
de energia, ao check-in emocional, às dicas práticas e às frases prontas de
limite saudável, com animações suaves opcionais e zero efeitos piscantes.
"""

from __future__ import annotations

import html
from typing import Dict, Tuple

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

ONDA_TIPS = (
    "Pedir o horário exato e o que precisa estar pronto evita horas de dúvida.",
    "Você não precisa se justificar com detalhes pessoais para fazer uma pausa curta.",
    "Se entrar algo urgente, pergunte de forma direta qual tarefa pode esperar.",
    "Combinados escritos protegem sua energia e ajudam toda a equipe.",
    "Responder por texto quando a voz cansa também é comunicação clara.",
    "Uma tarefa de cada vez costuma render mais e cansar menos.",
)

ONDA_BOUNDARY_PHRASES = (
    "Vou entrar em foco por 45 minutos para entregar isso com calma e volto no chat logo depois.",
    "Para eu fazer exatamente o que você precisa, pode confirmar o horário limite e o formato esperado?",
    "Estou fazendo uma pausa curta de 10 minutos para recarregar e já retorno.",
    "Prefiro receber os pontos principais por escrito antes da reunião para participar melhor.",
)


def get_onda_reaction(
    user_name: str,
    battery: int,
    checkin: str = "neutral",
    tip_index: int = 0,
) -> Tuple[str, str, str, str]:
    """Retorna (mood, tag, titulo, mensagem) reagindo em tempo real ao usuário."""
    name = (user_name or "Você").strip() or "Você"
    greeting = f"Oi, {name}!" if name != "Você" else "Oi! Sou a Onda."

    if checkin == "tip":
        tip = ONDA_TIPS[tip_index % len(ONDA_TIPS)]
        return ("focado", "Dica", "Dica da Onda", tip)

    if checkin == "focus":
        return (
            "focado",
            "Modo foco",
            "Foco protegido",
            "Uma coisa de cada vez. Silencie avisos e siga no seu ritmo.",
        )

    if checkin == "tired" or checkin == "overloaded" or battery <= 40:
        return (
            "pausa",
            "Cuidado",
            f"Energia em {battery}%",
            "Vamos devagar hoje. Se precisar, clique em Pausa lá no topo.",
        )

    if checkin == "good" or battery >= 80:
        return (
            "sintonia",
            "Em sintonia",
            f"{greeting} ({battery}%)",
            "Dia leve e no seu ritmo. Estou aqui se quiser uma dica.",
        )

    return (
        "acolhedor",
        "Onda",
        greeting,
        "Clique em 🌊 no topo quando quiser conversar ou pedir uma dica.",
    )


def render_onda_svg(
    mood: str = "acolhedor", size: int = 76, animated: bool = False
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
  <ellipse cx="38" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.88"/>
  <ellipse cx="72" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.88"/>
  {face}
  <path class="{star_class}" d="M89 43 L91.2 48.8 L97 51 L91.2 53.2 L89 59 L86.8 53.2 L81 51 L86.8 48.8 Z" fill="#C48A2C"/>
</svg>
""".strip()


def render_onda_guide(
    title: str,
    message: str,
    mood: str = "acolhedor",
    animated: bool = False,
    tag: str = "Onda",
) -> str:
    """Renderiza o cartão focado da Onda (usado no Modo Pausa)."""
    safe_tag = html.escape(tag)
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    svg = render_onda_svg(mood=mood, size=88, animated=animated)
    return f"""
<div class="onda-stage">
  <div class="onda-avatar">{svg}</div>
  <div class="onda-copy">
    <span class="onda-name-tag">{safe_tag}</span>
    <div class="onda-title">{safe_title}</div>
    <p class="onda-text">{safe_msg}</p>
  </div>
</div>
""".strip()


def render_floating_onda(
    title: str,
    message: str,
    mood: str = "acolhedor",
    animated: bool = True,
) -> str:
    """Renderiza a mascote Onda flutuante no canto inferior direito da tela."""
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    svg = render_onda_svg(mood=mood, size=62, animated=animated)
    return f"""
<div class="onda-floating-dock" aria-live="polite">
  <div class="onda-floating-bubble">
    <div class="onda-floating-title">{safe_title}</div>
    <div class="onda-floating-msg">{safe_msg}</div>
  </div>
  <div class="onda-floating-orb">{svg}</div>
</div>
""".strip()
