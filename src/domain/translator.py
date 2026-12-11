"""Tradutor Literal de Mensagens (motor linguístico real e determinístico em PT-BR).

Analisa qualquer mensagem digitada ou colada pelo usuário, substitui expressões
figuradas e subentendidos por linguagem direta, separa cada pedido em passos
reais extraídos do próprio texto e monta respostas sob medida para confirmar
apenas o que realmente ficou vago.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class TranslatedDemand:
    """Resultado literal e acionável gerado a partir da mensagem real do usuário."""

    objective: str
    literal_rewrite: str
    literal_steps: List[str]
    detected_ambiguities: List[Tuple[str, str]]
    deadline_hint: str
    ready_replies: List[str]


SECTOR_EXAMPLES: Dict[str, str] = {
    "Digite sua própria mensagem": "",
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

# Substituições reais de expressões figuradas/vagas por português literal
LITERAL_REPLACEMENTS: List[Tuple[str, str]] = [
    (r"\bpra ontem\b", "com prioridade alta (confirmar horário exato)"),
    (r"\bo quanto antes\b", "com prioridade (confirmar data e horário)"),
    (r"\blogo mais\b", "ainda hoje (confirmar horário exato)"),
    (r"\bquando puder\b", "sem horário definido (combinar data)"),
    (r"\bd[aá] uma olhada\b", "revisar e verificar se precisa ajustar algo"),
    (r"\bdar uma olhada\b", "revisar e verificar se precisa ajustar algo"),
    (r"\bdar uma geral\b", "revisar todos os itens principais"),
    (r"\bdeix[ae] redondinh[ao]\b", "finalizar e corrigir pendências"),
    (r"\bredondinh[ao]\b", "completo e revisado"),
    (r"\btoque a mais\b", "melhoria específica (confirmar qual)"),
    (r"\bdo jeito de sempre\b", "seguindo o modelo anterior"),
    (r"\bcom carinho\b", "com atenção aos detalhes"),
    (r"\balinha a[ií]\b", "combinar os detalhes por escrito"),
    (r"\bcom o pessoal\b", "com as pessoas responsáveis"),
    (r"\bfora da curva\b", "fora do valor ou padrão esperado"),
    (r"\bacalmar os [âa]nimos\b", "responder com calma e apresentar solução prática"),
    (r"\bum panorama\b", "um resumo escrito em tópicos"),
    (r"\bbater um papo\b", "fazer uma conversa breve com pauta"),
    (r"\bdar um pulo\b", "ir presencialmente até o local"),
    (r"\bcorrer atr[aá]s\b", "buscar as informações pendentes"),
    (r"\bdar um jeito\b", "encontrar uma solução prática"),
    (r"\bver isso a[ií]\b", "verificar esse item específico"),
    (r"\bjoga no grupo\b", "enviar no chat da equipe"),
    (r"\bdar um feedback\b", "enviar retorno objetivo sobre o que ajustar"),
    (r"\bfica a seu crit[eé]rio\b", "decisão em aberto (confirmar preferência)"),
]

AMBIGUITY_RULES: List[Tuple[str, str, str, str]] = [
    (
        r"\bpra ontem\b|\bo quanto antes\b|\blogo mais\b|\bquando puder\b|\bainda hoje\b|\burgente\b",
        "Prazo sem horário exato",
        "Pedir data e horário limite de entrega.",
        "Qual é o dia e o horário limite para essa entrega?",
    ),
    (
        r"\bd[aá] uma olhada\b|\bdar uma olhada\b|\bdar uma geral\b|\bver se\b|\bver isso\b",
        "Ação pouco específica",
        "Confirmar se é para apenas revisar ou já aplicar correções.",
        "Você precisa apenas de uma revisão ou já devo aplicar as alterações?",
    ),
    (
        r"\btoque a mais\b|\bredondinh[ao]\b|\bdo jeito de sempre\b|\bcom carinho\b|\bcapricha\b|\bfica a seu crit[eé]rio\b",
        "Critério subjetivo",
        "Pedir 1 exemplo ou critério claro do que significa pronto.",
        "Qual critério ou exemplo devo seguir para considerar isso pronto?",
    ),
    (
        r"\balinha a[ií]\b|\bcom o pessoal\b|\bum panorama\b|\bno grupo\b",
        "Pessoas ou formato não definidos",
        "Confirmar exatamente com quem falar e se o retorno pode ser por texto.",
        "Com quais pessoas exatamente devo falar e posso enviar o retorno por escrito?",
    ),
    (
        r"\bfora da curva\b|\bacalmar os [âa]nimos\b|\bcorrer atr[aá]s\b|\bdar um jeito\b|\bbater um papo\b",
        "Expressão figurada (não literal)",
        "Confirmar o limite objetivo ou o combinado prático esperado.",
        "Pode detalhar em passos objetivos o que espera nessa parte?",
    ),
    (
        r"\bcall\b|\breuni[aã]o\b|\bliga[çc][aã]o\b",
        "Reunião ou chamada citada",
        "Pedir a pauta escrita antes ou confirmar se dá para resolver por mensagem.",
        "Pode enviar a pauta da conversa antes para eu me preparar melhor?",
    ),
]

GREETING_PREFIX_RE = re.compile(
    r"^(?:oi+|ol[aá]|bom dia|boa tarde|boa noite|fala|e a[ií]|tudo bem\??)[,!.\s-]*",
    flags=re.IGNORECASE,
)


def _rewrite_literally(text: str) -> str:
    rewritten = re.sub(r"\s+", " ", text.strip())
    for pattern, replacement in LITERAL_REPLACEMENTS:
        rewritten = re.sub(pattern, replacement, rewritten, flags=re.IGNORECASE)
    return rewritten


def _split_into_real_clauses(text: str) -> List[str]:
    """Separa a mensagem real em ações concretas extraídas do texto do usuário."""
    cleaned = GREETING_PREFIX_RE.sub("", text.strip()).strip()
    if not cleaned:
        cleaned = text.strip()

    raw_parts = re.split(
        r"[.!?\n;]+|\s+e depois\s+|\s+e tamb[eé]m\s+|\s+al[eé]m disso,?\s+|,\s+(?=(?:v[eê]|tenta|fecha|fechar|organiza|envia|manda|faz|fazer|passa|alinha|confirma|revisa))",
        cleaned,
        flags=re.IGNORECASE,
    )

    clauses: List[str] = []
    for part in raw_parts:
        item = part.strip(" ,;-")
        subparts = re.split(
            r"\s+e\s+(?=(?:deixa|resolve|me\s+sinaliza|me\s+passa|alinha|envia|confirma|fecha|revisa|manda))",
            item,
            flags=re.IGNORECASE,
        )
        for sub in subparts:
            sub_clean = sub.strip(" ,;-")
            if len(sub_clean) >= 6:
                formatted = sub_clean[0].upper() + sub_clean[1:]
                if not formatted.endswith("."):
                    formatted += "."
                clauses.append(formatted)

    return clauses


def _extract_deadline(text: str) -> str:
    lowered = text.lower()
    explicit = re.search(
        r"\b(\d{1,2}h(?:\d{2})?|\d{1,2}:\d{2}|\d{1,2}/\d{1,2}(?:/\d{2,4})?|amanh[aã]|segunda|ter[çc]a|quarta|quinta|sexta|s[aá]bado|domingo)\b",
        lowered,
    )
    if explicit:
        return f"Data ou horário citado: {explicit.group(0)}."
    if re.search(r"\bpra ontem\b|\bo quanto antes\b|\bainda hoje\b|\blogo mais\b|\burgente\b", lowered):
        return "Pediu rapidez, mas sem horário exato. Vale confirmar a hora limite."
    if re.search(r"\bquando puder\b", lowered):
        return "Sem prazo definido. Vale combinar um dia para tirar a dúvida."
    return "Nenhum prazo foi citado na mensagem."


def translate_demand(message: str) -> TranslatedDemand:
    """Analisa e traduz literalmente qualquer mensagem real digitada pelo usuário."""
    clean = re.sub(r"\s+", " ", (message or "").strip())
    if not clean:
        return TranslatedDemand(
            objective="Cole ou digite uma mensagem acima para ver a tradução literal.",
            literal_rewrite="",
            literal_steps=[],
            detected_ambiguities=[],
            deadline_hint="Aguardando mensagem.",
            ready_replies=[],
        )

    literal_rewrite = _rewrite_literally(clean)
    clauses = _split_into_real_clauses(literal_rewrite)

    detected: List[Tuple[str, str]] = []
    questions: List[str] = []
    lowered = clean.lower()
    for pattern, label, action, question in AMBIGUITY_RULES:
        if re.search(pattern, lowered):
            detected.append((label, action))
            if question not in questions:
                questions.append(question)

    if clauses:
        objective = clauses[0]
        steps = [f"{idx}. {clause}" for idx, clause in enumerate(clauses, start=1)]
    else:
        objective = literal_rewrite
        steps = [f"1. {literal_rewrite}"]

    deadline_hint = _extract_deadline(clean)
    if "Nenhum prazo" in deadline_hint and not any("horário" in q for q in questions):
        questions.append("Qual é o prazo ideal para essa entrega?")

    if questions:
        top_questions = questions[:3]
        numbered = " ".join(f"{i}) {q}" for i, q in enumerate(top_questions, start=1))
        reply_1 = (
            f"Recebi sua mensagem! Para eu fazer exatamente o que você precisa, "
            f"pode me confirmar: {numbered}"
        )
        reply_2 = (
            "Combinado, vou cuidar disso. Para eu organizar minha ordem do dia, "
            "esta demanda passa na frente do que estou fazendo agora ou pode ficar para depois?"
        )
        ready_replies = [reply_1, reply_2]
    else:
        ready_replies = [
            f"Recebi sua mensagem e entendi o combinado: {objective} "
            "Vou seguir assim e te aviso assim que concluir.",
            "Tudo certo por aqui! Se houver alguma mudança de prioridade ou prazo, pode me avisar por escrito.",
        ]

    return TranslatedDemand(
        objective=objective,
        literal_rewrite=literal_rewrite,
        literal_steps=steps,
        detected_ambiguities=detected,
        deadline_hint=deadline_hint,
        ready_replies=ready_replies,
    )
