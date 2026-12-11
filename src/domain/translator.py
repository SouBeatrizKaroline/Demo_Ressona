"""Tradutor Literal de Demandas (100% local e determinístico).

Converte mensagens corporativas vagas, com subentendidos ou urgência ambígua,
em objetivo direto, passos literais numerados e respostas prontas para copiar
sem desgaste de masking.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class TranslatedDemand:
    """Resultado estruturado e literal de uma mensagem de trabalho."""

    objective: str
    literal_steps: List[str]
    detected_ambiguities: List[Tuple[str, str]]
    deadline_hint: str
    ready_replies: List[str]


SECTOR_EXAMPLES: Dict[str, str] = {
    "Tecnologia": (
        "Oi! Dá uma olhada naquele módulo de login pra ontem, vê se dá um toque a mais "
        "na performance e depois alinha aí com o pessoal antes da call."
    ),
    "Administrativo": (
        "Quando puder, organiza aquela planilha dos fornecedores do jeito de sempre e "
        "deixa redondinha para a diretoria ver logo mais."
    ),
    "Financeiro": (
        "Precisamos dar uma geral nos lançamentos do mês, fechar o que estiver pendente "
        "o quanto antes e me sinalizar qualquer coisa fora da curva."
    ),
    "Atendimento": (
        "Puxa o caso daquele cliente importante e resolve com carinho ainda hoje, "
        "tenta acalmar os ânimos e depois me passa um panorama."
    ),
}

AMBIGUITY_RULES: List[Tuple[str, str, str]] = [
    (
        r"\bpra ontem\b|\bo quanto antes\b|\blogo mais\b|\bquando puder\b|\bainda hoje\b",
        "Prazo indefinido ou urgência vaga",
        "Pedir data e horário exatos para entrega, além de confirmar qual tarefa pausar.",
    ),
    (
        r"\bd[aá] uma olhada\b|\bdar uma geral\b|\bver se\b",
        "Ação genérica sem critério de conclusão",
        "Confirmar se a entrega esperada é apenas leitura, lista de erros ou correção aplicada.",
    ),
    (
        r"\btoque a mais\b|\bredondinh[ao]\b|\bdo jeito de sempre\b|\bcom carinho\b",
        "Critério subjetivo ou subentendido",
        "Pedir um exemplo concreto ou 2 critérios objetivos do que significa pronto.",
    ),
    (
        r"\balinha a[ií]\b|\bcom o pessoal\b|\bum panorama\b",
        "Responsáveis e formato de retorno implícitos",
        "Confirmar exatamente com quem falar e se o resumo deve ir por texto em tópicos.",
    ),
    (
        r"\bfora da curva\b|\bacalmar os [âa]nimos\b",
        "Expressão figurada (não literal)",
        "Traduzir para limite numérico objetivo ou roteiro escrito de atendimento.",
    ),
]


def _extract_deadline(text: str) -> str:
    lowered = text.lower()
    time_match = re.search(
        r"\b(\d{1,2}h(?:\d{2})?|\d{1,2}/\d{1,2}|segunda|ter[çc]a|quarta|quinta|sexta)\b",
        lowered,
    )
    if time_match:
        return f"Referência citada na mensagem: {time_match.group(0)} (vale confirmar o horário final)."
    if re.search(r"\bpra ontem\b|\bo quanto antes\b|\bainda hoje\b|\blogo mais\b", lowered):
        return "Urgência mencionada sem horário exato. Confirmar data e hora limite."
    if re.search(r"\bquando puder\b", lowered):
        return "Sem prazo definido. Combinar um dia específico para não gerar ansiedade."
    return "Prazo não informado na mensagem. Solicitar data e horário objetivos."


def _extract_objective(text: str) -> str:
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return "Cole uma mensagem acima para transformar em passos literais."
    first_sentence = re.split(r"[.!?\n]", clean)[0].strip()
    if len(first_sentence) > 130:
        first_sentence = first_sentence[:127].rstrip() + "..."
    return f"Entregar ação objetiva relacionada a: \"{first_sentence}\"."


def translate_demand(message: str) -> TranslatedDemand:
    """Transforma uma mensagem corporativa vaga em passos literais e perguntas diretas."""
    clean = re.sub(r"\s+", " ", (message or "").strip())
    if not clean:
        return TranslatedDemand(
            objective="Nenhuma mensagem inserida ainda.",
            literal_steps=[
                "Escolha um exemplo pronto acima ou cole a mensagem recebida.",
                "Clique em Traduzir para ver os passos diretos e perguntas prontas.",
            ],
            detected_ambiguities=[],
            deadline_hint="Aguardando mensagem.",
            ready_replies=[],
        )

    detected: List[Tuple[str, str]] = []
    lowered = clean.lower()
    for pattern, label, action in AMBIGUITY_RULES:
        if re.search(pattern, lowered):
            detected.append((label, action))

    steps = [
        "1. Confirmar o resultado esperado em 1 frase (por exemplo: relatório em tópicos, planilha revisada ou ajuste no código).",
        "2. Confirmar o prazo exato (dia e horário) e qual demanda atual pode esperar caso esta seja prioridade.",
    ]

    if any("Responsáveis" in item[0] for item in detected):
        steps.append(
            "3. Confirmar o nome exato das pessoas envolvidas e enviar o retorno por texto escrito."
        )
    else:
        steps.append(
            "3. Executar a tarefa em bloco de foco sem interrupções e registrar o status por escrito."
        )

    steps.append(
        "4. Enviar confirmação curta de conclusão com o link ou arquivo final."
    )

    deadline_hint = _extract_deadline(clean)

    ready_replies = [
        (
            "Recebi sua mensagem! Para eu entregar exatamente o que você precisa, "
            "pode confirmar dois pontos? 1) Qual o horário limite de entrega? "
            "2) O que precisa estar pronto para considerarmos concluído?"
        ),
        (
            "Perfeito, vou priorizar isso agora. Como estou com outra entrega aberta, "
            "posso mover a tarefa anterior para amanhã e focar 100% nesta até o prazo combinado?"
        ),
    ]

    return TranslatedDemand(
        objective=_extract_objective(clean),
        literal_steps=steps,
        detected_ambiguities=detected,
        deadline_hint=deadline_hint,
        ready_replies=ready_replies,
    )
