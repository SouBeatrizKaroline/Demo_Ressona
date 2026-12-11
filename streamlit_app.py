"""Ressona: aplicativo web neuroinclusivo com comunicação literal e IBM Qiskit QAOA.

Projetado prioritariamente para pessoas com TEA e pessoas neurodivergentes,
com experiência calma, previsível, responsiva e sem exigência de laudo clínico.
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
from src.ui.mascot import render_onda_guide, render_onda_svg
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
    if "visual_mode" not in st.session_state:
        st.session_state.visual_mode = "Modo Calmo"
    if "large_font" not in st.session_state:
        st.session_state.large_font = False
    if "gentle_animations" not in st.session_state:
        st.session_state.gentle_animations = True
    if "pause_mode" not in st.session_state:
        st.session_state.pause_mode = False
    if "demand_text" not in st.session_state:
        st.session_state.demand_text = SECTOR_EXAMPLES["Tecnologia"]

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


def _render_comfort_bar() -> None:
    st.markdown("#### Barra de conforto sensorial")
    c1, c2, c3, c4 = st.columns([2.0, 1.2, 1.3, 1.2])
    modes = ["Modo Calmo", "Alto Contraste (WCAG AAA)", "Modo Noturno"]
    with c1:
        st.session_state.visual_mode = st.selectbox(
            "Aparência da tela",
            options=modes,
            index=modes.index(st.session_state.visual_mode),
            label_visibility="collapsed",
        )
    with c2:
        st.session_state.large_font = st.toggle(
            "Letra 120%", value=st.session_state.large_font
        )
    with c3:
        st.session_state.gentle_animations = st.toggle(
            "Animação suave", value=st.session_state.gentle_animations
        )
    with c4:
        pause_label = (
            "Sair da pausa" if st.session_state.pause_mode else "Modo Pausa"
        )
        if st.button(pause_label, key="toggle_pause_btn"):
            st.session_state.pause_mode = not st.session_state.pause_mode
            st.rerun()


def _render_pause_mode() -> None:
    anim = bool(st.session_state.gentle_animations)
    st.markdown(
        render_onda_guide(
            "Onda está aqui com você. Sem pressa.",
            "Acompanhe o ritmo calmo: inspire contando até 4, segure por 4 segundos e solte devagar contando até 4. Tudo aqui pode esperar 10 minutos.",
            mood="pausa",
            animated=anim,
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
<div class="pause-box">
  <strong>Ritmo gentil 4 / 4 / 4</strong>
  <ol>
    <li><strong>Inspire</strong> devagar pelo nariz (1, 2, 3, 4).</li>
    <li><strong>Segure</strong> o ar com suavidade (1, 2, 3, 4).</li>
    <li><strong>Expire</strong> pela boca relaxando os ombros (1, 2, 3, 4).</li>
  </ol>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown("**Mensagem pronta para avisar a equipe sem precisar se explicar:**")
    st.code(
        "Estou fazendo uma pausa curta de 10 minutos para recarregar o foco e retorno em seguida.",
        language=None,
    )

    with st.expander(
        "Encontrar um espaço calmo perto de mim (OpenStreetMap aberto)",
        expanded=False,
    ):
        st.caption(
            "Consulta gratuita via APIs públicas Nominatim e Overpass (parques, jardins e bibliotecas reais, sem rastrear seu GPS)."
        )
        place_query = st.text_input(
            "Digite seu bairro ou cidade",
            placeholder="Ex.: Boa Viagem, Recife ou Avenida Paulista, São Paulo",
            key="refuge_place_input",
        )
        if st.button("Buscar espaços calmos", key="search_refuges_btn") and place_query.strip():
            with st.spinner("Consultando mapas abertos..."):
                display_name, refuges = _search_refuges_cached(place_query.strip())
            if not display_name:
                st.info(
                    "Não foi possível localizar esse endereço agora. Tente incluir cidade e estado."
                )
            elif not refuges:
                st.info(
                    f"Localização encontrada ({display_name}), mas não retornou parques ou bibliotecas cadastrados nesse raio."
                )
            else:
                st.success(f"Espaços públicos calmos próximos a: {display_name}")
                for ref in refuges:
                    st.markdown(
                        f"- **{ref.name}** ({ref.category}, cerca de {ref.distance_m} m) | "
                        f"[Abrir no OpenStreetMap]({ref.osm_url})"
                    )

    if st.button("Voltar para o aplicativo", key="exit_pause_bottom"):
        st.session_state.pause_mode = False
        st.rerun()


def _render_hero() -> None:
    anim = bool(st.session_state.gentle_animations)
    mascot_svg = render_onda_svg(mood="acolhedor", size=112, animated=anim)
    st.markdown(
        f"""
<div class="ressona-hero" style="display:flex; align-items:center; gap:1.25rem; flex-wrap:wrap;">
  <div style="flex:0 0 auto; display:flex; align-items:center; justify-content:center; margin:0 auto;">
    {mascot_svg}
  </div>
  <div style="flex:1 1 260px;">
    <div class="ressona-title">Ressona</div>
    <p class="ressona-subtitle">
      Comunicação literal, combinados sem laudo e organização de equipe em sintonia.
      Feito prioritariamente para pessoas com TEA e pessoas neurodivergentes, útil para todo o time.
    </p>
    <div>
      <span class="ressona-pill">Sem laudo (LGPD)</span>
      <span class="ressona-pill">Baixo estímulo</span>
      <span class="ressona-pill">Motor IBM Qiskit</span>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


def _render_tab_agreement() -> None:
    ag: WorkAgreement = st.session_state.agreement
    anim = bool(st.session_state.gentle_animations)

    if st.session_state.get("loaded_from_link"):
        st.info(
            f"Você abriu o Acordo de Trabalho compartilhado por {ag.preferred_name}. "
            "Nenhum dado clínico foi coletado ou enviado a servidores."
        )

    st.markdown(
        render_onda_guide(
            "Passo 1: seu jeito de funcionar melhor",
            "Escolha apenas combinados práticos do dia a dia. Você não precisa informar diagnóstico nem laudo médico.",
            mood="acolhedor",
            animated=anim,
        ),
        unsafe_allow_html=True,
    )

    preferred_name = st.text_input(
        "Como você prefere ser chamado(a)?",
        value=ag.preferred_name,
        max_chars=60,
    )

    channel = st.selectbox(
        "1. Como você prefere receber novas tarefas?",
        options=list(CHANNEL_LABELS.keys()),
        format_func=lambda k: CHANNEL_LABELS[k],
        index=list(CHANNEL_LABELS.keys()).index(ag.channel),
    )

    meetings = st.selectbox(
        "2. O que deixa reuniões mais tranquilas para você?",
        options=list(MEETING_LABELS.keys()),
        format_func=lambda k: MEETING_LABELS[k],
        index=list(MEETING_LABELS.keys()).index(ag.meetings),
    )

    focus = st.selectbox(
        "3. Como proteger seu foco e suas pausas?",
        options=list(FOCUS_LABELS.keys()),
        format_func=lambda k: FOCUS_LABELS[k],
        index=list(FOCUS_LABELS.keys()).index(ag.focus),
    )

    feedback = st.selectbox(
        "4. Qual formato de retorno funciona melhor?",
        options=list(FEEDBACK_LABELS.keys()),
        format_func=lambda k: FEEDBACK_LABELS[k],
        index=list(FEEDBACK_LABELS.keys()).index(ag.feedback),
    )

    priority_change = st.selectbox(
        "5. Quando uma prioridade muda de repente, o que ajuda?",
        options=list(PRIORITY_LABELS.keys()),
        format_func=lambda k: PRIORITY_LABELS[k],
        index=list(PRIORITY_LABELS.keys()).index(ag.priority_change),
    )

    daily_battery = st.slider(
        "Energia sensorial e cognitiva disponível hoje (%)",
        min_value=20,
        max_value=100,
        value=int(ag.daily_battery),
        step=5,
        help="Ajuda a equilibrar a carga do dia sem ultrapassar seu limite.",
    )

    personal_note = st.text_input(
        "Combinado extra opcional (sem dados médicos)",
        value=ag.personal_note,
        max_chars=140,
        placeholder="Ex.: Prefiro avisos 15 minutos antes de ligações rápidas.",
    )

    if contains_clinical_disclosure(personal_note):
        st.warning(
            "Lembrete de privacidade: você não precisa escrever laudo, CID ou dados clínicos. "
            "Foque apenas no ajuste prático que facilita sua rotina."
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
    st.session_state.agreement = updated

    token = encode_agreement_token(updated)
    card_text = format_agreement_card_text(updated)

    st.markdown("### Seu Cartão de Acordo pronto")
    st.code(card_text, language=None)

    c_link, c_apply = st.columns([2, 1])
    with c_link:
        st.text_input(
            "Parâmetro privado para compartilhar na URL (?acordo=...)",
            value=f"?acordo={token}",
            help="Codificado localmente em Base64URL, sem banco de dados.",
        )
    with c_apply:
        st.write("")
        if st.button("Salvar na URL atual", key="save_query_btn"):
            st.query_params["acordo"] = token
            st.success("Link atualizado! Agora você pode copiar o endereço do navegador.")


def _render_tab_translator() -> None:
    anim = bool(st.session_state.gentle_animations)
    st.markdown(
        render_onda_guide(
            "Passo 2: tire as entrelinhas em segundos",
            "Cole uma mensagem vaga do trabalho ou teste um exemplo pronto. A Onda transforma em passos literais e respostas gentis.",
            mood="focado",
            animated=anim,
        ),
        unsafe_allow_html=True,
    )

    st.markdown("**Testar com um exemplo real em 1 clique:**")
    cols = st.columns(4)
    for idx, (sector, sample) in enumerate(SECTOR_EXAMPLES.items()):
        with cols[idx]:
            if st.button(sector, key=f"sample_{sector}"):
                st.session_state.demand_text = sample
                st.rerun()

    user_msg = st.text_area(
        "Mensagem recebida (ou rascunho que o gestor quer deixar mais direto)",
        value=st.session_state.demand_text,
        height=110,
    )
    st.session_state.demand_text = user_msg

    result = translate_demand(user_msg)
    safe_objective = html.escape(result.objective)
    safe_deadline = html.escape(result.deadline_hint)

    st.markdown(
        f"""
<div class="calm-card">
  <strong>Objetivo direto</strong>
  <p style="margin-top:0.35rem; margin-bottom:0.5rem;">{safe_objective}</p>
  <strong>Prazo identificado:</strong> {safe_deadline}
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("**Passos literais sugeridos:**")
    for step in result.literal_steps:
        st.markdown(f"- {step}")

    if result.detected_ambiguities:
        st.markdown("**Pontos vagos que merecem confirmação:**")
        for label, action in result.detected_ambiguities:
            st.markdown(
                f"""
<div class="calm-card-soft">
  <strong>{html.escape(label)}</strong><br/>
  <span>Como resolver: {html.escape(action)}</span>
</div>
""",
                unsafe_allow_html=True,
            )

    if result.ready_replies:
        st.markdown("**Respostas prontas para copiar (sem desgaste de masking):**")
        for idx, reply in enumerate(result.ready_replies, start=1):
            st.caption(f"Opção {idx}")
            st.code(reply, language=None)


def _render_tab_team_plan() -> None:
    ag: WorkAgreement = st.session_state.agreement
    anim = bool(st.session_state.gentle_animations)

    st.markdown(
        render_onda_guide(
            "Passo 3: plano da equipe sem sobrecarga",
            "Ajuste o que é mais importante nesta semana. O motor quântico organiza as entregas respeitando o seu Acordo e a energia de cada pessoa.",
            mood="sintonia",
            animated=anim,
        ),
        unsafe_allow_html=True,
    )

    st.markdown("#### O que priorizar nesta semana?")
    c1, c2, c3 = st.columns(3)
    with c1:
        channel_pref = st.slider(
            "Respeitar canal preferido",
            1,
            10,
            8,
            help="Evita forçar chamadas quando a pessoa prefere texto.",
        )
    with c2:
        focus_pref = st.slider(
            "Proteger foco profundo",
            1,
            10,
            9,
            help="Evita interrupções bruscas em blocos de concentração.",
        )
    with c3:
        battery_pref = st.slider(
            "Respeitar bateria do dia",
            1,
            10,
            9,
            help="Distribui esforço conforme a energia disponível.",
        )

    with st.expander("Ajustes avançados do motor Qiskit (opcional)", expanded=False):
        q1, q2 = st.columns(2)
        with q1:
            qaoa_layers = st.slider("Camadas do circuito QAOA (p)", 1, 3, 2)
        with q2:
            nisq_noise = (
                st.slider("Ruído simulado de hardware NISQ (%)", 0, 15, 4) / 100.0
            )

    result = _run_cached_qaoa(
        user_name=ag.preferred_name,
        user_channel=ag.channel,
        user_battery=int(ag.daily_battery),
        channel_weight=channel_pref / 10.0,
        focus_weight=focus_pref / 10.0,
        battery_weight=battery_pref / 10.0,
        qaoa_layers=qaoa_layers,
        nisq_noise=nisq_noise,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            f"""
<div class="metric-box">
  <div class="metric-value">-{result.friction_reduction_pct:.1f}%</div>
  <div class="metric-label">Redução de atrito cognitivo</div>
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
  <div class="metric-label">Entregas no canal preferido</div>
</div>
""",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
<div class="metric-box">
  <div class="metric-value">{result.num_qubits} qubits</div>
  <div class="metric-label">Circuito QAOA otimizado</div>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("### Distribuição sugerida em sintonia")
    for item in result.assignments:
        sync_badge = (
            "Canal em sintonia"
            if item.channel_match
            else "Ajuste de canal recomendado"
        )
        st.markdown(
            f"""
<div class="calm-card">
  <strong>{html.escape(item.task_title)}</strong><br/>
  <span class="ressona-pill">{html.escape(item.member_name)}</span>
  <span class="ressona-pill">{html.escape(item.sector)}</span>
  <span class="ressona-pill">{sync_badge}</span>
  <p style="margin-top:0.55rem; margin-bottom:0;">
    <strong>Por que funciona bem:</strong> {html.escape(item.human_reason)} (esforço {item.effort_points}/5).
  </p>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("### Equilíbrio de carga e bateria da equipe")
    for name, stats in result.member_loads.items():
        ratio = min(1.0, stats["effort"] / max(1.0, stats["max_load"]))
        st.write(
            f"**{name}** | Esforço alocado: {int(stats['effort'])}/{int(stats['max_load'])} pontos | Bateria hoje: {int(stats['battery'])}%"
        )
        st.progress(ratio)

    st.markdown("### Guia prático para a liderança (30 / 60 / 90 dias)")
    guide = build_manager_microactions(ag)
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**3 microações desta semana:**")
        for action in guide["weekly_actions"]:
            st.markdown(f"- {action}")
        st.markdown("**Marcos de acompanhamento:**")
        for step in guide["milestones_30_60_90"]:
            st.markdown(f"- {step}")
    with g2:
        st.markdown("**Roteiro de conversa 1:1 (5 minutos):**")
        for q in guide["one_on_one_script"]:
            st.markdown(f"- {q}")

    with st.expander("Laboratório Qiskit (auditoria técnica opcional)", expanded=False):
        st.write(f"**Motor ativo:** {result.engine_label}")
        st.write(
            f"**Benchmark:** Atrito sem acordo = `{result.naive_friction}` | "
            f"QAOA = `{result.quantum_friction}` | "
            f"Ótimo clássico exato = `{result.classical_exact_friction}` | "
            f"Razão de aproximação = `{result.approximation_ratio}` | "
            f"Expectativa sob ruído NISQ = `{result.nisq_expected_friction}`"
        )
        st.write(
            f"**Circuito quântico:** {result.num_qubits} qubits, profundidade {result.circuit_depth} portas."
        )
        st.markdown("**Código OpenQASM 3.0 gerado:**")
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
            "Baixar resultado da otimização (JSON)",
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

    _render_comfort_bar()

    if st.session_state.pause_mode:
        _render_pause_mode()
        return

    _render_hero()

    tab_acordo, tab_tradutor, tab_plano = st.tabs(
        ["1. Meu Acordo", "2. Tradutor Literal", "3. Plano da Equipe"]
    )
    with tab_acordo:
        _render_tab_agreement()
    with tab_tradutor:
        _render_tab_translator()
    with tab_plano:
        _render_tab_team_plan()


if __name__ == "__main__":
    main()
