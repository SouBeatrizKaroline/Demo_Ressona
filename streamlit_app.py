"""Ressona: aplicativo web neuroinclusivo, enxuto, gamificado e funcional.

Interface calma e editorial inspirada na identidade visual do Ressona:
cabeçalho limpo, HUD horizontal de Jornada de Sintonia (5 níveis e selos
desbloqueáveis sem pressão), abas em pílula preenchida, Tradutor de
Literalidade em duas colunas com checklist pontuado e medidor de ambiguidade,
organização de equipe otimizada nos bastidores e Mapa Calmo aberto.
"""

from __future__ import annotations

import html
import importlib
from dataclasses import asdict

import streamlit as st

import src.ui.mascot as _mascot_mod
import src.ui.styles as _styles_mod
from src.domain.agreement import (
    CHANNEL_LABELS,
    FEEDBACK_LABELS,
    FOCUS_LABELS,
    MEETING_LABELS,
    PRIORITY_LABELS,
    WorkAgreement,
    build_manager_microactions,
    contains_clinical_disclosure,
    decode_agreement_token,
    encode_agreement_token,
    format_agreement_card_text,
    sanitize_text,
)
from src.domain.translator import SECTOR_EXAMPLES, translate_demand
from src.quantum.qaoa_engine import (
    OptimizationWeights,
    default_team_scenario,
    optimize_team_plan,
)
from src.services.open_apis import find_calm_refuges, geocode_place
from src.services.space_store import (
    delete_space,
    load_space,
    normalize_space_slug,
    save_space,
)

# Garante recarregamento limpo no hot-reload do Streamlit Cloud
_REQUIRED_MASCOT_ATTRS = (
    "MICRO_WINS",
    "MILESTONE_LABELS",
    "MILESTONE_META",
    "ONDA_BOUNDARY_PHRASES",
    "compact_html",
    "compute_syntony_state",
    "get_onda_reaction",
    "render_ambiguity_meter",
    "render_breathing_orb",
    "render_floating_onda",
    "render_onda_guide",
    "render_syntony_hud",
)
if not all(hasattr(_mascot_mod, name) for name in _REQUIRED_MASCOT_ATTRS):
    _mascot_mod = importlib.reload(_mascot_mod)
if not hasattr(_styles_mod, "build_custom_css"):
    _styles_mod = importlib.reload(_styles_mod)

MICRO_WINS = _mascot_mod.MICRO_WINS
MILESTONE_LABELS = _mascot_mod.MILESTONE_LABELS
MILESTONE_META = _mascot_mod.MILESTONE_META
ONDA_BOUNDARY_PHRASES = _mascot_mod.ONDA_BOUNDARY_PHRASES
compact_html = _mascot_mod.compact_html
compute_syntony_state = _mascot_mod.compute_syntony_state
get_onda_reaction = _mascot_mod.get_onda_reaction
render_ambiguity_meter = _mascot_mod.render_ambiguity_meter
render_breathing_orb = _mascot_mod.render_breathing_orb
render_floating_onda = _mascot_mod.render_floating_onda
render_onda_guide = _mascot_mod.render_onda_guide
render_syntony_hud = _mascot_mod.render_syntony_hud
build_custom_css = _styles_mod.build_custom_css

st.set_page_config(
    page_title="Ressona",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_data(show_spinner=False)
def _translate_cached(text: str):
    return translate_demand(text)


@st.cache_data(show_spinner=False)
def _run_cached_plan(
    user_name: str,
    user_channel: str,
    user_battery: int,
    channel_weight: float,
    focus_weight: float,
    battery_weight: float,
):
    members, tasks = default_team_scenario(
        user_name=user_name,
        user_channel=user_channel,
        user_battery=user_battery,
    )
    weights = OptimizationWeights(
        channel_weight=channel_weight,
        focus_weight=focus_weight,
        battery_weight=battery_weight,
        qaoa_layers=2,
        nisq_noise_rate=0.04,
    )
    return optimize_team_plan(members, tasks, weights)


@st.cache_data(ttl=600, show_spinner=False)
def _search_refuges_cached(place_query: str):
    geo = geocode_place(place_query)
    if not geo:
        return None, None, None, []
    lat, lon, display_name = geo
    refuges = find_calm_refuges(lat, lon, radius_m=2000, limit=8)
    return lat, lon, display_name, refuges


def _default_agreement() -> WorkAgreement:
    return WorkAgreement(
        preferred_name="Você",
        channel="async_text",
        meetings="agenda_before",
        focus="deep_blocks",
        feedback="literal_written",
        priority_change="explicit_tradeoff",
        daily_battery=75,
        personal_note="",
    )


def _default_milestones() -> dict[str, bool]:
    return {key: False for key in MILESTONE_LABELS}


def _current_syntony():
    return compute_syntony_state(
        milestones=st.session_state.milestones,
        micro_wins_count=int(st.session_state.get("micro_wins_count", 0)),
        steps_checked=int(st.session_state.get("steps_checked_total", 0)),
        breath_cycles=int(st.session_state.get("breath_cycles", 0)),
    )


def _mark_milestone(key: str) -> None:
    milestones = st.session_state.get("milestones")
    if isinstance(milestones, dict) and key in milestones and not milestones[key]:
        milestones[key] = True
        _persist_active_space()


def _persist_active_space() -> None:
    slug = st.session_state.get("active_space", "")
    if not slug:
        return
    ag: WorkAgreement = st.session_state.agreement
    payload = {
        "agreement": asdict(ag),
        "visual_mode": st.session_state.visual_mode,
        "large_font": st.session_state.large_font,
        "gentle_animations": st.session_state.gentle_animations,
        "milestones": st.session_state.get("milestones", _default_milestones()),
        "micro_wins_count": int(st.session_state.get("micro_wins_count", 0)),
        "breath_cycles": int(st.session_state.get("breath_cycles", 0)),
        "steps_checked_total": int(st.session_state.get("steps_checked_total", 0)),
    }
    try:
        save_space(slug, payload)
    except Exception:
        pass


def _apply_space_data(slug: str, data: dict) -> None:
    ag_raw = data.get("agreement") or {}
    st.session_state.agreement = WorkAgreement(
        preferred_name=sanitize_text(str(ag_raw.get("preferred_name", "Você")), 60)
        or "Você",
        channel=ag_raw.get("channel") if ag_raw.get("channel") in CHANNEL_LABELS else "async_text",
        meetings=ag_raw.get("meetings") if ag_raw.get("meetings") in MEETING_LABELS else "agenda_before",
        focus=ag_raw.get("focus") if ag_raw.get("focus") in FOCUS_LABELS else "deep_blocks",
        feedback=ag_raw.get("feedback") if ag_raw.get("feedback") in FEEDBACK_LABELS else "literal_written",
        priority_change=ag_raw.get("priority_change")
        if ag_raw.get("priority_change") in PRIORITY_LABELS
        else "explicit_tradeoff",
        daily_battery=max(20, min(100, int(ag_raw.get("daily_battery", 75)))),
        personal_note=sanitize_text(str(ag_raw.get("personal_note", "")), 140),
    )
    if data.get("visual_mode") in ("Modo Calmo", "Alto Contraste (WCAG AAA)", "Modo Noturno"):
        st.session_state.visual_mode = data["visual_mode"]
    st.session_state.large_font = bool(data.get("large_font", False))
    st.session_state.gentle_animations = bool(data.get("gentle_animations", True))
    saved_ms = data.get("milestones")
    if isinstance(saved_ms, dict):
        st.session_state.milestones = {
            key: bool(saved_ms.get(key, False)) for key in MILESTONE_LABELS
        }
    st.session_state.micro_wins_count = max(0, int(data.get("micro_wins_count", 0)))
    st.session_state.breath_cycles = max(0, int(data.get("breath_cycles", 0)))
    st.session_state.steps_checked_total = max(0, int(data.get("steps_checked_total", 0)))
    st.session_state.active_space = slug


def _init_state() -> None:
    defaults = {
        "visual_mode": "Modo Calmo",
        "large_font": False,
        "gentle_animations": True,
        "pause_mode": False,
        "pause_minutes": 10,
        "breath_cycles": 0,
        "steps_checked_total": 0,
        "onda_checkin": "neutral",
        "onda_tip_idx": 0,
        "onda_phrase_idx": 0,
        "last_micro_win": "",
        "micro_wins_count": 0,
        "milestones": _default_milestones(),
        "agreement_step": 1,
        "active_space": "",
        "demand_sector": "Digite sua própria mensagem",
        "demand_text": "",
        "reply_variant": 0,
        "team_channel_w": 8,
        "team_focus_w": 9,
        "team_battery_w": 9,
        "map_query": "Recife, PE",
        "map_filter": "Todos",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    if "agreement" not in st.session_state:
        url_space = normalize_space_slug(str(st.query_params.get("espaco", "")))
        if len(url_space) >= 2:
            saved = load_space(url_space)
            st.session_state.active_space = url_space
            if saved:
                _apply_space_data(url_space, saved)
            else:
                st.session_state.agreement = _default_agreement()
                _persist_active_space()
            st.session_state.loaded_from_link = False
            return

        shared_token = str(st.query_params.get("acordo", ""))
        if shared_token:
            try:
                st.session_state.agreement = decode_agreement_token(shared_token)
                st.session_state.loaded_from_link = True
                return
            except Exception:
                pass

        st.session_state.agreement = _default_agreement()
        st.session_state.loaded_from_link = False


def _render_syntony_popover_card() -> None:
    """Resumo das conquistas calmas dentro do popover da Onda."""
    state = _current_syntony()
    items_html = []
    for key, (_, desc, pts) in MILESTONE_META.items():
        checked = bool(st.session_state.milestones.get(key, False))
        mark = "✓" if checked else "○"
        cls = "syntony-item-done" if checked else ""
        items_html.append(
            f'<div class="{cls}">{mark} {html.escape(desc)} (+{pts} pts)</div>'
        )

    st.markdown(
        compact_html(
            f"""
<div class="syntony-card">
  <div class="syntony-head">
    <span>Nv. {state.level} · {html.escape(state.title)}</span>
    <span>{state.xp} pts</span>
  </div>
  <div class="syntony-bar-track">
    <div class="syntony-bar-fill" style="width:{max(8, state.progress_pct)}%;"></div>
  </div>
  <div class="syntony-list">{''.join(items_html)}</div>
</div>
"""
        ),
        unsafe_allow_html=True,
    )


def _render_clean_header() -> None:
    """Cabeçalho editorial com marca orgânica + controles rápidos em pílula."""
    left, theme_col, onda_col, a11y_col, space_col, pause_col = st.columns(
        [3.6, 0.52, 0.54, 0.54, 0.54, 0.88], vertical_alignment="center"
    )
    with left:
        space = st.session_state.get("active_space", "")
        badge = (
            f'<span class="ressona-space-badge">/{html.escape(space)}</span>'
            if space
            else ""
        )
        st.markdown(
            compact_html(
                f"""
<div class="ressona-brand-wrap">
  <div class="ressona-logo-dot" aria-hidden="true">
    <svg width="22" height="22" viewBox="0 0 28 28" fill="none">
      <path d="M4 17C7.5 11.5 12 10 15.5 13.5C18 16 21 16 24 13" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M6.5 21C10.5 18 15 18 19.5 21" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" opacity="0.88"/>
      <path d="M19.5 6C19.5 6 22 9 22 10.6C22 12 20.9 13 19.5 13C18.1 13 17 12 17 10.6C17 9 19.5 6 19.5 6Z" fill="#FFFFFF"/>
    </svg>
  </div>
  <div class="ressona-brand">Ressona{badge}</div>
</div>
"""
            ),
            unsafe_allow_html=True,
        )

    with theme_col:
        is_night = st.session_state.visual_mode == "Modo Noturno"
        icon = "☀️" if is_night else "🌙"
        tip = "Modo Calmo" if is_night else "Modo Noturno"
        if st.button(icon, key="sun_moon_btn", type="secondary", help=tip):
            st.session_state.visual_mode = (
                "Modo Calmo" if is_night else "Modo Noturno"
            )
            _persist_active_space()
            st.rerun()

    with onda_col:
        with st.popover("🌊", help="Onda, conquistas e dicas", use_container_width=True):
            _render_syntony_popover_card()
            st.markdown("**Como você está agora?**")
            r1, r2 = st.columns(2)
            with r1:
                if st.button("Bem", key="onda_good_btn", type="secondary"):
                    st.session_state.onda_checkin = "good"
                    _mark_milestone("cuidado")
                    st.rerun()
                if st.button("Cansado(a)", key="onda_tired_btn", type="secondary"):
                    st.session_state.onda_checkin = "tired"
                    _mark_milestone("cuidado")
                    st.rerun()
            with r2:
                if st.button("Em foco", key="onda_focus_btn", type="secondary"):
                    st.session_state.onda_checkin = "focus"
                    _mark_milestone("cuidado")
                    st.rerun()
                if st.button("Pausa", key="onda_pause_btn", type="secondary"):
                    st.session_state.onda_checkin = "overloaded"
                    st.session_state.pause_mode = True
                    _mark_milestone("cuidado")
                    st.rerun()

            if st.button("Nova dica da Onda", key="onda_tip_btn"):
                st.session_state.onda_checkin = "tip"
                st.session_state.onda_tip_idx += 1
                st.rerun()

            st.caption("Registrar pequena vitória (+10 pts):")
            selected_win = st.selectbox(
                "Pequena vitória",
                options=list(MICRO_WINS),
                label_visibility="collapsed",
                key="onda_win_select",
            )
            if st.button("Celebrar vitória (+10 pts)", key="onda_win_btn", type="secondary"):
                st.session_state.onda_checkin = "win"
                st.session_state.last_micro_win = selected_win
                st.session_state.micro_wins_count += 1
                _mark_milestone("cuidado")
                _persist_active_space()
                st.rerun()

            st.caption("Frase pronta para copiar:")
            phrase = ONDA_BOUNDARY_PHRASES[
                st.session_state.onda_phrase_idx % len(ONDA_BOUNDARY_PHRASES)
            ]
            st.code(phrase, language=None)
            if st.button("Outra frase", key="onda_phrase_btn", type="secondary"):
                st.session_state.onda_phrase_idx += 1
                st.rerun()

    with a11y_col:
        with st.popover("♿", help="Acessibilidade", use_container_width=True):
            st.markdown("**Acessibilidade**")
            high_contrast = st.toggle(
                "Alto contraste",
                value=(st.session_state.visual_mode == "Alto Contraste (WCAG AAA)"),
            )
            if high_contrast and st.session_state.visual_mode != "Alto Contraste (WCAG AAA)":
                st.session_state.visual_mode = "Alto Contraste (WCAG AAA)"
                _persist_active_space()
                st.rerun()
            elif not high_contrast and st.session_state.visual_mode == "Alto Contraste (WCAG AAA)":
                st.session_state.visual_mode = "Modo Calmo"
                _persist_active_space()
                st.rerun()

            new_font = st.toggle("Letra maior", value=st.session_state.large_font)
            new_anim = st.toggle(
                "Movimento da Onda", value=st.session_state.gentle_animations
            )
            if new_font != st.session_state.large_font or new_anim != st.session_state.gentle_animations:
                st.session_state.large_font = new_font
                st.session_state.gentle_animations = new_anim
                _persist_active_space()
                st.rerun()

    with space_col:
        with st.popover("📂", help="Meu espaço salvo", use_container_width=True):
            st.markdown("**Meu espaço (sem senha)**")
            current = st.session_state.get("active_space", "")
            raw_slug = st.text_input(
                "Nome do espaço",
                value=current,
                placeholder="ex.: meu-espaco",
                max_chars=40,
                label_visibility="collapsed",
                key="space_slug_input",
            )
            if st.button("Entrar", key="enter_space_btn"):
                slug = normalize_space_slug(raw_slug)
                if len(slug) < 2:
                    st.warning("Use pelo menos 2 letras ou números.")
                else:
                    existing = load_space(slug)
                    if existing and slug != current:
                        _apply_space_data(slug, existing)
                    else:
                        st.session_state.active_space = slug
                        _persist_active_space()
                    st.query_params["espaco"] = slug
                    st.rerun()

            if current:
                st.caption(f"Ativo: `?espaco={current}`")
                c_s1, c_s2 = st.columns(2)
                with c_s1:
                    if st.button("Sair", key="leave_space_btn", type="secondary"):
                        st.session_state.active_space = ""
                        if "espaco" in st.query_params:
                            del st.query_params["espaco"]
                        st.rerun()
                with c_s2:
                    if st.button("Excluir", key="delete_space_btn", type="secondary"):
                        delete_space(current)
                        st.session_state.active_space = ""
                        st.session_state.agreement = _default_agreement()
                        st.session_state.milestones = _default_milestones()
                        st.session_state.micro_wins_count = 0
                        st.session_state.breath_cycles = 0
                        st.session_state.steps_checked_total = 0
                        if "espaco" in st.query_params:
                            del st.query_params["espaco"]
                        st.rerun()

    with pause_col:
        label = "Sair" if st.session_state.pause_mode else "Pausa ⏸"
        if st.button(label, key="toggle_pause_btn", type="secondary", help="Fazer uma pausa rápida"):
            st.session_state.pause_mode = not st.session_state.pause_mode
            if st.session_state.pause_mode:
                _mark_milestone("cuidado")
            st.rerun()


def _render_floating_mascot() -> None:
    ag: WorkAgreement = st.session_state.agreement
    anim = bool(st.session_state.gentle_animations)
    state = _current_syntony()
    mood, _, title, message = get_onda_reaction(
        user_name=ag.preferred_name,
        battery=ag.daily_battery,
        checkin=st.session_state.onda_checkin,
        tip_index=st.session_state.onda_tip_idx,
        micro_win=st.session_state.last_micro_win,
        syntony_done=state.milestones_done,
    )
    badge = f"Nv. {state.level} · {state.xp} pts"
    st.markdown(
        render_floating_onda(
            title=title,
            message=message,
            mood=mood,
            animated=anim,
            stars=state.level,
            syntony_badge=badge,
        ),
        unsafe_allow_html=True,
    )


def _render_pause_mode() -> None:
    anim = bool(st.session_state.gentle_animations)
    state = _current_syntony()
    st.markdown(
        render_onda_guide(
            title="Respire junto com a Onda.",
            message="Sem pressa. Acompanhe o círculo suave no seu próprio ritmo.",
            mood="pausa",
            animated=anim,
            tag="Modo Pausa",
            stars=state.level,
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        render_breathing_orb(
            cycles_done=int(st.session_state.breath_cycles),
            animated=anim,
        ),
        unsafe_allow_html=True,
    )

    c_b1, c_b2 = st.columns([1.4, 1.0])
    with c_b1:
        if st.button("Concluí 1 ciclo (+15 pts)", key="breath_cycle_btn"):
            st.session_state.breath_cycles += 1
            _mark_milestone("cuidado")
            _persist_active_space()
            st.rerun()
    with c_b2:
        if st.button("Voltar ao app", key="exit_pause_bottom", type="secondary"):
            st.session_state.pause_mode = False
            st.session_state.onda_checkin = "neutral"
            st.rerun()

    st.caption("Duração da pausa para o aviso da equipe:")
    mins = st.radio(
        "Duração da pausa",
        options=[5, 10, 15],
        format_func=lambda m: f"{m} minutos",
        horizontal=True,
        label_visibility="collapsed",
        index=[5, 10, 15].index(st.session_state.pause_minutes),
    )
    st.session_state.pause_minutes = mins

    st.caption("Aviso pronto para copiar:")
    st.code(
        f"Estou fazendo uma pausa curta de {mins} minutos para recarregar o foco e retorno em seguida.",
        language=None,
    )


def _render_agreement_hero_card(ag: WorkAgreement) -> None:
    """Exibe uma prévia visual elegante do Cartão de Combinados."""
    note_html = (
        f'<div class="agreement-hero-item"><span>Combinado extra</span>{html.escape(ag.personal_note)}</div>'
        if ag.personal_note
        else ""
    )
    st.markdown(
        compact_html(
            f"""
<div class="agreement-hero-card">
  <div class="agreement-hero-top">
    <div class="agreement-hero-name">Cartão de {html.escape(ag.preferred_name)}</div>
    <span class="ressona-pill">Energia hoje: {ag.daily_battery}%</span>
  </div>
  <div class="agreement-hero-grid">
    <div class="agreement-hero-item"><span>Receber tarefas</span>{html.escape(CHANNEL_LABELS[ag.channel])}</div>
    <div class="agreement-hero-item"><span>Reuniões</span>{html.escape(MEETING_LABELS[ag.meetings])}</div>
    <div class="agreement-hero-item"><span>Foco e pausas</span>{html.escape(FOCUS_LABELS[ag.focus])}</div>
    <div class="agreement-hero-item"><span>Retornos</span>{html.escape(FEEDBACK_LABELS[ag.feedback])}</div>
    <div class="agreement-hero-item"><span>Mudança de prioridade</span>{html.escape(PRIORITY_LABELS[ag.priority_change])}</div>
    {note_html}
  </div>
</div>
"""
        ),
        unsafe_allow_html=True,
    )


def _render_tab_agreement() -> None:
    ag: WorkAgreement = st.session_state.agreement

    st.markdown(
        compact_html(
            """
<div class="section-head">Meu Acordo de Trabalho</div>
<p class="section-sub">Defina como você rende melhor sem precisar expor diagnósticos ou detalhes pessoais.</p>
"""
        ),
        unsafe_allow_html=True,
    )

    if st.session_state.get("loaded_from_link"):
        st.info(f"Combinado compartilhado por {ag.preferred_name}.")

    step = st.radio(
        "Etapa",
        options=[1, 2],
        format_func=lambda s: "1. Combinados" if s == 1 else "2. Cartão pronto",
        horizontal=True,
        label_visibility="collapsed",
        index=0 if st.session_state.agreement_step == 1 else 1,
    )
    st.session_state.agreement_step = step

    if step == 1:
        col_left, col_right = st.columns(2, gap="large")
        with col_left:
            preferred_name = st.text_input(
                "Como prefere ser chamado(a)?",
                value=ag.preferred_name,
                max_chars=60,
            )
            channel = st.selectbox(
                "Como prefere receber tarefas?",
                options=list(CHANNEL_LABELS.keys()),
                format_func=lambda k: CHANNEL_LABELS[k],
                index=list(CHANNEL_LABELS.keys()).index(ag.channel),
            )
            meetings = st.selectbox(
                "O que ajuda nas reuniões?",
                options=list(MEETING_LABELS.keys()),
                format_func=lambda k: MEETING_LABELS[k],
                index=list(MEETING_LABELS.keys()).index(ag.meetings),
            )
        with col_right:
            daily_battery = st.slider(
                "Sua energia hoje (%)",
                min_value=20,
                max_value=100,
                value=int(ag.daily_battery),
                step=5,
            )
            focus = st.selectbox(
                "Como proteger foco e pausas?",
                options=list(FOCUS_LABELS.keys()),
                format_func=lambda k: FOCUS_LABELS[k],
                index=list(FOCUS_LABELS.keys()).index(ag.focus),
            )
            feedback = st.selectbox(
                "Como prefere receber retornos?",
                options=list(FEEDBACK_LABELS.keys()),
                format_func=lambda k: FEEDBACK_LABELS[k],
                index=list(FEEDBACK_LABELS.keys()).index(ag.feedback),
            )

        with st.expander("Mais opções", expanded=False):
            priority_change = st.selectbox(
                "Quando uma prioridade muda",
                options=list(PRIORITY_LABELS.keys()),
                format_func=lambda k: PRIORITY_LABELS[k],
                index=list(PRIORITY_LABELS.keys()).index(ag.priority_change),
            )
            personal_note = st.text_input(
                "Outro combinado (sem laudo ou diagnóstico)",
                value=ag.personal_note,
                max_chars=140,
                placeholder="Ex.: Avisar 15 min antes de ligações rápidas.",
            )
            if contains_clinical_disclosure(personal_note):
                st.warning(
                    "Privacidade: não precisa informar laudo ou diagnóstico. Escreva apenas o ajuste prático."
                )

        updated = WorkAgreement(
            preferred_name=sanitize_text(preferred_name, 60) or "Você",
            channel=channel,
            meetings=meetings,
            focus=focus,
            feedback=feedback,
            priority_change=priority_change,
            daily_battery=daily_battery,
            personal_note=sanitize_text(personal_note, 140),
        )
        if updated != st.session_state.agreement:
            st.session_state.agreement = updated
            _mark_milestone("acordo")
            _persist_active_space()

        if st.button("Ver meu Cartão pronto (+20 pts)", key="go_to_card_btn"):
            _mark_milestone("acordo")
            st.session_state.agreement_step = 2
            st.rerun()
    else:
        _mark_milestone("acordo")
        _render_agreement_hero_card(ag)
        token = encode_agreement_token(ag)
        card_text = format_agreement_card_text(ag)
        st.caption("Versão em texto para colar no chat ou e-mail:")
        st.code(card_text, language=None)

        c_a, c_b, c_c = st.columns(3)
        with c_a:
            if st.button("Gerar link", key="save_query_btn"):
                st.query_params["acordo"] = token
                st.success("Link pronto! Copie o endereço lá em cima.")
        with c_b:
            st.download_button(
                "Baixar .txt",
                data=card_text.encode("utf-8"),
                file_name="meu-cartao-ressona.txt",
                mime="text/plain",
                key="download_card_btn",
            )
        with c_c:
            if st.button("Editar", key="back_to_edit_btn", type="secondary"):
                st.session_state.agreement_step = 1
                st.rerun()


def _render_tab_translator() -> None:
    st.markdown(
        compact_html(
            """
<div class="section-head">Tradutor de Literalidade</div>
<p class="section-sub">Transforme mensagens vagas em passos diretos, sem subtexto ou ambiguidades.</p>
"""
        ),
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.05, 1.15], gap="large")

    with col_left:
        sectors = list(SECTOR_EXAMPLES.keys())
        selected_sector = st.selectbox(
            "Exemplo (opcional)",
            options=sectors,
            index=sectors.index(st.session_state.demand_sector),
        )
        if selected_sector != st.session_state.demand_sector:
            st.session_state.demand_sector = selected_sector
            st.session_state.demand_text = SECTOR_EXAMPLES[selected_sector]
            st.session_state.reply_variant = 0
            st.rerun()

        user_msg = st.text_area(
            "Mensagem recebida",
            value=st.session_state.demand_text,
            placeholder="Ex.: Oi! Preciso daquele relatório até o final do dia, se der tempo. Sem pressão, mas seria ótimo ver como está.",
            height=135,
        )
        st.session_state.demand_text = user_msg

        result = _translate_cached(user_msg)
        if result.literal_steps:
            _mark_milestone("tradutor")
            tags = [
                f"• {len(result.literal_steps)} passo(s) claro(s)",
                f"• Prazo: {result.deadline_hint}",
            ]
            if result.detected_ambiguities:
                tags.append(f"• {len(result.detected_ambiguities)} ponto(s) vago(s)")
            else:
                tags.append("• Mensagem direta")

            tags_html = "".join(
                f'<span class="intent-tag">{html.escape(t)}</span>' for t in tags
            )
            st.markdown(
                compact_html(f'<div class="intent-tags">{tags_html}</div>'),
                unsafe_allow_html=True,
            )
            st.markdown(
                compact_html(
                    f"""
<div class="calm-card">
  <strong>Em linguagem direta</strong>
  <p style="margin:0.3rem 0 0 0;">{html.escape(result.literal_rewrite)}</p>
</div>
"""
                ),
                unsafe_allow_html=True,
            )

    with col_right:
        if not result.literal_steps:
            st.markdown(
                compact_html(
                    """
<div class="calm-card">
  <strong>Pronto para traduzir</strong>
  <p style="margin:0.35rem 0 0 0;">Cole uma mensagem à esquerda ou escolha um exemplo para ver os passos objetivos, o nível de ambiguidade e uma resposta pronta para copiar.</p>
</div>
"""
                ),
                unsafe_allow_html=True,
            )
            return

        st.markdown("**Passos claros (cada item soma +5 pts)**")
        msg_sig = str(abs(hash(user_msg.strip())))[:8]
        checked_count = 0
        for idx, step_text in enumerate(result.literal_steps):
            if st.checkbox(step_text, key=f"tr_step_{msg_sig}_{idx}"):
                checked_count += 1

        if checked_count > int(st.session_state.get("steps_checked_total", 0)):
            st.session_state.steps_checked_total = checked_count
            _persist_active_space()

        total_steps = len(result.literal_steps)
        st.progress(checked_count / max(1, total_steps))
        if checked_count == total_steps:
            st.success(f"Tudo concluído ({checked_count}/{total_steps}). Bom trabalho no seu ritmo.")
        else:
            st.caption(f"Progresso: {checked_count} de {total_steps} passos concluídos.")

        st.markdown(
            render_ambiguity_meter(len(result.detected_ambiguities)),
            unsafe_allow_html=True,
        )

        if result.ready_replies:
            st.markdown("**Sugestão de resposta direta**")
            idx_reply = st.session_state.reply_variant % len(result.ready_replies)
            st.code(result.ready_replies[idx_reply], language=None)
            if len(result.ready_replies) > 1:
                if st.button(
                    "Ver alternativa de resposta",
                    key="switch_reply_tone_btn",
                    type="secondary",
                ):
                    st.session_state.reply_variant += 1
                    st.rerun()

        if result.detected_ambiguities:
            with st.expander(
                f"O que ficou vago ({len(result.detected_ambiguities)})",
                expanded=False,
            ):
                for label, action in result.detected_ambiguities:
                    st.markdown(f"- **{label}:** {action}")


def _render_tab_team_plan() -> None:
    ag: WorkAgreement = st.session_state.agreement

    st.markdown(
        compact_html(
            """
<div class="section-head">Organização da Equipe</div>
<p class="section-sub">Equilibre tarefas respeitando o formato de contato, o foco e a energia de cada pessoa.</p>
"""
        ),
        unsafe_allow_html=True,
    )

    p1, p2, p3 = st.columns(3)
    with p1:
        if st.button("Dia equilibrado", key="preset_balanced", type="secondary"):
            st.session_state.team_channel_w = 8
            st.session_state.team_focus_w = 8
            st.session_state.team_battery_w = 8
            _mark_milestone("equipe")
            st.rerun()
    with p2:
        if st.button("Foco profundo", key="preset_focus", type="secondary"):
            st.session_state.team_channel_w = 9
            st.session_state.team_focus_w = 10
            st.session_state.team_battery_w = 7
            _mark_milestone("equipe")
            st.rerun()
    with p3:
        if st.button("Energia baixa", key="preset_low_energy", type="secondary"):
            st.session_state.team_channel_w = 7
            st.session_state.team_focus_w = 8
            st.session_state.team_battery_w = 10
            _mark_milestone("equipe")
            st.rerun()

    c1, c2, c3 = st.columns(3)
    with c1:
        channel_pref = st.slider(
            "Contato", 1, 10, int(st.session_state.team_channel_w), key="team_channel_w"
        )
    with c2:
        focus_pref = st.slider(
            "Foco", 1, 10, int(st.session_state.team_focus_w), key="team_focus_w"
        )
    with c3:
        battery_pref = st.slider(
            "Energia", 1, 10, int(st.session_state.team_battery_w), key="team_battery_w"
        )

    if (channel_pref, focus_pref, battery_pref) != (8, 9, 9):
        _mark_milestone("equipe")

    result = _run_cached_plan(
        user_name=ag.preferred_name,
        user_channel=ag.channel,
        user_battery=int(ag.daily_battery),
        channel_weight=channel_pref / 10.0,
        focus_weight=focus_pref / 10.0,
        battery_weight=battery_pref / 10.0,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            compact_html(
                f"""
<div class="metric-box">
  <div class="metric-value">-{result.friction_reduction_pct:.0f}%</div>
  <div class="metric-label">Menos desgaste</div>
</div>
"""
            ),
            unsafe_allow_html=True,
        )
    with m2:
        in_sync = sum(1 for item in result.assignments if item.channel_match)
        st.markdown(
            compact_html(
                f"""
<div class="metric-box">
  <div class="metric-value">{in_sync}/{len(result.assignments)}</div>
  <div class="metric-label">No formato certo</div>
</div>
"""
            ),
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            compact_html(
                f"""
<div class="metric-box">
  <div class="metric-value">{len(result.assignments)} tarefas</div>
  <div class="metric-label">Carga equilibrada</div>
</div>
"""
            ),
            unsafe_allow_html=True,
        )

    cols = st.columns(2, gap="medium")
    for idx, item in enumerate(result.assignments):
        sync_badge = "Em sintonia" if item.channel_match else "Ajustar formato"
        with cols[idx % 2]:
            st.markdown(
                compact_html(
                    f"""
<div class="calm-card">
  <strong>{html.escape(item.task_title)}</strong><br/>
  <span class="ressona-pill">{html.escape(item.member_name)}</span>
  <span class="ressona-pill">{sync_badge}</span>
  <p style="margin:0.4rem 0 0 0;">{html.escape(item.human_reason)} (esforço {item.effort_points}/5).</p>
</div>
"""
                ),
                unsafe_allow_html=True,
            )

    with st.expander("Energia da equipe e guia para lideranças", expanded=False):
        for name, stats in result.member_loads.items():
            ratio = min(1.0, stats["effort"] / max(1.0, stats["max_load"]))
            st.write(
                f"**{name}** | Carga: {int(stats['effort'])}/{int(stats['max_load'])} | Energia: {int(stats['battery'])}%"
            )
            st.progress(ratio)
        guide = build_manager_microactions(ag)
        st.markdown("**3 ações simples desta semana**")
        for action in guide["weekly_actions"]:
            st.markdown(f"- {action}")
        st.markdown("**Acompanhamento em 30 / 60 / 90 dias**")
        for step in guide["milestones_30_60_90"]:
            st.markdown(f"- {step}")


def _render_tab_calm_map() -> None:
    st.markdown(
        compact_html(
            """
<div class="section-head">Mapa Calmo</div>
<p class="section-sub">Encontre parques, praças e bibliotecas tranquilas perto de você para pausas de recarga.</p>
"""
        ),
        unsafe_allow_html=True,
    )

    col_in, col_btn = st.columns([3.4, 1.0], vertical_alignment="bottom")
    with col_in:
        place_query = st.text_input(
            "Cidade ou bairro",
            value=st.session_state.map_query,
            placeholder="Ex.: Boa Viagem, Recife",
            key="calm_map_input",
        )
    with col_btn:
        search_clicked = st.button("Buscar", key="calm_map_search_btn")

    if search_clicked and place_query.strip():
        st.session_state.map_query = place_query.strip()
        _mark_milestone("cuidado")

    map_filter = st.radio(
        "Filtrar locais",
        options=["Todos", "Parques e praças", "Bibliotecas"],
        horizontal=True,
        label_visibility="collapsed",
        index=["Todos", "Parques e praças", "Bibliotecas"].index(
            st.session_state.map_filter
        ),
    )
    st.session_state.map_filter = map_filter

    active_query = st.session_state.map_query.strip()
    if not active_query:
        return

    with st.spinner("Carregando mapa..."):
        lat, lon, display_name, refuges = _search_refuges_cached(active_query)

    if lat is None or lon is None:
        st.info("Não encontrei esse local agora. Tente informar bairro e cidade.")
        return

    if map_filter == "Parques e praças":
        filtered = [r for r in refuges if "biblioteca" not in r.category.lower()]
    elif map_filter == "Bibliotecas":
        filtered = [r for r in refuges if "biblioteca" in r.category.lower()]
    else:
        filtered = list(refuges)

    points = [{"lat": lat, "lon": lon}]
    for ref in filtered:
        points.append({"lat": ref.lat, "lon": ref.lon})

    st.map(points, zoom=13, use_container_width=True)

    if not filtered:
        st.caption(
            f"{display_name}. Nenhum local encontrado nessa categoria em até 2 km."
        )
        return

    st.caption(f"{len(filtered)} local(is) calmo(s) perto de {display_name}.")
    cols = st.columns(2, gap="medium")
    for idx, ref in enumerate(filtered):
        with cols[idx % 2]:
            st.markdown(
                compact_html(
                    f"""
<div class="calm-card">
  <strong>{html.escape(ref.name)}</strong><br/>
  <span class="ressona-pill">{html.escape(ref.category)}</span>
  <span class="ressona-pill">~{ref.distance_m} m</span>
  <p style="margin:0.35rem 0 0 0;">
    <a href="{html.escape(ref.osm_url)}" target="_blank" rel="noopener">Ver no mapa</a>
  </p>
</div>
"""
                ),
                unsafe_allow_html=True,
            )


def main() -> None:
    _init_state()
    st.markdown(
        build_custom_css(
            visual_mode=st.session_state.visual_mode,
            large_font=st.session_state.large_font,
            gentle_animations=st.session_state.gentle_animations,
        ),
        unsafe_allow_html=True,
    )

    _render_clean_header()

    if st.session_state.pause_mode:
        _render_pause_mode()
        return

    st.markdown(
        render_syntony_hud(_current_syntony(), st.session_state.milestones),
        unsafe_allow_html=True,
    )
    _render_floating_mascot()

    tab_acordo, tab_tradutor, tab_plano, tab_mapa = st.tabs(
        ["Meu Acordo", "Tradutor", "Equipe", "Mapa Calmo"]
    )
    with tab_acordo:
        _render_tab_agreement()
    with tab_tradutor:
        _render_tab_translator()
    with tab_plano:
        _render_tab_team_plan()
    with tab_mapa:
        _render_tab_calm_map()


if __name__ == "__main__":
    main()
