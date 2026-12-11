"""Mascote Onda: companheira flutuante, interativa e jornada calma de sintonia.

A Onda acompanha o usuário discretamente no canto da tela, reagindo ao nível
de energia, ao check-in emocional, às pequenas vitórias, às dicas práticas e
à Jornada de Sintonia do dia, com animações suaves opcionais e zero efeitos
piscantes ou pressão por desempenho.
"""

from __future__ import annotations

import html
from typing import Dict, Mapping, Tuple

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
    "Pedir o horário exato e o formato esperado evita horas de desgaste desnecessário.",
    "Você não precisa dar explicações pessoais para fazer uma pausa curta de recarga.",
    "Se surgir algo urgente, vale perguntar de forma direta qual tarefa pode esperar.",
    "Combinados escritos protegem sua energia e deixam a rotina mais justa para toda a equipe.",
    "Responder por texto quando falar cansa também é comunicação clara e profissional.",
    "Fazer uma tarefa de cada vez costuma render mais e preservar sua energia no fim do dia.",
)

ONDA_BOUNDARY_PHRASES = (
    "Vou entrar em foco por 45 minutos para entregar isso com calma e volto no chat logo depois.",
    "Para eu fazer exatamente o que você precisa, pode confirmar o horário limite e o formato esperado?",
    "Estou fazendo uma pausa curta de 10 minutos para recarregar e já retorno.",
    "Prefiro receber os pontos principais por escrito antes da reunião para participar melhor.",
)

MICRO_WINS = (
    "Pedi um prazo ou formato claro",
    "Fiz uma pausa antes de cansar",
    "Transformei uma mensagem vaga em passos",
    "Respeitei meu limite hoje",
)

MILESTONE_LABELS: Dict[str, str] = {
    "acordo": "Combinado pessoal pronto",
    "tradutor": "Mensagem transformada em passos",
    "equipe": "Rotina da equipe ajustada",
    "cuidado": "Momento de cuidado ou pausa",
}

SYNTONY_LEVELS: Dict[int, str] = {
    0: "Chegando no seu ritmo",
    1: "Primeira onda",
    2: "Em sintonia",
    3: "Fluxo sereno",
    4: "Dia protegido",
}


def compute_syntony_progress(
    milestones: Mapping[str, bool],
) -> Tuple[int, int, str]:
    """Calcula (concluidos, total, nivel_calmo) da Jornada de Sintonia."""
    total = len(MILESTONE_LABELS)
    done = sum(1 for key in MILESTONE_LABELS if bool(milestones.get(key, False)))
    level = SYNTONY_LEVELS.get(done, SYNTONY_LEVELS[4])
    return done, total, level


def get_onda_reaction(
    user_name: str,
    battery: int,
    checkin: str = "neutral",
    tip_index: int = 0,
    micro_win: str = "",
    syntony_done: int = 0,
) -> Tuple[str, str, str, str]:
    """Retorna (mood, tag, titulo, mensagem) reagindo em tempo real ao usuário."""
    name = (user_name or "Você").strip() or "Você"
    greeting = f"Oi, {name}!" if name != "Você" else "Oi! Sou a Onda."

    if checkin == "win" and micro_win:
        return (
            "sintonia",
            "Vitória calma",
            "Pequena vitória registrada",
            f"{micro_win}. Cada passo conta no seu ritmo.",
        )

    if checkin == "tip":
        tip = ONDA_TIPS[tip_index % len(ONDA_TIPS)]
        return ("focado", "Dica", "Dica da Onda", tip)

    if checkin == "focus":
        return (
            "focado",
            "Modo foco",
            "Foco protegido",
            "Uma tarefa de cada vez. Silencie avisos e siga sem pressa.",
        )

    if checkin == "tired" or checkin == "overloaded" or battery <= 40:
        return (
            "pausa",
            "Cuidado",
            f"Energia em {battery}%",
            "Vamos devagar hoje. Se precisar, clique em Pausa lá no topo.",
        )

    if syntony_done >= len(MILESTONE_LABELS):
        return (
            "sintonia",
            "Dia protegido",
            f"{greeting} (4/4)",
            "Seu dia está bem cuidado e organizado no seu ritmo.",
        )

    if checkin == "good" or battery >= 80:
        return (
            "sintonia",
            "Em sintonia",
            f"{greeting} ({battery}%)",
            "Dia leve e no seu ritmo. Clique em 🌊 quando quiser uma dica.",
        )

    return (
        "acolhedor",
        "Onda",
        greeting,
        "Clique em 🌊 no topo para check-in, dicas ou frases prontas.",
    )


def render_onda_svg(
    mood: str = "acolhedor",
    size: int = 76,
    animated: bool = False,
    stars: int = 1,
) -> str:
    """Retorna o SVG acessível da mascote Onda com expressão e brilho calmo."""
    face = MOOD_EYES.get(mood, MOOD_EYES["acolhedor"])
    body_class = ""
    star_class = ""
    if animated:
        body_class = "onda-breathe" if mood == "pausa" else "onda-float"
        star_class = "onda-star-glow"

    extra_stars = ""
    if stars >= 2:
        extra_stars += (
            f'<circle class="{star_class}" cx="22" cy="34" r="2.6" fill="#C48A2C" opacity="0.88"/>'
        )
    if stars >= 3:
        extra_stars += (
            f'<circle class="{star_class}" cx="86" cy="28" r="2.2" fill="#76C9BA" opacity="0.9"/>'
        )
    if stars >= 4:
        extra_stars += (
            f'<path class="{star_class}" d="M24 20 L25.4 23.6 L29 25 L25.4 26.4 L24 30 L22.6 26.4 L19 25 L22.6 23.6 Z" fill="#C48A2C"/>'
        )

    return f"""
<svg class="{body_class}" width="{size}" height="{size}" viewBox="0 0 110 110" role="img" aria-label="Onda, mascote do Ressona" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="55" cy="67" rx="44" ry="15" transform="rotate(-14 55 67)" fill="none" stroke="#5A879C" stroke-width="2.4" opacity="0.8"/>
  <path d="M55 16 C48 26, 31 39, 31 58 C23 63, 21 76, 30 84 C36 89, 44 88, 48 86 C52 91, 61 91, 66 86 C71 89, 80 88, 84 82 C91 74, 88 61, 79 57 C79 39, 63 26, 55 16 Z" fill="#6EA398"/>
  <ellipse cx="38" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.88"/>
  <ellipse cx="72" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.88"/>
  {face}
  <path class="{star_class}" d="M89 43 L91.2 48.8 L97 51 L91.2 53.2 L89 59 L86.8 53.2 L81 51 L86.8 48.8 Z" fill="#C48A2C"/>
  {extra_stars}
</svg>
""".strip()


def render_onda_guide(
    title: str,
    message: str,
    mood: str = "acolhedor",
    animated: bool = False,
    tag: str = "Onda",
    stars: int = 1,
) -> str:
    """Renderiza o cartão focado da Onda (usado no Modo Pausa)."""
    safe_tag = html.escape(tag)
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    svg = render_onda_svg(mood=mood, size=88, animated=animated, stars=stars)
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
    stars: int = 1,
    syntony_badge: str = "",
) -> str:
    """Renderiza a mascote Onda flutuante no canto inferior direito da tela."""
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    badge_html = (
        f'<span class="onda-mini-badge">{html.escape(syntony_badge)}</span>'
        if syntony_badge
        else ""
    )
    svg = render_onda_svg(mood=mood, size=62, animated=animated, stars=stars)
    return f"""
<div class="onda-floating-dock" aria-live="polite">
  <div class="onda-floating-bubble">
    <div class="onda-floating-head">
      <div class="onda-floating-title">{safe_title}</div>
      {badge_html}
    </div>
    <div class="onda-floating-msg">{safe_msg}</div>
  </div>
  <div class="onda-floating-orb">{svg}</div>
</div>
""".strip()


def render_breathing_orb(cycles_done: int = 0, animated: bool = True) -> str:
    """Renderiza o guia visual de respiração 4 / 4 / 4 sem efeitos piscantes."""
    ring_cls = "breathing-ring-outer breathing-active" if animated else "breathing-ring-outer"
    cycles_text = (
        f"{cycles_done} ciclo concluído"
        if cycles_done == 1
        else f"{cycles_done} ciclos concluídos"
    )
    return f"""
<div class="breathing-ring-wrap">
  <div class="{ring_cls}" aria-hidden="true">
    <div class="breathing-ring-core">4 · 4 · 4</div>
  </div>
  <div class="breathing-copy">
    <strong>Respiração guiada 4 / 4 / 4</strong>
    <p style="margin:0.25rem 0 0.35rem 0;">Inspire em 4 segundos, segure 4 segundos e solte devagar em 4 segundos.</p>
    <span class="ressona-pill">{html.escape(cycles_text)}</span>
  </div>
</div>
""".strip()
