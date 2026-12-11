"""Suíte de QA automatizado do Ressona (domínio, LGPD, Dontpad, tradutor real, XSS, APIs abertas e QAOA)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.domain.agreement import (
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
from src.services.open_apis import geocode_place, haversine_meters
from src.services.space_store import (
    delete_space,
    load_space,
    normalize_space_slug,
    save_space,
)
from src.ui.mascot import (
    MICRO_WINS,
    compute_syntony_progress,
    compute_syntony_state,
    get_onda_reaction,
    render_ambiguity_meter,
    render_breathing_orb,
    render_floating_onda,
    render_onda_guide,
    render_onda_svg,
    render_syntony_hud,
)
from src.ui.styles import build_custom_css


class TestAgreementDomain(unittest.TestCase):
    def test_base64url_roundtrip_and_sanitization(self) -> None:
        original = WorkAgreement(
            preferred_name="<b>Ana</b>",
            channel="async_text",
            meetings="agenda_before",
            focus="deep_blocks",
            feedback="literal_written",
            priority_change="explicit_tradeoff",
            daily_battery=80,
            personal_note="Prefiro pausas de 10 min <script>alert(1)</script>",
        )
        token = encode_agreement_token(original)
        decoded = decode_agreement_token(token)

        self.assertEqual(decoded.preferred_name, "Ana")
        self.assertEqual(decoded.channel, "async_text")
        self.assertEqual(decoded.daily_battery, 80)
        self.assertNotIn("<script>", decoded.personal_note)

    def test_invalid_token_raises_cleanly(self) -> None:
        with self.assertRaises(Exception):
            decode_agreement_token("%%%token_invalido%%%")

    def test_battery_bounds_are_clamped(self) -> None:
        ag_low = WorkAgreement(
            preferred_name="Teste",
            channel="async_text",
            meetings="agenda_before",
            focus="deep_blocks",
            feedback="literal_written",
            priority_change="explicit_tradeoff",
            daily_battery=5,
        )
        decoded = decode_agreement_token(encode_agreement_token(ag_low))
        self.assertEqual(decoded.daily_battery, 20)

    def test_clinical_disclosure_warning(self) -> None:
        self.assertTrue(contains_clinical_disclosure("Tenho laudo e CID"))
        self.assertFalse(contains_clinical_disclosure("Prefiro pauta escrita antes"))

    def test_manager_microactions_and_card_text(self) -> None:
        ag = WorkAgreement(
            preferred_name="Beatriz",
            channel="visual_board",
            meetings="camera_optional",
            focus="sensory_pause",
            feedback="step_by_step",
            priority_change="advance_notice",
            daily_battery=70,
        )
        guide = build_manager_microactions(ag)
        self.assertEqual(len(guide["weekly_actions"]), 3)
        self.assertEqual(len(guide["milestones_30_60_90"]), 3)
        card = format_agreement_card_text(ag)
        self.assertIn("Beatriz", card)
        self.assertIn("70%", card)

    def test_sanitize_truncates_and_strips_html(self) -> None:
        self.assertEqual(sanitize_text("  <i>Oi</i>   mundo  "), "Oi mundo")
        self.assertEqual(len(sanitize_text("a" * 300, max_len=50)), 50)


class TestDontpadSpaceStore(unittest.TestCase):
    def test_slug_normalization_save_load_and_delete(self) -> None:
        self.assertEqual(normalize_space_slug("  Meu Espaço 01! "), "meu-espaco-01")
        with tempfile.TemporaryDirectory() as tmpdir:
            store_file = Path(tmpdir) / "spaces.json"
            slug = save_space("Beatriz Dev", {"visual_mode": "Modo Noturno"}, store_file)
            self.assertEqual(slug, "beatriz-dev")

            loaded = load_space("Beatriz Dev", store_file)
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded["visual_mode"], "Modo Noturno")

            deleted = delete_space("beatriz-dev", store_file)
            self.assertTrue(deleted)
            self.assertIsNone(load_space("beatriz-dev", store_file))
            self.assertFalse(delete_space("beatriz-dev", store_file))


class TestLiteralTranslator(unittest.TestCase):
    def test_detects_ambiguities_in_all_sector_examples(self) -> None:
        for sector, sample in SECTOR_EXAMPLES.items():
            if not sample.strip():
                continue
            res = translate_demand(sample)
            self.assertTrue(res.objective, f"Objetivo vazio em {sector}")
            self.assertTrue(res.literal_rewrite)
            self.assertGreaterEqual(len(res.literal_steps), 2)
            self.assertGreaterEqual(len(res.detected_ambiguities), 2)
            self.assertEqual(len(res.ready_replies), 2)

    def test_translates_arbitrary_real_user_message(self) -> None:
        msg = "Bom dia! Preciso que você dê um pulo na recepção e depois me mande um feedback pra ontem."
        res = translate_demand(msg)
        self.assertIn("prioridade alta", res.literal_rewrite)
        self.assertGreaterEqual(len(res.literal_steps), 2)
        self.assertTrue(any("horário limite" in r for r in res.ready_replies))

    def test_empty_message_is_handled_gracefully(self) -> None:
        res = translate_demand("   ")
        self.assertEqual(res.detected_ambiguities, [])
        self.assertEqual(res.ready_replies, [])
        self.assertEqual(res.literal_steps, [])


class TestQuantumEngine(unittest.TestCase):
    def test_qaoa_optimizes_team_plan_and_exports_qasm(self) -> None:
        members, tasks = default_team_scenario(
            user_name="Você", user_channel="async_text", user_battery=70
        )
        weights = OptimizationWeights(qaoa_layers=2, max_iterations=45)
        result = optimize_team_plan(members, tasks, weights)

        self.assertEqual(result.num_qubits, 9)
        self.assertEqual(len(result.assignments), 3)
        self.assertLessEqual(result.quantum_friction, result.naive_friction)
        self.assertGreater(result.friction_reduction_pct, 0.0)
        self.assertGreaterEqual(result.approximation_ratio, 0.9)
        self.assertIn("OPENQASM", result.openqasm3)

        total_task_effort = sum(t.effort_points for t in tasks)
        total_member_effort = sum(
            int(v["effort"]) for v in result.member_loads.values()
        )
        self.assertEqual(total_task_effort, total_member_effort)

    def test_empty_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            optimize_team_plan([], [])


class TestOpenApisAndUI(unittest.TestCase):
    def test_haversine_and_empty_geocode(self) -> None:
        self.assertEqual(haversine_meters(-8.05, -34.88, -8.05, -34.88), 0)
        dist = haversine_meters(-8.05, -34.88, -8.06, -34.88)
        self.assertGreater(dist, 1000)
        self.assertLess(dist, 1200)
        self.assertIsNone(geocode_place("   "))

    def test_mascot_escapes_html_and_renders_floating_svg(self) -> None:
        svg = render_onda_svg("sintonia", animated=True)
        self.assertIn("<svg", svg)
        self.assertIn("onda-float", svg)
        card = render_onda_guide("<script>x</script>", "Oi", "pausa", animated=True)
        self.assertNotIn("<script>", card)
        self.assertIn("&lt;script&gt;", card)
        self.assertIn("onda-breathe", card)
        dock = render_floating_onda("Oi", "<b>Teste</b>", "acolhedor", animated=True)
        self.assertIn("onda-floating-dock", dock)
        self.assertNotIn("<b>Teste</b>", dock)

    def test_responsive_css_modes(self) -> None:
        for mode in ("Modo Calmo", "Alto Contraste (WCAG AAA)", "Modo Noturno"):
            css = build_custom_css(mode, large_font=True, gentle_animations=True)
            self.assertIn("@media (max-width: 768px)", css)
            self.assertIn("18px", css)
            self.assertIn("padding-top: 4.5rem", css)


    def test_calm_gamification_syntony_and_no_markdown_html_breaks(self) -> None:
        ms = {"acordo": True, "tradutor": True, "equipe": False, "cuidado": False}
        done, total, title = compute_syntony_progress(ms)
        self.assertEqual(done, 2)
        self.assertEqual(total, 4)
        self.assertEqual(title, "Maré Calma")

        state_lv5 = compute_syntony_state(
            {"acordo": True, "tradutor": True, "equipe": True, "cuidado": True},
            micro_wins_count=2,
            steps_checked=4,
            breath_cycles=2,
        )
        self.assertEqual(state_lv5.level, 5)
        self.assertEqual(state_lv5.title, "Farol")
        self.assertGreaterEqual(state_lv5.xp, 110)

        mood, tag, t, msg = get_onda_reaction(
            "Ana", 70, checkin="win", micro_win=MICRO_WINS[0], syntony_done=2
        )
        self.assertEqual(mood, "sintonia")
        self.assertIn("Vitória", tag)
        self.assertIn(MICRO_WINS[0], msg)

        # Garante zero quebras de linha em todo HTML (previne bug do CommonMark no Streamlit)
        for html_block in (
            render_floating_onda("Oi! Sou a Onda.", "Teste", "acolhedor", syntony_badge=""),
            render_floating_onda("Oi! Sou a Onda.", "Teste", "sintonia", stars=5, syntony_badge="Nv. 5"),
            render_onda_guide("Respire", "Sem pressa", "pausa", animated=True, stars=3),
            render_breathing_orb(cycles_done=2, animated=True),
            render_syntony_hud(state_lv5, ms),
            render_ambiguity_meter(0),
            render_ambiguity_meter(3),
            render_onda_svg("sintonia", animated=True, stars=5),
        ):
            self.assertNotIn("\n", html_block)
            self.assertNotIn("    <", html_block)


if __name__ == "__main__":
    unittest.main()
