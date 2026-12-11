"""Estilos CSS calmos, fofos, responsivos e acessíveis para o Ressona.

Adapta-se a celulares, tablets e telas amplas, com 3 modos sensoriais
(Modo Calmo, Alto Contraste WCAG AAA e Modo Noturno), ampliação de fonte
(100% ou 120%) e animações lentas opcionais para a mascote Onda.
"""

from __future__ import annotations

PALETTES = {
    "Modo Calmo": {
        "bg": "#F6F8F6",
        "surface": "#FFFFFF",
        "surface_soft": "#EAF2EE",
        "mascot_bg": "#F1F0FA",
        "text": "#1D2F2D",
        "muted": "#4A625F",
        "accent": "#2D6A65",
        "accent_hover": "#23534F",
        "border": "#CFE0DA",
        "badge_bg": "#E1EFEA",
        "badge_text": "#1E514C",
        "warm": "#B87D24",
    },
    "Alto Contraste (WCAG AAA)": {
        "bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_soft": "#F2F7F6",
        "mascot_bg": "#F4F4FF",
        "text": "#0B1312",
        "muted": "#1F2E2C",
        "accent": "#004D40",
        "accent_hover": "#00362D",
        "border": "#0B1312",
        "badge_bg": "#E0F2F1",
        "badge_text": "#00362D",
        "warm": "#7A4F00",
    },
    "Modo Noturno": {
        "bg": "#141D1C",
        "surface": "#1C2927",
        "surface_soft": "#243533",
        "mascot_bg": "#232536",
        "text": "#E8F1EF",
        "muted": "#B6C9C5",
        "accent": "#6CB5A7",
        "accent_hover": "#82C6B9",
        "border": "#364F4B",
        "badge_bg": "#243D39",
        "badge_text": "#C6ECE4",
        "warm": "#E0B366",
    },
}


def build_custom_css(
    visual_mode: str = "Modo Calmo",
    large_font: bool = False,
    gentle_animations: bool = True,
) -> str:
    """Retorna bloco <style> responsivo adaptado ao conforto sensorial escolhido."""
    p = PALETTES.get(visual_mode, PALETTES["Modo Calmo"])
    base_size = "18px" if large_font else "15.5px"
    title_size = "1.95rem" if large_font else "1.68rem"
    border_width = "2px" if visual_mode == "Alto Contraste (WCAG AAA)" else "1px"
    button_text = "#10211F" if visual_mode == "Modo Noturno" else "#FFFFFF"

    animation_css = ""
    if gentle_animations and visual_mode != "Alto Contraste (WCAG AAA)":
        animation_css = """
  @keyframes ondaFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
  }
  @keyframes ondaBreathe {
    0%, 100% { transform: scale(1.0); }
    33% { transform: scale(1.07); }
    66% { transform: scale(1.07); }
  }
  @keyframes ondaStarGlow {
    0%, 100% { opacity: 0.78; }
    50% { opacity: 1.0; }
  }
  .onda-float {
    animation: ondaFloat 5.5s ease-in-out infinite;
  }
  .onda-breathe {
    animation: ondaBreathe 12s ease-in-out infinite;
    transform-origin: center;
  }
  .onda-star-glow {
    animation: ondaStarGlow 4.5s ease-in-out infinite;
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

  .block-container {{
    max-width: 960px !important;
    padding-top: 1.25rem !important;
    padding-bottom: 3rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
  }}

  h1, h2, h3, h4, p, label, li, span, div {{
    color: {p['text']};
  }}

  .ressona-hero {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 22px;
    padding: 1.35rem 1.5rem;
    margin-bottom: 1.1rem;
    box-shadow: 0 4px 16px rgba(29, 47, 45, 0.04);
  }}

  .ressona-title {{
    font-size: {title_size};
    font-weight: 700;
    color: {p['accent']} !important;
    margin: 0 0 0.25rem 0;
    line-height: 1.25;
  }}

  .ressona-subtitle {{
    color: {p['muted']} !important;
    margin: 0;
    line-height: 1.5;
  }}

  .ressona-pill {{
    display: inline-block;
    background: {p['badge_bg']};
    color: {p['badge_text']} !important;
    border: {border_width} solid {p['border']};
    border-radius: 999px;
    padding: 0.25rem 0.75rem;
    font-size: 0.84em;
    font-weight: 600;
    margin-right: 0.4rem;
    margin-top: 0.55rem;
  }}

  .onda-card {{
    display: flex;
    align-items: center;
    gap: 1rem;
    background: {p['mascot_bg']};
    border: {border_width} solid {p['border']};
    border-radius: 20px;
    padding: 0.95rem 1.2rem;
    margin: 0.75rem 0 1.2rem 0;
  }}

  .onda-avatar {{
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .onda-title {{
    font-weight: 700;
    color: {p['accent']} !important;
    margin-bottom: 0.15rem;
  }}

  .onda-text {{
    color: {p['text']} !important;
    line-height: 1.48;
  }}

  .calm-card {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 20px;
    padding: 1.15rem 1.3rem;
    margin-bottom: 1rem;
  }}

  .calm-card-soft {{
    background: {p['surface_soft']};
    border: {border_width} solid {p['border']};
    border-radius: 18px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.9rem;
  }}

  .metric-box {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 18px;
    padding: 1rem;
    text-align: center;
    margin-bottom: 0.6rem;
  }}

  .metric-value {{
    font-size: 1.55rem;
    font-weight: 700;
    color: {p['accent']} !important;
    margin-bottom: 0.15rem;
  }}

  .metric-label {{
    font-size: 0.88em;
    color: {p['muted']} !important;
  }}

  .pause-box {{
    background: {p['mascot_bg']};
    border: 2px solid {p['accent']};
    border-radius: 22px;
    padding: 1.3rem 1.4rem;
    margin-bottom: 1.2rem;
  }}

  .stButton > button {{
    background-color: {p['accent']} !important;
    color: {button_text} !important;
    border: {border_width} solid {p['accent']} !important;
    border-radius: 14px !important;
    min-height: 48px !important;
    padding: 0.5rem 1.15rem !important;
    font-weight: 600 !important;
    width: 100%;
  }}

  .stButton > button:hover {{
    background-color: {p['accent_hover']} !important;
  }}

  div[data-testid="stTabs"] [role="tablist"] {{
    gap: 0.45rem;
    flex-wrap: wrap;
  }}

  div[data-testid="stTabs"] button {{
    border-radius: 14px 14px 0 0 !important;
    padding: 0.65rem 1.05rem !important;
    min-height: 46px !important;
    font-weight: 600 !important;
    color: {p['text']} !important;
  }}

  div[data-testid="stTabs"] button[aria-selected="true"] {{
    background-color: {p['surface_soft']} !important;
    border-bottom: 3px solid {p['accent']} !important;
    color: {p['accent']} !important;
  }}

  div[data-testid="stExpander"] {{
    background-color: {p['surface']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 16px !important;
  }}
  {animation_css}
  @media (max-width: 768px) {{
    .block-container {{
      padding-top: 0.85rem !important;
      padding-left: 0.75rem !important;
      padding-right: 0.75rem !important;
    }}

    .ressona-hero {{
      padding: 1rem 1.05rem;
      border-radius: 18px;
    }}

    .ressona-title {{
      font-size: 1.45rem;
    }}

    .onda-card {{
      flex-direction: column;
      text-align: center;
      padding: 1rem;
      gap: 0.65rem;
    }}

    .calm-card, .calm-card-soft, .pause-box {{
      padding: 0.95rem 1rem;
      border-radius: 16px;
    }}

    div[data-testid="stTabs"] button {{
      flex: 1 1 auto;
      padding: 0.55rem 0.75rem !important;
      font-size: 0.92em !important;
    }}
  }}
</style>
""".strip()
