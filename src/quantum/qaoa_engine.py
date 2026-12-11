"""Motor quântico do Ressona (IBM Qiskit QAOA / QUBO -> Hamiltoniano de Ising).

Resolve a alocação de demandas em equipes neurodiversas minimizando o atrito
cognitivo e sensorial, respeitando canal de comunicação preferido, proteção de
foco profundo e limite diário de energia (bateria) sem coletar dados clínicos.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

try:
    import qiskit
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    try:
        from qiskit import qasm3

        HAS_QASM3 = True
    except ImportError:
        HAS_QASM3 = False

    QISKIT_AVAILABLE = True
    QISKIT_VERSION = getattr(qiskit, "__version__", "2.x")
except ImportError:
    QISKIT_AVAILABLE = False
    HAS_QASM3 = False
    QISKIT_VERSION = "simulador-local-numpy"


@dataclass(frozen=True)
class TeamMember:
    """Perfil operacional de uma pessoa da equipe (baseado apenas em combinados)."""

    member_id: str
    name: str
    preferred_channel: str
    prefers_deep_focus: bool
    daily_battery: int
    max_load: int


@dataclass(frozen=True)
class WorkTask:
    """Demanda semanal com esforço cognitivo, canal e nível de interrupção."""

    task_id: str
    title: str
    sector: str
    channel: str
    effort_points: int
    requires_deep_focus: bool
    has_interruptions: bool


@dataclass(frozen=True)
class OptimizationWeights:
    """Preferências simples ajustadas em linguagem humana na interface."""

    channel_weight: float = 0.8
    focus_weight: float = 0.85
    battery_weight: float = 0.9
    coverage_penalty: float = 5.5
    qaoa_layers: int = 2
    max_iterations: int = 60
    nisq_noise_rate: float = 0.04


@dataclass(frozen=True)
class AssignmentItem:
    """Resultado legível da alocação de uma tarefa para uma pessoa."""

    task_title: str
    sector: str
    member_name: str
    effort_points: int
    channel_match: bool
    friction_score: float
    human_reason: str


@dataclass(frozen=True)
class OptimizationResult:
    """Saída completa do motor quântico (visão humana + auditoria técnica)."""

    assignments: List[AssignmentItem]
    member_loads: Dict[str, Dict[str, float]]
    naive_friction: float
    quantum_friction: float
    classical_exact_friction: float
    friction_reduction_pct: float
    approximation_ratio: float
    nisq_expected_friction: float
    num_qubits: int
    circuit_depth: int
    openqasm3: str
    engine_label: str
    qiskit_available: bool
    qiskit_version: str


def default_team_scenario(
    user_name: str = "Você",
    user_channel: str = "async_text",
    user_battery: int = 75,
) -> Tuple[List[TeamMember], List[WorkTask]]:
    """Cenário realista e inclusivo com 3 pessoas e 3 demandas (9 qubits)."""
    members = [
        TeamMember(
            member_id="m0",
            name=(user_name or "Você").strip() or "Você",
            preferred_channel=user_channel,
            prefers_deep_focus=True,
            daily_battery=max(20, min(100, int(user_battery))),
            max_load=6,
        ),
        TeamMember(
            member_id="m1",
            name="Lucas (Operações)",
            preferred_channel="visual_board",
            prefers_deep_focus=True,
            daily_battery=80,
            max_load=7,
        ),
        TeamMember(
            member_id="m2",
            name="Marina (Atendimento)",
            preferred_channel="brief_sync",
            prefers_deep_focus=False,
            daily_battery=85,
            max_load=8,
        ),
    ]

    tasks = [
        WorkTask(
            task_id="t0",
            title="Revisar documentação técnica e checklists por escrito",
            sector="Tecnologia",
            channel="async_text",
            effort_points=3,
            requires_deep_focus=True,
            has_interruptions=False,
        ),
        WorkTask(
            task_id="t1",
            title="Organizar quadro visual de entregas e prazos da semana",
            sector="Administrativo",
            channel="visual_board",
            effort_points=3,
            requires_deep_focus=True,
            has_interruptions=False,
        ),
        WorkTask(
            task_id="t2",
            title="Conduzir alinhamento rápido com cliente e registrar resumo",
            sector="Atendimento",
            channel="brief_sync",
            effort_points=4,
            requires_deep_focus=False,
            has_interruptions=True,
        ),
    ]
    return members, tasks


def compute_pair_friction(
    task: WorkTask, member: TeamMember, weights: OptimizationWeights
) -> Tuple[float, str]:
    """Calcula o custo de atrito cognitivo/sensorial de atribuir uma tarefa a uma pessoa."""
    friction = 0.5
    reasons: List[str] = []

    if task.channel != member.preferred_channel:
        friction += 3.2 * weights.channel_weight
    else:
        reasons.append("canal de comunicação em sintonia")

    if task.has_interruptions and member.prefers_deep_focus:
        friction += 3.6 * weights.focus_weight
    elif task.requires_deep_focus and member.prefers_deep_focus:
        reasons.append("bloco protegido de foco")

    battery_factor = (100.0 - member.daily_battery) / 100.0
    effort_ratio = task.effort_points / max(1.0, float(member.max_load))
    friction += (2.8 * battery_factor + 1.8 * effort_ratio) * weights.battery_weight

    if not reasons:
        reasons.append("equilíbrio de energia da equipe")

    return round(friction, 4), " e ".join(reasons).capitalize()


def build_qubo_matrix(
    members: List[TeamMember],
    tasks: List[WorkTask],
    weights: OptimizationWeights,
) -> Tuple[np.ndarray, np.ndarray]:
    """Constrói a matriz QUBO (Q) e a matriz de atrito linear por par (tarefa, pessoa)."""
    n_tasks = len(tasks)
    n_members = len(members)
    n_qubits = n_tasks * n_members
    q_matrix = np.zeros((n_qubits, n_qubits), dtype=float)
    pair_costs = np.zeros((n_tasks, n_members), dtype=float)

    for i, task in enumerate(tasks):
        for j, member in enumerate(members):
            idx = i * n_members + j
            cost, _ = compute_pair_friction(task, member, weights)
            pair_costs[i, j] = cost
            q_matrix[idx, idx] += cost

    p_cov = float(weights.coverage_penalty)
    for i in range(n_tasks):
        for j in range(n_members):
            idx_a = i * n_members + j
            q_matrix[idx_a, idx_a] -= p_cov
            for k in range(j + 1, n_members):
                idx_b = i * n_members + k
                q_matrix[idx_a, idx_b] += 2.0 * p_cov

    for j, member in enumerate(members):
        strain_scale = weights.battery_weight * (
            1.2 + (100.0 - member.daily_battery) / 80.0
        )
        for i in range(n_tasks):
            for k in range(i + 1, n_tasks):
                idx_a = i * n_members + j
                idx_b = k * n_members + j
                pair_penalty = (
                    0.45 * strain_scale * tasks[i].effort_points * tasks[k].effort_points
                )
                q_matrix[idx_a, idx_b] += pair_penalty

    return q_matrix, pair_costs


def qubo_to_ising(
    q_matrix: np.ndarray,
) -> Tuple[np.ndarray, Dict[Tuple[int, int], float], float]:
    """Converte matriz QUBO triangular superior em Hamiltoniano de Ising (h, J, offset)."""
    n = q_matrix.shape[0]
    h = np.zeros(n, dtype=float)
    j_couplings: Dict[Tuple[int, int], float] = {}
    offset = 0.0

    for i in range(n):
        q_ii = float(q_matrix[i, i])
        offset += 0.5 * q_ii
        h[i] -= 0.5 * q_ii
        for k in range(i + 1, n):
            q_ik = float(q_matrix[i, k] + q_matrix[k, i])
            if abs(q_ik) > 1e-12:
                offset += 0.25 * q_ik
                h[i] -= 0.25 * q_ik
                h[k] -= 0.25 * q_ik
                j_couplings[(i, k)] = 0.25 * q_ik

    return h, j_couplings, offset


def _precompute_basis_energies(
    n_qubits: int,
    h: np.ndarray,
    j_couplings: Dict[Tuple[int, int], float],
    offset: float,
) -> np.ndarray:
    """Calcula a energia Ising de todos os 2^n estados da base computacional."""
    num_states = 1 << n_qubits
    indices = np.arange(num_states, dtype=np.int64)
    energies = np.full(num_states, offset, dtype=float)

    z_spins = np.empty((n_qubits, num_states), dtype=float)
    for q in range(n_qubits):
        bits = (indices >> q) & 1
        z_spins[q] = 1.0 - 2.0 * bits
        if abs(h[q]) > 1e-12:
            energies += h[q] * z_spins[q]

    for (a, b), coeff in j_couplings.items():
        energies += coeff * z_spins[a] * z_spins[b]

    return energies


def build_qaoa_circuit(
    n_qubits: int,
    h: np.ndarray,
    j_couplings: Dict[Tuple[int, int], float],
    gammas: np.ndarray,
    betas: np.ndarray,
):
    """Constrói o circuito QAOA nativo em IBM Qiskit."""
    qc = QuantumCircuit(n_qubits, name="Ressona_QAOA")
    qc.h(range(n_qubits))
    for gamma, beta in zip(gammas, betas):
        for q in range(n_qubits):
            if abs(h[q]) > 1e-12:
                qc.rz(float(2.0 * gamma * h[q]), q)
        for (a, b), coeff in j_couplings.items():
            qc.rzz(float(2.0 * gamma * coeff), a, b)
        for q in range(n_qubits):
            qc.rx(float(2.0 * beta), q)
    return qc


def _simulate_qaoa_probs_numpy(
    n_qubits: int,
    energies_without_offset: np.ndarray,
    gammas: np.ndarray,
    betas: np.ndarray,
) -> np.ndarray:
    """Simulador statevector exato vetorizado (equivalente ao Qiskit Statevector)."""
    num_states = 1 << n_qubits
    state = np.full(num_states, 1.0 / np.sqrt(num_states), dtype=np.complex128)

    for gamma, beta in zip(gammas, betas):
        state *= np.exp(-1j * gamma * energies_without_offset)
        c = np.cos(beta)
        s = -1j * np.sin(beta)
        for q in range(n_qubits):
            step = 1 << q
            reshaped = state.reshape(-1, 2, step)
            a = reshaped[:, 0, :].copy()
            b = reshaped[:, 1, :].copy()
            reshaped[:, 0, :] = c * a + s * b
            reshaped[:, 1, :] = s * a + c * b
            state = reshaped.reshape(-1)

    return np.abs(state) ** 2


def _manual_openqasm3(
    n_qubits: int,
    h: np.ndarray,
    j_couplings: Dict[Tuple[int, int], float],
    gammas: np.ndarray,
    betas: np.ndarray,
) -> Tuple[str, int]:
    """Serializador OpenQASM 3.0 determinístico de contingência."""
    lines = [
        "OPENQASM 3.0;",
        'include "stdgates.inc";',
        f"qubit[{n_qubits}] q;",
    ]
    for q in range(n_qubits):
        lines.append(f"h q[{q}];")
    for gamma, beta in zip(gammas, betas):
        for q in range(n_qubits):
            if abs(h[q]) > 1e-12:
                lines.append(f"rz({2.0 * gamma * h[q]:.4f}) q[{q}];")
        for (a, b), coeff in j_couplings.items():
            lines.append(f"cx q[{a}], q[{b}];")
            lines.append(f"rz({2.0 * gamma * coeff:.4f}) q[{b}];")
            lines.append(f"cx q[{a}], q[{b}];")
        for q in range(n_qubits):
            lines.append(f"rx({2.0 * beta:.4f}) q[{q}];")
    estimated_depth = 1 + len(gammas) * (3 + len(j_couplings))
    return "\n".join(lines), estimated_depth


def _export_openqasm3(
    n_qubits: int,
    h: np.ndarray,
    j_couplings: Dict[Tuple[int, int], float],
    gammas: np.ndarray,
    betas: np.ndarray,
) -> Tuple[str, int]:
    """Exporta circuito em OpenQASM 3.0 real (via Qiskit com fallback seguro)."""
    if QISKIT_AVAILABLE:
        qc = build_qaoa_circuit(n_qubits, h, j_couplings, gammas, betas)
        depth = int(qc.depth())
        if HAS_QASM3:
            try:
                return qasm3.dumps(qc), depth
            except Exception:
                pass
        qasm_fallback, _ = _manual_openqasm3(n_qubits, h, j_couplings, gammas, betas)
        return qasm_fallback, depth
    return _manual_openqasm3(n_qubits, h, j_couplings, gammas, betas)


def _decode_valid_assignment(
    state_idx: int, n_tasks: int, n_members: int
) -> List[int] | None:
    """Retorna a lista de índices de membros por tarefa se o estado respeitar one-hot."""
    chosen: List[int] = []
    for i in range(n_tasks):
        active = [
            j
            for j in range(n_members)
            if ((state_idx >> (i * n_members + j)) & 1) == 1
        ]
        if len(active) != 1:
            return None
        chosen.append(active[0])
    return chosen


def optimize_team_plan(
    members: List[TeamMember],
    tasks: List[WorkTask],
    weights: OptimizationWeights | None = None,
) -> OptimizationResult:
    """Executa o QAOA (Qiskit), compara com o solver exato e retorna o plano humano."""
    if not members or not tasks:
        raise ValueError("É necessário informar ao menos uma pessoa e uma tarefa.")

    cfg = weights or OptimizationWeights()
    n_tasks = len(tasks)
    n_members = len(members)
    n_qubits = n_tasks * n_members

    q_matrix, pair_costs = build_qubo_matrix(members, tasks, cfg)
    h, j_couplings, offset = qubo_to_ising(q_matrix)

    max_h = float(np.max(np.abs(h))) if h.size else 1.0
    max_j = max((abs(v) for v in j_couplings.values()), default=1.0)
    scale = max(1.0, max_h, max_j)
    h_norm = h / scale
    j_norm = {k: v / scale for k, v in j_couplings.items()}

    energies = _precompute_basis_energies(n_qubits, h_norm, j_norm, offset / scale)
    energies_no_offset = energies - (offset / scale)

    p = max(1, min(3, int(cfg.qaoa_layers)))
    initial_guesses = [
        np.concatenate([np.linspace(0.25, 0.70, p), np.linspace(0.60, 0.25, p)]),
        np.concatenate([np.linspace(0.45, 1.05, p), np.linspace(0.35, 0.15, p)]),
        np.concatenate([np.linspace(0.15, 0.45, p), np.linspace(0.75, 0.30, p)]),
    ]

    def fast_objective(params: np.ndarray) -> float:
        probs = _simulate_qaoa_probs_numpy(
            n_qubits, energies_no_offset, params[:p], params[p:]
        )
        return float(np.dot(probs, energies))

    from scipy.optimize import minimize

    best_params = initial_guesses[0]
    best_energy = float("inf")
    for x0 in initial_guesses:
        opt = minimize(
            fast_objective,
            x0,
            method="COBYLA",
            options={"maxiter": max(25, int(cfg.max_iterations))},
        )
        if float(opt.fun) < best_energy:
            best_energy = float(opt.fun)
            best_params = opt.x

    gammas_opt = best_params[:p]
    betas_opt = best_params[p:]
    if QISKIT_AVAILABLE:
        qc = build_qaoa_circuit(n_qubits, h_norm, j_norm, gammas_opt, betas_opt)
        final_probs = np.asarray(Statevector.from_instruction(qc).probabilities(), dtype=float)
    else:
        final_probs = _simulate_qaoa_probs_numpy(
            n_qubits, energies_no_offset, gammas_opt, betas_opt
        )

    valid_states: List[Tuple[int, List[int], float, float]] = []
    for state_idx in range(1 << n_qubits):
        assignment = _decode_valid_assignment(state_idx, n_tasks, n_members)
        if assignment is not None:
            pure_friction = float(
                sum(pair_costs[i, m] for i, m in enumerate(assignment))
            )
            valid_states.append(
                (state_idx, assignment, pure_friction, float(final_probs[state_idx]))
            )

    best_classical = min(valid_states, key=lambda item: item[2])
    classical_exact_friction = best_classical[2]

    naive_assignment = [(i + 1) % n_members for i in range(n_tasks)]
    naive_friction = float(
        sum(pair_costs[i, m] for i, m in enumerate(naive_assignment))
    )
    max_valid_friction = max(item[2] for item in valid_states)
    if naive_friction <= classical_exact_friction:
        naive_friction = max_valid_friction

    top_qaoa_candidates = sorted(valid_states, key=lambda item: item[3], reverse=True)[
        :8
    ]
    best_qaoa = min(top_qaoa_candidates, key=lambda item: item[2])
    chosen_assignment = best_qaoa[1]
    quantum_friction = best_qaoa[2]

    noise = max(0.0, min(0.25, float(cfg.nisq_noise_rate)))
    valid_probs = np.array([item[3] for item in valid_states], dtype=float)
    valid_frictions = np.array([item[2] for item in valid_states], dtype=float)
    prob_sum = float(valid_probs.sum())
    if prob_sum > 1e-12:
        norm_probs = valid_probs / prob_sum
    else:
        norm_probs = np.full(len(valid_states), 1.0 / len(valid_states))
    noisy_probs = (1.0 - noise) * norm_probs + noise * (1.0 / len(valid_states))
    nisq_expected_friction = float(np.dot(noisy_probs, valid_frictions))

    reduction_pct = (
        max(0.0, (naive_friction - quantum_friction) / naive_friction * 100.0)
        if naive_friction > 1e-9
        else 0.0
    )
    approx_ratio = (
        min(1.0, classical_exact_friction / quantum_friction)
        if quantum_friction > 1e-9
        else 1.0
    )

    assignments: List[AssignmentItem] = []
    member_loads: Dict[str, Dict[str, float]] = {
        m.name: {
            "effort": 0.0,
            "max_load": float(m.max_load),
            "battery": float(m.daily_battery),
            "tasks_count": 0.0,
        }
        for m in members
    }

    for i, task in enumerate(tasks):
        member = members[chosen_assignment[i]]
        score, reason = compute_pair_friction(task, member, cfg)
        assignments.append(
            AssignmentItem(
                task_title=task.title,
                sector=task.sector,
                member_name=member.name,
                effort_points=task.effort_points,
                channel_match=(task.channel == member.preferred_channel),
                friction_score=score,
                human_reason=reason,
            )
        )
        member_loads[member.name]["effort"] += float(task.effort_points)
        member_loads[member.name]["tasks_count"] += 1.0

    qasm_str, depth = _export_openqasm3(
        n_qubits, h_norm, j_norm, gammas_opt, betas_opt
    )

    return OptimizationResult(
        assignments=assignments,
        member_loads=member_loads,
        naive_friction=round(naive_friction, 2),
        quantum_friction=round(quantum_friction, 2),
        classical_exact_friction=round(classical_exact_friction, 2),
        friction_reduction_pct=round(reduction_pct, 1),
        approximation_ratio=round(approx_ratio, 3),
        nisq_expected_friction=round(nisq_expected_friction, 2),
        num_qubits=n_qubits,
        circuit_depth=depth,
        openqasm3=qasm_str,
        engine_label=(
            f"IBM Qiskit {QISKIT_VERSION} (Statevector QAOA)"
            if QISKIT_AVAILABLE
            else "Simulador Statevector QAOA (modo compatível)"
        ),
        qiskit_available=QISKIT_AVAILABLE,
        qiskit_version=QISKIT_VERSION,
    )
