"""Estilos CSS limpos, calmos, responsivos e acessíveis (WCAG AAA) para o Ressona.

Inclui mascote Onda flutuante pela tela, botão sol/lua para alternância de
tema, contraste garantido em todos os botões e animações suaves opcionais.
"""

from __future__ import annotations

PALETTES = {
    "Modo Calmo": {
        "bg": "#F7F9F8",
        "surface": "#FFFFFF",
        "surface_soft": "#EDF4F1",
        "mascot_bg": "#F3F1FA",
        "text": "#1E302E",
        "muted": "#516966",
        "accent": "#2B6A64",
        "accent_hover": "#21544F",
        "border": "#D7E4DF",
        "badge_bg": "#E4F1EC",
        "badge_text": "#1E514C",
        "btn_text": "#FFFFFF",
        "shadow": "rgba(29, 47, 45, 0.12)",
    },
    "Alto Contraste (WCAG AAA)": {
        "bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_soft": "#F1F7F6",
        "mascot_bg": "#F3F2FC",
        "text": "#0A1211",
        "muted": "#1C2B29",
        "accent": "#004D40",
        "accent_hover": "#00352C",
        "border": "#0A1211",
        "badge_bg": "#E0F2F1",
        "badge_text": "#00352C",
        "btn_text": "#FFFFFF",
        "shadow": "rgba(10, 18, 17, 0.20)",
    },
    "Modo Noturno": {
        "bg": "#131C1B",
        "surface": "#1B2826",
        "surface_soft": "#233432",
        "mascot_bg": "#222436",
        "text": "#EAF2F0",
        "muted": "#B5C9C5",
        "accent": "#6DB8AA",
        "accent_hover": "#84C9BC",
        "border": "#344D49",
        "badge_bg": "#223A36",
        "badge_text": "#CBEFE8",
        "btn_text": "#0E1D1B",
        "shadow": "rgba(0, 0, 0, 0.42)",
    },
}


def build_custom_css(
    visual_mode: str = "Modo Calmo",
    large_font: bool = False,
    gentle_animations: bool = True,
) -> str:
    """Retorna bloco <style> limpo, responsivo e com mascote flutuante."""
    p = PALETTES.get(visual_mode, PALETTES["Modo Calmo"])
    base_size = "18px" if large_font else "15.5px"
    border_width = "2px" if visual_mode == "Alto Contraste (WCAG AAA)" else "1px"

    if gentle_animations and visual_mode != "Alto Contraste (WCAG AAA)":
        animation_css = """
  @keyframes ondaFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-6px); }
  }
  @keyframes ondaBreathe {
    0%, 100% { transform: scale(1.0); }
    33% { transform: scale(1.08); }
    66% { transform: scale(1.08); }
  }
  @keyframes ondaStarGlow {
    0%, 100% { opacity: 0.72; }
    50% { opacity: 1.0; }
  }
  .onda-float {
    animation: ondaFloat 4.8s ease-in-out infinite;
  }
  .onda-breathe {
    animation: ondaBreathe 12s ease-in-out infinite;
    transform-origin: center;
  }
  .onda-star-glow {
    animation: ondaStarGlow 4s ease-in-out infinite;
  }
  @media (prefers-reduced-motion: reduce) {
    .onda-float, .onda-breathe, .onda-star-glow {
      animation: none !important;
    }
  }
"""
    else:
        animation_css = """
  .onda-float, .onda-breathe, .onda-star-glow {
    animation: none !important;
  }
"""

    return f"""
<style>
  *, *::before, *::after {{
    box-sizing: border-box;
  }}

  html, body, .stApp {{
    background-color: {p['bg']} !important;
    color: {p['text']} !important;
    font-size: {base_size} !important;
    overflow-x: hidden !important;
  }}

  /* Respiro superior e inferior para não cortar nem colidir com a Onda flutuante */
  .block-container {{
    max-width: 800px !important;
    padding-top: 3.5rem !important;
    padding-bottom: 7.5rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
  }}

  .stMarkdown, .stMarkdown p, .stMarkdown li, label, .stCaption {{
    color: {p['text']} !important;
  }}

  .ressona-brand {{
    font-size: 1.72rem;
    font-weight: 700;
    color: {p['accent']} !important;
    letter-spacing: -0.02em;
    margin: 0;
    line-height: 1.2;
  }}

  .ressona-tagline {{
    color: {p['muted']} !important;
    font-size: 0.9em;
    margin: 0.15rem 0 0 0;
  }}

  /* Mascote Onda flutuante no canto inferior direito */
  .onda-floating-dock {{
    position: fixed;
    right: 22px;
    bottom: 58px;
    z-index: 999;
    display: flex;
    align-items: flex-end;
    gap: 0.65rem;
    pointer-events: none;
    max-width: 310px;
  }}

  .onda-floating-bubble {{
    background: {p['mascot_bg']};
    border: {border_width} solid {p['border']};
    border-radius: 18px 18px 4px 18px;
    padding: 0.65rem 0.9rem;
    box-shadow: 0 8px 24px {p['shadow']};
  }}

  .onda-floating-title {{
    font-weight: 700;
    font-size: 0.86em;
    color: {p['accent']} !important;
    margin-bottom: 0.15rem;
  }}

  .onda-floating-msg {{
    font-size: 0.82em;
    color: {p['text']} !important;
    line-height: 1.38;
  }}

  .onda-floating-orb {{
    flex: 0 0 auto;
    width: 74px;
    height: 74px;
    border-radius: 50%;
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    box-shadow: 0 8px 22px {p['shadow']};
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .onda-stage {{
    display: flex;
    align-items: center;
    gap: 1.15rem;
    background: {p['mascot_bg']};
    border: {border_width} solid {p['border']};
    border-radius: 22px;
    padding: 1.1rem 1.3rem;
    margin: 0.85rem 0 1rem 0;
  }}

  .onda-avatar {{
    flex: 0 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .onda-name-tag {{
    display: inline-block;
    background: {p['badge_bg']};
    color: {p['badge_text']} !important;
    border-radius: 999px;
    padding: 0.15rem 0.65rem;
    font-size: 0.78em;
    font-weight: 700;
    margin-bottom: 0.35rem;
  }}

  .onda-title {{
    font-weight: 700;
    font-size: 1.05em;
    color: {p['accent']} !important;
    margin: 0 0 0.2rem 0;
  }}

  .onda-text {{
    color: {p['text']} !important;
    margin: 0;
    line-height: 1.5;
  }}

  .calm-card {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 18px;
    padding: 1.15rem 1.25rem;
    margin-bottom: 0.9rem;
  }}

  .calm-card-soft {{
    background: {p['surface_soft']};
    border: {border_width} solid {p['border']};
    border-radius: 16px;
    padding: 0.95rem 1.15rem;
    margin-bottom: 0.75rem;
  }}

  .ressona-pill {{
    display: inline-block;
    background: {p['badge_bg']};
    color: {p['badge_text']} !important;
    border: 1px solid {p['border']};
    border-radius: 999px;
    padding: 0.2rem 0.7rem;
    font-size: 0.82em;
    font-weight: 600;
    margin-right: 0.35rem;
    margin-top: 0.45rem;
  }}

  .metric-box {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 16px;
    padding: 0.95rem;
    text-align: center;
    margin-bottom: 0.55rem;
  }}

  .metric-value {{
    font-size: 1.5rem;
    font-weight: 700;
    color: {p['accent']} !important;
  }}

  .metric-label {{
    font-size: 0.85em;
    color: {p['muted']} !important;
  }}

  .pause-box {{
    background: {p['surface']};
    border: 2px solid {p['accent']};
    border-radius: 20px;
    padding: 1.25rem 1.35rem;
    margin-bottom: 1rem;
  }}

  /* Contraste garantido em TODOS os botões */
  .stButton > button,
  .stDownloadButton > button {{
    background-color: {p['accent']} !important;
    color: {p['btn_text']} !important;
    border: {border_width} solid {p['accent']} !important;
    border-radius: 14px !important;
    min-height: 46px !important;
    padding: 0.45rem 0.9rem !important;
    font-weight: 600 !important;
    width: 100%;
  }}

  .stButton > button *,
  .stDownloadButton > button * {{
    color: {p['btn_text']} !important;
  }}

  .stButton > button:hover,
  .stDownloadButton > button:hover {{
    background-color: {p['accent_hover']} !important;
  }}

  .stButton > button[kind="secondary"] {{
    background-color: {p['surface']} !important;
    color: {p['accent']} !important;
    border: {border_width} solid {p['border']} !important;
  }}

  .stButton > button[kind="secondary"] * {{
    color: {p['accent']} !important;
  }}

  .stButton > button[kind="secondary"]:hover {{
    background-color: {p['surface_soft']} !important;
    border-color: {p['accent']} !important;
  }}

  div[data-testid="stPopover"] > button {{
    background-color: {p['surface']} !important;
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 14px !important;
    min-height: 46px !important;
    font-weight: 600 !important;
    width: 100%;
  }}

  div[data-testid="stPopover"] > button * {{
    color: {p['text']} !important;
  }}

  div[data-testid="stTabs"] [role="tablist"] {{
    gap: 0.4rem;
    flex-wrap: wrap;
    margin-bottom: 0.75rem;
  }}

  div[data-testid="stTabs"] button {{
    border-radius: 12px !important;
    padding: 0.55rem 1rem !important;
    min-height: 44px !important;
    font-weight: 600 !important;
    color: {p['muted']} !important;
    background: transparent !important;
  }}

  div[data-testid="stTabs"] button[aria-selected="true"] {{
    background-color: {p['surface_soft']} !important;
    color: {p['accent']} !important;
    border-bottom: 3px solid {p['accent']} !important;
  }}

  div[data-testid="stExpander"] {{
    background-color: {p['surface']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 16px !important;
  }}
  {animation_css}
  @media (max-width: 768px) {{
    .block-container {{
      padding-top: 3.1rem !important;
      padding-bottom: 6.5rem !important;
      padding-left: 0.85rem !important;
      padding-right: 0.85rem !important;
    }}

    .onda-floating-dock {{
      right: 12px;
      bottom: 52px;
      max-width: 245px;
      gap: 0.45rem;
    }}

    .onda-floating-orb {{
      width: 58px;
      height: 58px;
    }}

    .onda-floating-bubble {{
      padding: 0.5rem 0.7rem;
      font-size: 0.9em;
    }}

    .onda-stage {{
      flex-direction: column;
      text-align: center;
      padding: 1rem;
      gap: 0.7rem;
    }}

    div[data-testid="stTabs"] button {{
      flex: 1 1 auto;
      padding: 0.5rem 0.7rem !important;
      font-size: 0.92em !important;
    }}
  }}
</style>
""".strip()
