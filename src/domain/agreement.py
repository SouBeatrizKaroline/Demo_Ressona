"""Domínio do Acordo de Trabalho sem laudo (privacidade por padrão / LGPD).

Projetado prioritariamente para pessoas com TEA e pessoas neurodivergentes,
permitindo comunicar necessidades práticas de previsibilidade, comunicação e
pausas sem expor diagnóstico clínico.
"""

from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from typing import Dict, List

FORBIDDEN_CLINICAL_TERMS = (
    "cid",
    "laudo",
    "diagnostico",
    "diagnóstico",
    "medicacao",
    "medicação",
)

CHANNEL_LABELS: Dict[str, str] = {
    "async_text": "Texto escrito e organizado (chat ou e-mail)",
    "brief_sync": "Chamada curta com pauta enviada antes",
    "visual_board": "Cartão visual em quadro de tarefas (passo a passo)",
}

MEETING_LABELS: Dict[str, str] = {
    "agenda_before": "Receber pauta escrita antes e resumo depois",
    "camera_optional": "Câmera opcional e avisos antes de pedir fala",
    "async_preferred": "Preferir atualizações escritas quando não houver decisão urgente",
}

FOCUS_LABELS: Dict[str, str] = {
    "deep_blocks": "Blocos de foco sem interrupções com horários combinados de resposta",
    "sensory_pause": "Pausas sensoriais curtas (10 min) após reuniões ou entregas intensas",
    "single_task": "Uma prioridade principal por vez, evitando trocas bruscas de contexto",
}

FEEDBACK_LABELS: Dict[str, str] = {
    "literal_written": "Retorno direto, literal e por escrito (o que funcionou e o que ajustar)",
    "one_on_one": "Conversa individual breve com exemplos concretos",
    "step_by_step": "Checklist objetivo do que precisa ser revisado",
}

PRIORITY_LABELS: Dict[str, str] = {
    "explicit_tradeoff": "Ao entrar uma demanda urgente, dizer claramente o que fica para depois",
    "advance_notice": "Avisar mudanças de prazo ou escopo com a maior antecedência possível",
    "written_confirm": "Registrar novas prioridades por escrito para consulta calma",
}


@dataclass(frozen=True)
class WorkAgreement:
    """Combinados práticos controlados pela pessoa, sem dados clínicos."""

    preferred_name: str
    channel: str
    meetings: str
    focus: str
    feedback: str
    priority_change: str
    daily_battery: int = 75
    personal_note: str = ""


def sanitize_text(text: str, max_len: int = 160) -> str:
    """Remove caracteres de controle, tags HTML e limita o tamanho do texto."""
    cleaned = re.sub(r"<[^>]*>", "", text or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


def contains_clinical_disclosure(text: str) -> bool:
    """Detecta menções a termos clínicos para alertar a pessoa sobre privacidade."""
    lowered = (text or "").lower()
    return any(term in lowered for term in FORBIDDEN_CLINICAL_TERMS)


def encode_agreement_token(agreement: WorkAgreement) -> str:
    """Codifica o acordo em Base64URL seguro para compartilhamento sem servidor."""
    payload = {
        "n": sanitize_text(agreement.preferred_name, 60) or "Pessoa da equipe",
        "c": agreement.channel if agreement.channel in CHANNEL_LABELS else "async_text",
        "m": agreement.meetings if agreement.meetings in MEETING_LABELS else "agenda_before",
        "f": agreement.focus if agreement.focus in FOCUS_LABELS else "deep_blocks",
        "b": agreement.feedback if agreement.feedback in FEEDBACK_LABELS else "literal_written",
        "p": (
            agreement.priority_change
            if agreement.priority_change in PRIORITY_LABELS
            else "explicit_tradeoff"
        ),
        "e": max(20, min(100, int(agreement.daily_battery))),
        "o": sanitize_text(agreement.personal_note, 140),
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_agreement_token(token: str) -> WorkAgreement:
    """Decodifica um token Base64URL gerado localmente, com validação segura."""
    clean = (token or "").strip()
    padding = "=" * (-len(clean) % 4)
    raw = base64.urlsafe_b64decode((clean + padding).encode("ascii"))
    data = json.loads(raw.decode("utf-8"))
    return WorkAgreement(
        preferred_name=sanitize_text(str(data.get("n", "Pessoa da equipe")), 60)
        or "Pessoa da equipe",
        channel=data.get("c", "async_text")
        if data.get("c") in CHANNEL_LABELS
        else "async_text",
        meetings=data.get("m", "agenda_before")
        if data.get("m") in MEETING_LABELS
        else "agenda_before",
        focus=data.get("f", "deep_blocks")
        if data.get("f") in FOCUS_LABELS
        else "deep_blocks",
        feedback=data.get("b", "literal_written")
        if data.get("b") in FEEDBACK_LABELS
        else "literal_written",
        priority_change=data.get("p", "explicit_tradeoff")
        if data.get("p") in PRIORITY_LABELS
        else "explicit_tradeoff",
        daily_battery=max(20, min(100, int(data.get("e", 75)))),
        personal_note=sanitize_text(str(data.get("o", "")), 140),
    )


def format_agreement_card_text(agreement: WorkAgreement) -> str:
    """Gera texto pronto para copiar e enviar para a equipe ou liderança."""
    name = sanitize_text(agreement.preferred_name, 60) or "Meu Acordo"
    lines = [
        f"Acordo de Trabalho de {name} (Ressona)",
        f"- Como recebo demandas melhor: {CHANNEL_LABELS[agreement.channel]}",
        f"- Em reuniões: {MEETING_LABELS[agreement.meetings]}",
        f"- Foco e pausas: {FOCUS_LABELS[agreement.focus]}",
        f"- Retorno e revisão: {FEEDBACK_LABELS[agreement.feedback]}",
        f"- Mudança de prioridade: {PRIORITY_LABELS[agreement.priority_change]}",
        f"- Energia disponível hoje: {agreement.daily_battery}%",
    ]
    if agreement.personal_note.strip():
        lines.append(f"- Combinado extra: {sanitize_text(agreement.personal_note, 140)}")
    return "\n".join(lines)


def build_manager_microactions(agreement: WorkAgreement) -> Dict[str, List[str]]:
    """Traduz o acordo em ações práticas e literais para a liderança nos 30/60/90 dias."""
    weekly_actions = [
        f"Enviar novas demandas usando: {CHANNEL_LABELS[agreement.channel].lower()}, sempre com objetivo e prazo explícitos.",
        f"Respeitar o combinado de reuniões: {MEETING_LABELS[agreement.meetings].lower()}.",
        f"Proteger a energia cognitiva: {FOCUS_LABELS[agreement.focus].lower()}.",
    ]

    one_on_one_script = [
        "1. O que ficou mais direto e tranquilo nesta semana?",
        "2. Houve alguma tarefa com instruções vagas ou mudança brusca de prioridade?",
        "3. Sua carga atual está compatível com sua energia e pausas combinadas?",
        "4. Qual pequeno ajuste de ambiente ou comunicação facilita a próxima semana?",
    ]

    milestones_30_60_90 = [
        "30 dias: validar se o canal escrito, a pauta prévia e as pausas sensoriais estão funcionando na prática.",
        "60 dias: revisar o volume de reuniões e confirmar previsibilidade nos feedbacks objetivos.",
        "90 dias: atualizar o Acordo de Trabalho juntos e consolidar a autonomia sustentável na equipe.",
    ]

    return {
        "weekly_actions": weekly_actions,
        "one_on_one_script": one_on_one_script,
        "milestones_30_60_90": milestones_30_60_90,
    }
