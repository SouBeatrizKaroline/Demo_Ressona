"""Ressona: aplicativo web neuroinclusivo com comunicação literal e IBM Qiskit QAOA.

Projetado prioritariamente para pessoas com TEA e pessoas neurodivergentes:
interface limpa, alternância sol/lua para modo noturno, mascote Onda flutuante
e interativa, e privacidade por padrão (LGPD).
"""

from __future__ import annotations

import html
import json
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
from src.ui.mascot import get_onda_reaction, render_floating_onda, render_onda_guide
from src.ui.styles import build_custom_css

st.set_page_config(
    page_title="Ressona | Trabalho em Sintonia",
    page_icon="🌿",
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
        return None, []
    lat, lon, display_name = geo
    refuges = find_calm_refuges(lat, lon, radius_m=1800, limit=5)
    return display_name, refuges


def _init_state() -> None:
    defaults = {
        "visual_mode": "Modo Calmo",
        "large_font": False,
        "gentle_animations": True,
        "pause_mode": False,
        "onda_checkin": "neutral",
        "onda_tip_idx": 0,
        "agreement_step": 1,
        "demand_text": SECTOR_EXAMPLES["Tecnologia"],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    shared_token = st.query_params.get("acordo", "")
    if shared_token and "agreement" not in st.session_state:
        try:
            st.session_state.agreement = decode_agreement_token(str(shared_token))
            st.session_state.loaded_from_link = True
        except Exception:
            st.session_state.loaded_from_link = False

    if "agreement" not in st.session_state:
        st.session_state.agreement = WorkAgreement(
            preferred_name="Você",
            channel="async_text",
            meetings="agenda_before",
            focus="deep_blocks",
            feedback="literal_written",
            priority_change="explicit_tradeoff",
            daily_battery=75,
            personal_note="",
        )
        st.session_state.loaded_from_link = False


def _render_clean_header() -> None:
    """Cabeçalho limpo: marca à esquerda; sol/lua, conforto e pausa à direita."""
    left, theme_col, conf_col, pause_col = st.columns(
        [2.7, 0.72, 1.15, 1.05], vertical_alignment="center"
    )
    with left:
        st.markdown(
            """
<div>
  <div class="ressona-brand">Ressona</div>
  <p class="ressona-tagline">Trabalho previsível, literal e sem laudo para pessoas com TEA e equipes.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    with theme_col:
        is_night = st.session_state.visual_mode == "Modo Noturno"
        icon = "☀️" if is_night else "🌙"
        tip = "Voltar ao Modo Calmo" if is_night else "Ativar Modo Noturno"
        if st.button(icon, key="sun_moon_btn", type="secondary", help=tip):
            st.session_state.visual_mode = (
                "Modo Calmo" if is_night else "Modo Noturno"
            )
            st.rerun()
    with conf_col:
        with st.popover("Conforto", use_container_width=True):
            high_contrast = st.toggle(
                "Alto Contraste (WCAG AAA)",
                value=(st.session_state.visual_mode == "Alto Contraste (WCAG AAA)"),
            )
            if high_contrast and st.session_state.visual_mode != "Alto Contraste (WCAG AAA)":
                st.session_state.visual_mode = "Alto Contraste (WCAG AAA)"
                st.rerun()
            elif not high_contrast and st.session_state.visual_mode == "Alto Contraste (WCAG AAA)":
                st.session_state.visual_mode = "Modo Calmo"
                st.rerun()

            st.session_state.large_font = st.toggle(
                "Letra maior (120%)", value=st.session_state.large_font
            )
            st.session_state.gentle_animations = st.toggle(
                "Animação suave da Onda", value=st.session_state.gentle_animations
            )
    with pause_col:
        label = "Sair" if st.session_state.pause_mode else "Pausa"
        if st.button(label, key="toggle_pause_btn"):
            st.session_state.pause_mode = not st.session_state.pause_mode
            st.rerun()


def _render_onda_quick_bar() -> None:
    """Interação rápida de 1 toque com a Onda flutuante."""
    ag: WorkAgreement = st.session_state.agreement
    anim = bool(st.session_state.gentle_animations)
    mood, _, title, message = get_onda_reaction(
        user_name=ag.preferred_name,
        battery=ag.daily_battery,
        checkin=st.session_state.onda_checkin,
        tip_index=st.session_state.onda_tip_idx,
    )

    # Renderiza a Onda flutuando no canto da tela
    st.markdown(
        render_floating_onda(title=title, message=message, mood=mood, animated=anim),
        unsafe_allow_html=True,
    )

    # 3 toques leves para conversar com a Onda sem poluir a tela
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("Estou bem hoje", key="onda_good", type="secondary"):
            st.session_state.onda_checkin = "good"
            st.rerun()
    with b2:
        if st.button("Estou com sobrecarga", key="onda_overload", type="secondary"):
            st.session_state.onda_checkin = "overloaded"
            st.session_state.pause_mode = True
            st.rerun()
    with b3:
        if st.button("Dica da Onda", key="onda_tip", type="secondary"):
            st.session_state.onda_checkin = "tip"
            st.session_state.onda_tip_idx += 1
            st.rerun()


def _render_pause_mode() -> None:
    anim = bool(st.session_state.gentle_animations)
    st.markdown(
        render_onda_guide(
            title="Sem pressa. Respire junto com a Onda.",
            message="Inspire contando até 4, segure por 4 segundos e solte devagar contando até 4. Tudo aqui pode esperar.",
            mood="pausa",
            animated=anim,
            tag="Modo Pausa",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
<div class="pause-box">
  <strong>Ritmo gentil 4 / 4 / 4</strong>
  <ol style="margin-bottom:0;">
    <li><strong>Inspire</strong> devagar pelo nariz (1, 2, 3, 4).</li>
    <li><strong>Segure</strong> o ar com suavidade (1, 2, 3, 4).</li>
    <li><strong>Expire</strong> pela boca relaxando os ombros (1, 2, 3, 4).</li>
  </ol>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown("**Aviso pronto para enviar à equipe sem precisar se explicar:**")
    st.code(
        "Estou fazendo uma pausa curta de 10 minutos para recarregar o foco e retorno em seguida.",
        language=None,
    )

    with st.expander(
        "Buscar parque ou biblioteca calma por perto (OpenStreetMap aberto)",
        expanded=False,
    ):
        st.caption(
            "Usa APIs públicas Nominatim e Overpass, sem chave e sem rastrear seu GPS."
        )
        place_query = st.text_input(
            "Bairro ou cidade",
            placeholder="Ex.: Boa Viagem, Recife",
            key="refuge_place_input",
        )
        if st.button("Buscar espaços calmos", key="search_refuges_btn") and place_query.strip():
            with st.spinner("Consultando mapas abertos..."):
                display_name, refuges = _search_refuges_cached(place_query.strip())
            if not display_name:
                st.info("Não encontrei esse local agora. Tente informar bairro e cidade.")
            elif not refuges:
                st.info(f"Encontrei {display_name}, mas sem parques ou bibliotecas nesse raio.")
            else:
                st.success(f"Locais calmos próximos a {display_name}:")
                for ref in refuges:
                    st.markdown(
                        f"- **{ref.name}** ({ref.category}, cerca de {ref.distance_m} m) | "
                        f"[Abrir no OpenStreetMap]({ref.osm_url})"
                    )

    if st.button("Voltar para o Ressona", key="exit_pause_bottom"):
        st.session_state.pause_mode = False
        st.session_state.onda_checkin = "neutral"
        st.rerun()


def _render_tab_agreement() -> None:
    ag: WorkAgreement = st.session_state.agreement

    if st.session_state.get("loaded_from_link"):
        st.info(
            f"Acordo compartilhado por {ag.preferred_name}. Nenhum dado clínico foi coletado."
        )

    step = st.radio(
        "Etapa do Acordo",
        options=[1, 2],
        format_func=lambda s: "Etapa 1: Ajustar meus combinados"
        if s == 1
        else "Etapa 2: Ver e compartilhar meu Cartão",
        horizontal=True,
        label_visibility="collapsed",
        index=0 if st.session_state.agreement_step == 1 else 1,
    )
    st.session_state.agreement_step = step

    if step == 1:
        c1, c2 = st.columns([1.4, 1.6])
        with c1:
            preferred_name = st.text_input(
                "Como prefere ser chamado(a)?",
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
            "Como prefere receber novas tarefas?",
            options=list(CHANNEL_LABELS.keys()),
            format_func=lambda k: CHANNEL_LABELS[k],
            index=list(CHANNEL_LABELS.keys()).index(ag.channel),
        )
        meetings = st.selectbox(
            "O que deixa reuniões mais tranquilas?",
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

        with st.expander("Mais combinados opcionais (feedback, prioridades e nota)", expanded=False):
            feedback = st.selectbox(
                "Formato de retorno que funciona melhor",
                options=list(FEEDBACK_LABELS.keys()),
                format_func=lambda k: FEEDBACK_LABELS[k],
                index=list(FEEDBACK_LABELS.keys()).index(ag.feedback),
            )
            priority_change = st.selectbox(
                "Quando uma prioridade muda de repente",
                options=list(PRIORITY_LABELS.keys()),
                format_func=lambda k: PRIORITY_LABELS[k],
                index=list(PRIORITY_LABELS.keys()).index(ag.priority_change),
            )
            personal_note = st.text_input(
                "Combinado extra (sem dados médicos)",
                value=ag.personal_note,
                max_chars=140,
                placeholder="Ex.: Avisar 15 min antes de ligações rápidas.",
            )
            if contains_clinical_disclosure(personal_note):
                st.warning(
                    "Lembrete de privacidade: não precisa informar laudo ou CID. "
                    "Escreva apenas o ajuste prático desejado."
                )

        st.session_state.agreement = WorkAgreement(
            preferred_name=sanitize_text(preferred_name, 60) or "Você",
            channel=channel,
            meetings=meetings,
            focus=focus,
            feedback=feedback,
            priority_change=priority_change,
            daily_battery=daily_battery,
            personal_note=sanitize_text(personal_note, 140),
        )

        if st.button("Ver meu Cartão pronto", key="go_to_card_btn"):
            st.session_state.agreement_step = 2
            st.rerun()
    else:
        token = encode_agreement_token(ag)
        card_text = format_agreement_card_text(ag)
        st.markdown("**Copie e envie para sua equipe ou liderança (zero diagnóstico):**")
        st.code(card_text, language=None)

        c_a, c_b = st.columns(2)
        with c_a:
            if st.button("Gerar link na URL atual", key="save_query_btn"):
                st.query_params["acordo"] = token
                st.success("Pronto! Copie o endereço lá em cima para compartilhar.")
        with c_b:
            if st.button("Editar meus combinados", key="back_to_edit_btn", type="secondary"):
                st.session_state.agreement_step = 1
                st.rerun()


def _render_tab_translator() -> None:
    st.caption("Escolha um exemplo pronto ou cole qualquer mensagem vaga abaixo:")
    cols = st.columns(4)
    for idx, (sector, sample) in enumerate(SECTOR_EXAMPLES.items()):
        with cols[idx]:
            if st.button(sector, key=f"sample_{sector}", type="secondary"):
                st.session_state.demand_text = sample
                st.rerun()

    user_msg = st.text_area(
        "Mensagem recebida",
        value=st.session_state.demand_text,
        height=95,
    )
    st.session_state.demand_text = user_msg

    result = translate_demand(user_msg)
    st.markdown(
        f"""
<div class="calm-card">
  <strong>Objetivo direto</strong>
  <p style="margin:0.3rem 0 0.5rem 0;">{html.escape(result.objective)}</p>
  <strong>Prazo:</strong> {html.escape(result.deadline_hint)}
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("**Passos literais:**")
    for step in result.literal_steps:
        st.markdown(f"- {step}")

    if result.ready_replies:
        st.markdown("**Resposta pronta para copiar (sem masking):**")
        st.code(result.ready_replies[0], language=None)

    if result.detected_ambiguities:
        with st.expander(
            f"Ver {len(result.detected_ambiguities)} pontos vagos detectados e 2ª opção de resposta",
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
        channel_pref = st.slider("Respeitar canal", 1, 10, 8)
    with c2:
        focus_pref = st.slider("Proteger foco", 1, 10, 9)
    with c3:
        battery_pref = st.slider("Respeitar bateria", 1, 10, 9)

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
  <div class="metric-value">-{result.friction_reduction_pct:.1f}%</div>
  <div class="metric-label">Menos atrito cognitivo</div>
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
  <div class="metric-label">No canal preferido</div>
</div>
""",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
<div class="metric-box">
  <div class="metric-value">{result.num_qubits} qubits</div>
  <div class="metric-label">IBM Qiskit QAOA</div>
</div>
""",
            unsafe_allow_html=True,
        )

    for item in result.assignments:
        sync_badge = "Canal em sintonia" if item.channel_match else "Ajustar canal"
        st.markdown(
            f"""
<div class="calm-card">
  <strong>{html.escape(item.task_title)}</strong><br/>
  <span class="ressona-pill">{html.escape(item.member_name)}</span>
  <span class="ressona-pill">{html.escape(item.sector)}</span>
  <span class="ressona-pill">{sync_badge}</span>
  <p style="margin:0.45rem 0 0 0;">{html.escape(item.human_reason)} (esforço {item.effort_points}/5).</p>
</div>
""",
            unsafe_allow_html=True,
        )

    with st.expander("Equilíbrio de bateria e guia da liderança (30/60/90 dias)", expanded=False):
        for name, stats in result.member_loads.items():
            ratio = min(1.0, stats["effort"] / max(1.0, stats["max_load"]))
            st.write(
                f"**{name}** | Esforço: {int(stats['effort'])}/{int(stats['max_load'])} | Bateria: {int(stats['battery'])}%"
            )
            st.progress(ratio)
        guide = build_manager_microactions(ag)
        st.markdown("**3 microações desta semana:**")
        for action in guide["weekly_actions"]:
            st.markdown(f"- {action}")
        st.markdown("**Marcos 30 / 60 / 90 dias:**")
        for step in guide["milestones_30_60_90"]:
            st.markdown(f"- {step}")

    with st.expander("Laboratório IBM Qiskit (OpenQASM 3.0 e benchmark)", expanded=False):
        st.write(f"**Motor:** {result.engine_label}")
        st.write(
            f"Sem acordo: `{result.naive_friction}` | QAOA: `{result.quantum_friction}` | "
            f"Ótimo exato: `{result.classical_exact_friction}` | Aproximação: `{result.approximation_ratio}` | "
            f"NISQ: `{result.nisq_expected_friction}`"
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
            "Baixar JSON da otimização",
            data=json.dumps(export_payload, ensure_ascii=False, indent=2),
            file_name="ressona_plano_quantico.json",
            mime="application/json",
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

    _render_onda_quick_bar()

    tab_acordo, tab_tradutor, tab_plano = st.tabs(
        ["Meu Acordo", "Tradutor Literal", "Plano da Equipe"]
    )
    with tab_acordo:
        _render_tab_agreement()
    with tab_tradutor:
        _render_tab_translator()
    with tab_plano:
        _render_tab_team_plan()


if __name__ == "__main__":
    main()
