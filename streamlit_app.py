"""Ressona: aplicativo web neuroinclusivo com comunicação literal e IBM Qiskit QAOA.

Projetado prioritariamente para pessoas com TEA e pessoas neurodivergentes:
linguagem simples para todas as pessoas, ícones limpos (sol/lua, acessibilidade,
espaço estilo Dontpad com exclusão imediata), mascote Onda flutuante e Mapa Calmo.
"""

from __future__ import annotations

import html
import json
from urllib.parse import quote, urlencode
from dataclasses import asdict

import streamlit as st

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
from src.ui.mascot import get_onda_reaction, render_floating_onda, render_onda_guide, render_onda_svg
from src.ui.styles import build_custom_css

st.set_page_config(
    page_title="Ressona",
    page_icon="data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20viewBox%3D%270%200%2056%2056%27%3E%3Crect%20width%3D%2756%27%20height%3D%2756%27%20rx%3D%2718%27%20fill%3D%27%23d7eee4%27%2F%3E%3Cpath%20d%3D%27M7%2034q1-15%2013-14c9%203%2011-13%2019-11%201%207-5%2012%201%2014%208%201%2011%206%2010%2013-2%2012-38%2014-43-2Z%27%20fill%3D%27%2365b6a7%27%20stroke%3D%27%23204c47%27%20stroke-width%3D%272.2%27%2F%3E%3Cpath%20d%3D%27M19%2031q2%204%205%200m10%200q2%204%205%200m-14%206q3%203%206%200%27%20fill%3D%27none%27%20stroke%3D%27%23204c47%27%20stroke-width%3D%272.5%27%20stroke-linecap%3D%27round%27%2F%3E%3C%2Fsvg%3E",
    layout="centered",
    initial_sidebar_state="collapsed",
)


@st.cache_data(show_spinner=False)
def _run_cached_qaoa(
    user_name: str,
    user_channel: str,
    user_battery: int,
    channel_weight: float,
    focus_weight: float,
    battery_weight: float,
    qaoa_layers: int,
    nisq_noise: float,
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
        qaoa_layers=qaoa_layers,
        nisq_noise_rate=nisq_noise,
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


def _persist_active_space() -> None:
    """Salva automaticamente no espaço estilo Dontpad ativo."""
    slug = st.session_state.get("active_space", "")
    if not slug:
        return
    ag: WorkAgreement = st.session_state.agreement
    payload = {
        "agreement": asdict(ag),
        "visual_mode": st.session_state.visual_mode,
        "large_font": st.session_state.large_font,
        "gentle_animations": st.session_state.gentle_animations,
    }
    try:
        save_space(slug, payload)
    except (OSError, ValueError):
        st.error("Não foi possível salvar. Seus ajustes continuam nesta tela.")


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
    st.session_state.gentle_animations = bool(data.get("gentle_animations", False))
    st.session_state.active_space = slug


def _init_state() -> None:
    defaults = {
        "visual_mode": "Modo Calmo",
        "large_font": False,
        "gentle_animations": False,
        "pause_mode": False,
        "onda_checkin": "neutral",
        "onda_tip_idx": 0,
        "agreement_step": 1,
        "active_space": "",
        "demand_sector": "Digite sua própria mensagem",
        "demand_text": "",
        "map_query": "",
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


def _render_clean_header() -> None:
    """Cabeçalho minimalista com ícones limpos: Ressona | 🌙/☀️ | ♿ | 📂 | Pausa."""
    left, theme_col, a11y_col, space_col, pause_col = st.columns(
        [3.2, 0.58, 0.62, 0.62, 0.92], vertical_alignment="center"
    )
    with left:
        space = st.session_state.get("active_space", "")
        badge = (
            f'<div class="ressona-space-badge">/{html.escape(space)}</div>'
            if space
            else ""
        )
        st.markdown(
            f'<div><div class="ressona-brand">Ressona</div>{badge}</div>',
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

    with a11y_col:
        with st.popover("♿", help="Acessibilidade e conforto visual", use_container_width=True):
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
                "Movimento suave da Onda", value=st.session_state.gentle_animations
            )
            if new_font != st.session_state.large_font or new_anim != st.session_state.gentle_animations:
                st.session_state.large_font = new_font
                st.session_state.gentle_animations = new_anim
                _persist_active_space()
                st.rerun()

            st.markdown("**Conversar com a Onda**")
            o1, o2 = st.columns(2)
            with o1:
                if st.button("Estou bem", key="onda_good_pop", type="secondary"):
                    st.session_state.onda_checkin = "good"
                    st.rerun()
            with o2:
                if st.button("Dica", key="onda_tip_pop", type="secondary"):
                    st.session_state.onda_checkin = "tip"
                    st.session_state.onda_tip_idx += 1
                    st.rerun()

    with space_col:
        with st.popover("📂", help="Meu espaço salvo (sem senha)", use_container_width=True):
            st.markdown("**Meu espaço (sem senha)**")
            st.caption("Quem souber o nome poderá ler, alterar ou excluir este espaço. Use um apelido e guarde apenas combinados de trabalho.")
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
                st.caption(f"Endereço ativo: `?espaco={current}`")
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
                        if "espaco" in st.query_params:
                            del st.query_params["espaco"]
                        st.rerun()

    with pause_col:
        label = "Sair" if st.session_state.pause_mode else "Pausa"
        if st.button(label, key="toggle_pause_btn", help="Fazer uma pausa rápida"):
            st.session_state.pause_mode = not st.session_state.pause_mode
            st.rerun()


def _render_floating_mascot() -> None:
    """Renderiza a mascote Onda flutuando discretamente no canto da tela."""
    ag: WorkAgreement = st.session_state.agreement
    anim = bool(st.session_state.gentle_animations)
    mood, _, title, message = get_onda_reaction(
        user_name=ag.preferred_name,
        battery=ag.daily_battery,
        checkin=st.session_state.onda_checkin,
        tip_index=st.session_state.onda_tip_idx,
    )
    st.markdown(
        render_floating_onda(title=title, message=message, mood=mood, animated=anim),
        unsafe_allow_html=True,
    )


def _render_pause_mode() -> None:
    anim = bool(st.session_state.gentle_animations)
    st.markdown(
        render_onda_guide(
            title="Sem pressa. Respire junto com a Onda.",
            message="Inspire contando até 4, segure por 4 segundos e solte devagar contando até 4.",
            mood="pausa",
            animated=anim,
            tag="Modo Pausa",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
<div class="pause-box">
  <strong>Respiração 4 / 4 / 4</strong>
  <ol style="margin-bottom:0;">
    <li><strong>Inspire</strong> devagar (1, 2, 3, 4).</li>
    <li><strong>Segure</strong> o ar com suavidade (1, 2, 3, 4).</li>
    <li><strong>Solte</strong> o ar relaxando os ombros (1, 2, 3, 4).</li>
  </ol>
</div>
""",
        unsafe_allow_html=True,
    )
    st.caption("Mensagem pronta para avisar a equipe:")
    st.code(
        "Estou fazendo uma pausa curta de 10 minutos para recarregar o foco e retorno em seguida.",
        language=None,
    )

    if st.button("Voltar", key="exit_pause_bottom"):
        st.session_state.pause_mode = False
        st.session_state.onda_checkin = "neutral"
        st.rerun()


def _render_tab_agreement() -> None:
    ag: WorkAgreement = st.session_state.agreement

    if st.session_state.get("loaded_from_link"):
        st.info(
            f"Combinado compartilhado por {ag.preferred_name}. Nenhum dado médico foi pedido."
        )

    step = st.radio(
        "Etapa",
        options=[1, 2],
        format_func=lambda s: "1. Meus combinados"
        if s == 1
        else "2. Cartão pronto",
        horizontal=True,
        label_visibility="collapsed",
        index=0 if st.session_state.agreement_step == 1 else 1,
    )
    st.session_state.agreement_step = step

    if step == 1:
        c1, c2 = st.columns([1.3, 1.7])
        with c1:
            preferred_name = st.text_input(
                "Qual nome você quer usar?",
                value=ag.preferred_name,
                max_chars=60,
            )
        with c2:
            daily_battery = st.slider(
                "Sua energia hoje (%)",
                min_value=20,
                max_value=100,
                value=int(ag.daily_battery),
                step=5,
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
        focus = st.selectbox(
            "Como proteger seu foco e pausas?",
            options=list(FOCUS_LABELS.keys()),
            format_func=lambda k: FOCUS_LABELS[k],
            index=list(FOCUS_LABELS.keys()).index(ag.focus),
        )

        with st.expander("Mais opções", expanded=False):
            feedback = st.selectbox(
                "Como prefere receber retornos?",
                options=list(FEEDBACK_LABELS.keys()),
                format_func=lambda k: FEEDBACK_LABELS[k],
                index=list(FEEDBACK_LABELS.keys()).index(ag.feedback),
            )
            priority_change = st.selectbox(
                "Quando uma prioridade muda",
                options=list(PRIORITY_LABELS.keys()),
                format_func=lambda k: PRIORITY_LABELS[k],
                index=list(PRIORITY_LABELS.keys()).index(ag.priority_change),
            )
            personal_note = st.text_input(
                "Outro combinado (não precisa informar laudo)",
                value=ag.personal_note,
                max_chars=140,
                placeholder="Ex.: Avisar 15 min antes de ligações rápidas.",
            )
            if contains_clinical_disclosure(personal_note):
                st.warning(
                    "Privacidade: você não precisa informar laudo ou diagnóstico. Escreva apenas o ajuste prático."
                )

        if contains_clinical_disclosure(preferred_name) or contains_clinical_disclosure(personal_note):
            st.info("Retire o dado de saúde para salvar e continuar.")
            return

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
            _persist_active_space()

        if st.button("Ver meu cartão", key="go_to_card_btn", type="primary"):
            st.session_state.agreement_step = 2
            st.rerun()
    else:
        token = encode_agreement_token(ag)
        card_text = format_agreement_card_text(ag)
        st.caption("Copie e envie para sua equipe:")
        st.code(card_text, language=None)

        c_a, c_b = st.columns(2)
        with c_a:
            if st.button("Gerar link para compartilhar", key="save_query_btn"):
                base = st.context.url.split("?")[0]
                st.code(base + "?" + urlencode({"acordo": token}), language=None)
        with c_b:
            if st.button("Voltar e editar", key="back_to_edit_btn", type="secondary"):
                st.session_state.agreement_step = 1
                st.rerun()


def _render_tab_translator() -> None:
    user_msg = st.text_area(
        "Cole ou digite qualquer mensagem que recebeu",
        value=st.session_state.demand_text,
        placeholder="Ex.: Oi, dá uma olhada no relatório pra ontem e alinha com o pessoal antes da call.",
        height=100,
    )
    st.session_state.demand_text = user_msg

    result = translate_demand(user_msg)
    if not result.literal_steps:
        st.caption("Assim que você colar uma mensagem, a tradução literal aparece aqui.")
        return

    st.markdown(
        f"""
<div class="calm-card">
  <strong>Em linguagem direta</strong>
  <p style="margin:0.3rem 0 0.45rem 0;">{html.escape(result.literal_rewrite)}</p>
  <strong>Prazo:</strong> {html.escape(result.deadline_hint)}
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("**Passos extraídos da sua mensagem**")
    for step in result.literal_steps:
        st.text(step)

    if result.ready_replies:
        st.markdown("**Resposta pronta para enviar**")
        st.code(result.ready_replies[0], language=None)

    if result.detected_ambiguities:
        with st.expander(
            f"O que estava pouco claro ({len(result.detected_ambiguities)})",
            expanded=False,
        ):
            for label, action in result.detected_ambiguities:
                st.markdown(f"- **{label}:** {action}")
            if len(result.ready_replies) > 1:
                st.code(result.ready_replies[1], language=None)


def _render_tab_team_plan() -> None:
    ag: WorkAgreement = st.session_state.agreement

    c1, c2, c3 = st.columns(3)
    with c1:
        channel_pref = st.slider("Formato de contato", 1, 10, 8)
    with c2:
        focus_pref = st.slider("Proteger foco", 1, 10, 9)
    with c3:
        battery_pref = st.slider("Respeitar energia", 1, 10, 9)

    from src.quantum.qaoa_engine import QISKIT_AVAILABLE
    if not QISKIT_AVAILABLE:
        st.info("O cálculo da equipe está indisponível agora. Você pode continuar usando as outras áreas.")
        return
    st.caption("Este exemplo usa as tarefas de uma equipe e as preferências do seu acordo.")
    result = _run_cached_qaoa(
        user_name=ag.preferred_name,
        user_channel=ag.channel,
        user_battery=int(ag.daily_battery),
        channel_weight=channel_pref / 10.0,
        focus_weight=focus_pref / 10.0,
        battery_weight=battery_pref / 10.0,
        qaoa_layers=2,
        nisq_noise=0.04,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            f"""
<div class="metric-box">
  <div class="metric-value">-{result.friction_reduction_pct:.0f}%</div>
  <div class="metric-label">Menos desgaste</div>
</div>
""",
            unsafe_allow_html=True,
        )
    with m2:
        in_sync = sum(1 for item in result.assignments if item.channel_match)
        st.markdown(
            f"""
<div class="metric-box">
  <div class="metric-value">{in_sync}/{len(result.assignments)}</div>
  <div class="metric-label">No formato certo</div>
</div>
""",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
<div class="metric-box">
  <div class="metric-value">{len(result.assignments)} tarefas</div>
  <div class="metric-label">Tarefas distribuídas</div>
</div>
""",
            unsafe_allow_html=True,
        )

    for item in result.assignments:
        sync_badge = "Em sintonia" if item.channel_match else "Ajustar formato"
        st.markdown(
            f"""
<div class="calm-card">
  <strong>{html.escape(item.task_title)}</strong><br/>
  <span class="ressona-pill">{html.escape(item.member_name)}</span>
  <span class="ressona-pill">{sync_badge}</span>
  <p style="margin:0.4rem 0 0 0;">{html.escape(item.human_reason)} (esforço {item.effort_points}/5).</p>
</div>
""",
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

    with st.expander("Como este plano foi calculado (detalhes técnicos)", expanded=False):
        st.caption(
            "Para quem quiser conferir os bastidores: o Ressona usa otimização quântica "
            "com IBM Qiskit (QAOA) para combinar tarefas respeitando a energia e o formato "
            "de cada pessoa."
        )
        st.write(f"**Motor:** {result.engine_label} ({result.num_qubits} qubits)")
        st.write(
            f"Sem acordo: `{result.naive_friction}` | Plano otimizado: `{result.quantum_friction}` | "
            f"Referência exata: `{result.classical_exact_friction}` | Qualidade: `{result.approximation_ratio}`"
        )
        st.code(result.openqasm3, language="text")
        export_payload = {
            "engine": result.engine_label,
            "qiskit_version": result.qiskit_version,
            "num_qubits": result.num_qubits,
            "circuit_depth": result.circuit_depth,
            "friction_reduction_pct": result.friction_reduction_pct,
            "approximation_ratio": result.approximation_ratio,
            "assignments": [asdict(a) for a in result.assignments],
        }
        st.download_button(
            "Baixar dados técnicos (JSON)",
            data=json.dumps(export_payload, ensure_ascii=False, indent=2),
            file_name="ressona_plano_equipe.json",
            mime="application/json",
        )


def _render_tab_calm_map() -> None:
    """Mapa interativo de refúgios calmos via OpenStreetMap (Nominatim + Overpass)."""
    col_in, col_btn = st.columns([3.0, 1.0], vertical_alignment="bottom")
    with col_in:
        place_query = st.text_input(
            "Buscar parques, praças e bibliotecas calmas",
            value=st.session_state.map_query,
            placeholder="Ex.: Boa Viagem, Recife",
            key="calm_map_input",
        )
    with col_btn:
        search_clicked = st.button("Buscar", key="calm_map_search_btn")

    if search_clicked and place_query.strip():
        st.session_state.map_query = place_query.strip()

    active_query = st.session_state.map_query.strip()
    if not active_query:
        return

    with st.spinner("Carregando mapa..."):
        lat, lon, display_name, refuges = _search_refuges_cached(active_query)

    if lat is None or lon is None:
        st.info("Não encontrei esse local agora. Tente informar bairro e cidade.")
        return

    choices = sorted({r.category for r in refuges})
    if choices:
        category = st.selectbox("Tipo de lugar", ["Todos", *choices])
        if category != "Todos":
            refuges = [r for r in refuges if r.category == category]
    points = [{"lat": lat, "lon": lon}]
    for ref in refuges:
        points.append({"lat": ref.lat, "lon": ref.lon})

    st.map(points, zoom=13, use_container_width=True)

    if not refuges:
        st.caption(f"{display_name}. Nenhum parque ou biblioteca encontrado em 2 km.")
        return

    st.caption(f"Perto de {display_name}. Distâncias em linha reta. O nível de ruído pode variar.")
    for ref in refuges:
        st.markdown(
            f"""
<div class="calm-card">
  <strong>{html.escape(ref.name)}</strong><br/>
  <span class="ressona-pill">{html.escape(ref.category)}</span>
  <span class="ressona-pill">~{ref.distance_m} m</span>
  <p style="margin:0.35rem 0 0 0;">
    <a href="https://www.openstreetmap.org/directions?engine=fossgis_osrm_foot&amp;route={lat},{lon}%3B{ref.lat},{ref.lon}" target="_blank" rel="noopener">Ver rota a pé</a>
  </p>
</div>
""",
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

    with st.container(key="cabecalho"):
        _render_clean_header()

    if st.session_state.pause_mode:
        _render_pause_mode()
        return

    sections = {
        "Meu acordo": _render_tab_agreement,
        "Tradutor": _render_tab_translator,
        "Equipe": _render_tab_team_plan,
        "Mapa calmo": _render_tab_calm_map,
    }
    with st.container(key="navegacao"):
        section = st.radio("O que você quer fazer?", list(sections), horizontal=True, key="section")
    titles = {
        "Meu acordo": "Combine como prefere trabalhar",
        "Tradutor": "Entenda uma mensagem",
        "Equipe": "Distribua as tarefas",
        "Mapa calmo": "Encontre um lugar por perto",
    }
    with st.container(key="painel_ativo"):
        st.subheader(titles[section])
        sections[section]()
    with st.container(key="suporte_onda"):
        with st.popover("Onda", help="Abrir a mascote e escolher uma ajuda"):
            _render_floating_mascot()
            if st.button("Mostrar uma dica", key="onda_dica"):
                st.session_state.onda_checkin = "tip"
                st.session_state.onda_tip_idx += 1
                st.rerun()
            if st.button("Quero uma pausa", key="onda_pausa"):
                st.session_state.pause_mode = True
                st.rerun()


if __name__ == "__main__":
    main()
