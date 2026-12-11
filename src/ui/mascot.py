"""Mascote Onda: identidade visual suave, HUD calmo e componentes de gamificação.

A Onda acompanha o usuário discretamente no canto da tela em 4 estados calmos,
evolui visualmente conforme os Pontos de Sintonia (XP sem pressão) e fornece
componentes HTML 100% compactados para renderização íntegra no Streamlit.
"""

from __future__ import annotations

import html
from dataclasses import dataclass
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

MILESTONE_META: Dict[str, Tuple[str, str, int]] = {
    "acordo": ("Acordo", "Combinado pessoal pronto", 20),
    "tradutor": ("Clareza", "Mensagem transformada em passos", 20),
    "equipe": ("Equilíbrio", "Rotina da equipe ajustada", 20),
    "cuidado": ("Respiro", "Momento de cuidado ou pausa", 15),
}

MILESTONE_LABELS: Dict[str, str] = {
    key: meta[1] for key, meta in MILESTONE_META.items()
}

SYNTONY_TIERS = (
    (0, 1, "Brisa", 20),
    (20, 2, "Maré Calma", 45),
    (45, 3, "Sintonia", 75),
    (75, 4, "Fluxo Sereno", 110),
    (110, 5, "Farol", 150),
)


@dataclass(frozen=True)
class SyntonyState:
    xp: int
    level: int
    title: str
    next_xp: int
    progress_pct: int
    milestones_done: int
    milestones_total: int


def compact_html(markup: str) -> str:
    """Remove linhas vazias e recuos excessivos para evitar quebra no Markdown."""
    return "".join(line.strip() for line in markup.splitlines() if line.strip())


def compute_syntony_progress(
    milestones: Mapping[str, bool],
) -> Tuple[int, int, str]:
    """Calcula (concluidos, total, nivel_calmo) para compatibilidade e resumo."""
    state = compute_syntony_state(milestones=milestones)
    return state.milestones_done, state.milestones_total, state.title


def compute_syntony_state(
    milestones: Mapping[str, bool],
    micro_wins_count: int = 0,
    steps_checked: int = 0,
    breath_cycles: int = 0,
) -> SyntonyState:
    """Calcula XP calmo, nível evolutivo (1 a 5) e progresso sem pressão."""
    milestone_xp = sum(
        meta[2]
        for key, meta in MILESTONE_META.items()
        if bool(milestones.get(key, False))
    )
    done = sum(1 for key in MILESTONE_META if bool(milestones.get(key, False)))
    total = len(MILESTONE_META)

    xp = (
        milestone_xp
        + max(0, int(micro_wins_count)) * 10
        + max(0, int(steps_checked)) * 5
        + max(0, int(breath_cycles)) * 15
    )

    current_tier = SYNTONY_TIERS[0]
    for tier in SYNTONY_TIERS:
        if xp >= tier[0]:
            current_tier = tier

    floor_xp, level, title, next_xp = current_tier
    if level >= 5:
        pct = 100
    else:
        span = max(1, next_xp - floor_xp)
        pct = max(0, min(100, int(((xp - floor_xp) / span) * 100)))

    return SyntonyState(
        xp=xp,
        level=level,
        title=title,
        next_xp=next_xp,
        progress_pct=pct,
        milestones_done=done,
        milestones_total=total,
    )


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
    greeting = f"Oi, {name}!" if name != "Você" else "Tudo bem no seu tempo!"

    if checkin == "win" and micro_win:
        return (
            "sintonia",
            "Vitória calma",
            "Vitória registrada (+10 pts)",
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
            "Vamos devagar hoje. Se precisar, clique em Pausa no topo.",
        )

    if syntony_done >= len(MILESTONE_META):
        return (
            "sintonia",
            "Dia protegido",
            f"{greeting} (4/4)",
            "Todos os selos de hoje estão ativos. Seu ritmo está protegido.",
        )

    if checkin == "good" or battery >= 80:
        return (
            "sintonia",
            "Em sintonia",
            greeting,
            "Dia leve no seu ritmo. Toque em 🌊 para conquistas e dicas.",
        )

    return (
        "acolhedor",
        "Onda",
        greeting,
        "Toque em 🌊 no topo para check-in, vitórias ou dicas.",
    )


def render_onda_svg(
    mood: str = "acolhedor",
    size: int = 76,
    animated: bool = False,
    stars: int = 1,
) -> str:
    """Retorna o SVG acessível da mascote Onda evoluindo do Nível 1 ao 5."""
    face = MOOD_EYES.get(mood, MOOD_EYES["acolhedor"])
    body_class = ""
    star_class = ""
    if animated:
        body_class = "onda-breathe" if mood == "pausa" else "onda-float"
        star_class = "onda-star-glow"

    extras = []
    if stars >= 2:
        extras.append(
            f'<circle class="{star_class}" cx="22" cy="34" r="2.6" fill="#C48A2C" opacity="0.9"/>'
        )
    if stars >= 3:
        extras.append(
            f'<circle class="{star_class}" cx="86" cy="28" r="2.3" fill="#76C9BA" opacity="0.92"/>'
        )
    if stars >= 4:
        extras.append(
            f'<path class="{star_class}" d="M24 20 L25.4 23.6 L29 25 L25.4 26.4 L24 30 L22.6 26.4 L19 25 L22.6 23.6 Z" fill="#C48A2C"/>'
        )
    if stars >= 5:
        extras.append(
            f'<path class="{star_class}" d="M47 11 Q55 5 63 11" fill="none" stroke="#C48A2C" stroke-width="2.4" stroke-linecap="round"/>'
        )
    extra_stars = "".join(extras)

    return compact_html(
        f"""
<svg class="{body_class}" width="{size}" height="{size}" viewBox="0 0 110 110" role="img" aria-label="Onda, mascote do Ressona" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="55" cy="67" rx="44" ry="15" transform="rotate(-14 55 67)" fill="none" stroke="#5A879C" stroke-width="2.4" opacity="0.8"/>
  <path d="M55 16 C48 26, 31 39, 31 58 C23 63, 21 76, 30 84 C36 89, 44 88, 48 86 C52 91, 61 91, 66 86 C71 89, 80 88, 84 82 C91 74, 88 61, 79 57 C79 39, 63 26, 55 16 Z" fill="#6EA398"/>
  <ellipse cx="38" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.88"/>
  <ellipse cx="72" cy="59" rx="4.5" ry="2.6" fill="#F2B8B5" opacity="0.88"/>
  {face}
  <path class="{star_class}" d="M89 43 L91.2 48.8 L97 51 L91.2 53.2 L89 59 L86.8 53.2 L81 51 L86.8 48.8 Z" fill="#C48A2C"/>
  {extra_stars}
</svg>
"""
    )


def render_syntony_hud(
    state: SyntonyState,
    milestones: Mapping[str, bool],
) -> str:
    """Faixa horizontal única de gamificação calma logo abaixo do cabeçalho."""
    badges = []
    for key, (short_name, _, _) in MILESTONE_META.items():
        active = bool(milestones.get(key, False))
        cls = "hud-badge hud-badge-on" if active else "hud-badge hud-badge-off"
        mark = "✓" if active else "○"
        badges.append(f'<span class="{cls}">{mark} {html.escape(short_name)}</span>')

    return compact_html(
        f"""
<div class="syntony-hud" aria-label="Jornada de Sintonia">
  <div class="syntony-hud-row">
    <div class="syntony-hud-title">
      <span class="hud-star" aria-hidden="true">★</span>
      <strong>Nv. {state.level} · {html.escape(state.title)}</strong>
      <span class="hud-xp-text">{state.xp} pts</span>
    </div>
    <div class="syntony-bar-track hud-inline-track">
      <div class="syntony-bar-fill" style="width:{max(8, state.progress_pct)}%;"></div>
    </div>
    <div class="hud-badges">{''.join(badges)}</div>
  </div>
</div>
"""
    )


def render_ambiguity_meter(ambiguity_count: int) -> str:
    """Indicador visual calmo do nível de ambiguidade da mensagem recebida."""
    count = max(0, int(ambiguity_count))
    if count <= 1:
        label = "Baixo"
        pct = 26
    elif count <= 3:
        label = "Moderado"
        pct = 62
    else:
        label = "Alto"
        pct = 90
    return compact_html(
        f"""
<div class="ambiguity-meter">
  <span class="ambiguity-label">Nível de ambiguidade: <strong>{label}</strong></span>
  <div class="ambiguity-track">
    <div class="ambiguity-fill" style="width:{pct}%;"></div>
  </div>
</div>
"""
    )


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
    return compact_html(
        f"""
<div class="onda-stage">
  <div class="onda-avatar">{svg}</div>
  <div class="onda-copy">
    <span class="onda-name-tag">{safe_tag}</span>
    <div class="onda-title">{safe_title}</div>
    <p class="onda-text">{safe_msg}</p>
  </div>
</div>
"""
    )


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
    return compact_html(
        f"""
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
"""
    )


def render_breathing_orb(cycles_done: int = 0, animated: bool = True) -> str:
    """Renderiza o guia visual de respiração 4 / 4 / 4 sem efeitos piscantes."""
    ring_cls = (
        "breathing-ring-outer breathing-active" if animated else "breathing-ring-outer"
    )
    cycles_text = (
        f"{cycles_done} ciclo concluído"
        if cycles_done == 1
        else f"{cycles_done} ciclos concluídos"
    )
    return compact_html(
        f"""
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
"""
    )
