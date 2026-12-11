"""Sistema de design web moderno em Python para o Ressona.

Transforma a interface Streamlit em um aplicativo web autoral, calmo e
minimalista: fundo orgânico suave, cartões com profundidade leve, abas em
pílula segmentada, botões táteis com microanimação, controles sem vermelho
padrão e legibilidade garantida nos 3 modos visuais (Modo Calmo, Alto
contraste e Modo Noturno).
"""

from __future__ import annotations

PALETTES = {
    "Modo Calmo": {
        "bg": "#F2F6F5",
        "bg_gradient": (
            "radial-gradient(circle at 12% 8%, rgba(110, 163, 152, 0.16) 0%, transparent 42%), "
            "radial-gradient(circle at 88% 18%, rgba(164, 152, 212, 0.12) 0%, transparent 40%), "
            "linear-gradient(180deg, #F6F9F8 0%, #EFF4F2 100%)"
        ),
        "surface": "rgba(255, 255, 255, 0.92)",
        "surface_solid": "#FFFFFF",
        "surface_soft": "#E7F0ED",
        "surface_hover": "#DDEAE6",
        "input_bg": "#FFFFFF",
        "code_bg": "#EDF4F2",
        "mascot_bg": "rgba(255, 255, 255, 0.94)",
        "text": "#152624",
        "muted": "#506966",
        "accent": "#1F625B",
        "accent_2": "#2C7D74",
        "accent_hover": "#174E48",
        "accent_ring": "rgba(31, 98, 91, 0.22)",
        "link": "#185851",
        "border": "rgba(31, 98, 91, 0.14)",
        "badge_bg": "#E1F0EB",
        "badge_text": "#164A44",
        "btn_text": "#FFFFFF",
        "shadow_sm": "0 4px 16px rgba(21, 38, 36, 0.05)",
        "shadow_md": "0 12px 32px rgba(21, 38, 36, 0.09)",
        "btn_shadow": "0 6px 16px rgba(31, 98, 91, 0.22)",
    },
    "Alto Contraste (WCAG AAA)": {
        "bg": "#FFFFFF",
        "bg_gradient": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_solid": "#FFFFFF",
        "surface_soft": "#EEF5F4",
        "surface_hover": "#DFECEA",
        "input_bg": "#FFFFFF",
        "code_bg": "#F2F6F5",
        "mascot_bg": "#FFFFFF",
        "text": "#08100F",
        "muted": "#162422",
        "accent": "#004D40",
        "accent_2": "#005B4C",
        "accent_hover": "#00332A",
        "accent_ring": "rgba(0, 77, 64, 0.35)",
        "link": "#004D40",
        "border": "#08100F",
        "badge_bg": "#DFF2EF",
        "badge_text": "#00332A",
        "btn_text": "#FFFFFF",
        "shadow_sm": "0 2px 6px rgba(8, 16, 15, 0.10)",
        "shadow_md": "0 8px 20px rgba(8, 16, 15, 0.16)",
        "btn_shadow": "0 4px 10px rgba(0, 77, 64, 0.28)",
    },
    "Modo Noturno": {
        "bg": "#0D1514",
        "bg_gradient": (
            "radial-gradient(circle at 14% 10%, rgba(118, 201, 186, 0.12) 0%, transparent 45%), "
            "radial-gradient(circle at 86% 22%, rgba(138, 130, 196, 0.10) 0%, transparent 42%), "
            "linear-gradient(180deg, #0D1514 0%, #111C1A 100%)"
        ),
        "surface": "rgba(24, 37, 35, 0.92)",
        "surface_solid": "#182523",
        "surface_soft": "#1F302D",
        "surface_hover": "#273C38",
        "input_bg": "#1B2A28",
        "code_bg": "#14201E",
        "mascot_bg": "rgba(24, 37, 35, 0.95)",
        "text": "#F2F7F6",
        "muted": "#BDCECA",
        "accent": "#76C9BA",
        "accent_2": "#8CD6C8",
        "accent_hover": "#98DFD2",
        "accent_ring": "rgba(118, 201, 186, 0.28)",
        "link": "#98DFD2",
        "border": "rgba(118, 201, 186, 0.22)",
        "badge_bg": "#213A36",
        "badge_text": "#DCF5F0",
        "btn_text": "#091614",
        "shadow_sm": "0 4px 16px rgba(0, 0, 0, 0.30)",
        "shadow_md": "0 14px 34px rgba(0, 0, 0, 0.48)",
        "btn_shadow": "0 6px 18px rgba(0, 0, 0, 0.38)",
    },
}


def build_custom_css(
    visual_mode: str = "Modo Calmo",
    large_font: bool = False,
    gentle_animations: bool = True,
) -> str:
    """Retorna o sistema de design CSS completo com acabamento de web app moderno."""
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
  @keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .onda-float {
    animation: ondaFloat 5s ease-in-out infinite;
  }
  .onda-breathe {
    animation: ondaBreathe 12s ease-in-out infinite;
    transform-origin: center;
  }
  .onda-star-glow {
    animation: ondaStarGlow 4s ease-in-out infinite;
  }
  @keyframes breathingExpand {
    0%, 100% { transform: scale(0.92); opacity: 0.85; }
    33% { transform: scale(1.12); opacity: 1.0; }
    66% { transform: scale(1.12); opacity: 1.0; }
  }
  .breathing-active {
    animation: breathingExpand 12s ease-in-out infinite;
  }
  .calm-card, .metric-box, .live-preview-card, .agreement-hero-card {
    animation: fadeSlideUp 0.25s ease-out;
  }
  @media (prefers-reduced-motion: reduce) {
    .onda-float, .onda-breathe, .onda-star-glow, .breathing-active, .calm-card, .metric-box, .live-preview-card, .agreement-hero-card {
      animation: none !important;
    }
  }
"""
    else:
        animation_css = """
  .onda-float, .onda-breathe, .onda-star-glow, .breathing-active {
    animation: none !important;
  }
"""

    return f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

  *, *::before, *::after {{
    box-sizing: border-box;
  }}

  html, body, .stApp, [data-testid="stAppViewContainer"] {{
    background: {p['bg_gradient']} !important;
    background-attachment: fixed !important;
    color: {p['text']} !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    font-size: {base_size} !important;
    line-height: 1.6 !important;
    overflow-x: hidden !important;
    -webkit-font-smoothing: antialiased;
  }}

  [data-testid="stHeader"] {{
    background-color: transparent !important;
  }}

  footer {{
    visibility: hidden !important;
  }}

  /* Respiro amplo no topo e no rodapé */
  .block-container {{
    max-width: 960px !important;
    padding-top: 4.5rem !important;
    padding-bottom: 7.5rem !important;
    padding-left: 1.4rem !important;
    padding-right: 1.4rem !important;
  }}

  /* Tipografia limpa em todos os modos */
  .stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown strong,
  label, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"],
  [data-testid="stRadio"] label, [data-testid="stRadio"] p,
  [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] p {{
    color: {p['text']} !important;
  }}

  [data-testid="stWidgetLabel"] p {{
    font-weight: 600 !important;
    font-size: 0.92em !important;
    margin-bottom: 0.28rem !important;
  }}

  [data-testid="stCaptionContainer"] p {{
    color: {p['muted']} !important;
    font-size: 0.87em !important;
  }}

  a {{
    color: {p['link']} !important;
    font-weight: 600;
    text-decoration: none;
    border-bottom: 1.5px solid {p['link']};
    padding-bottom: 1px;
  }}

  a:hover {{
    opacity: 0.8;
  }}

  /* Marca com emblema SVG suave */
  .ressona-brand-wrap {{
    display: flex;
    align-items: center;
    gap: 0.6rem;
  }}

  .ressona-logo-dot {{
    width: 34px;
    height: 34px;
    border-radius: 12px;
    background: linear-gradient(135deg, {p['accent_2']} 0%, {p['accent']} 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: {p['btn_shadow']};
    flex: 0 0 auto;
  }}

  .ressona-brand {{
    font-size: 1.58rem;
    font-weight: 800;
    color: {p['text']} !important;
    letter-spacing: -0.03em;
    margin: 0;
    line-height: 1.1;
  }}

  .ressona-space-badge {{
    display: inline-block;
    font-size: 0.74em;
    color: {p['badge_text']} !important;
    background: {p['badge_bg']};
    border-radius: 999px;
    padding: 0.1rem 0.55rem;
    margin-left: 0.35rem;
    font-weight: 600;
    vertical-align: middle;
  }}

  /* Inputs, textareas e selectboxes com acabamento web */
  input, textarea,
  [data-baseweb="input"],
  [data-baseweb="textarea"],
  [data-baseweb="base-input"],
  [data-baseweb="select"] > div {{
    background-color: {p['input_bg']} !important;
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 14px !important;
    box-shadow: {p['shadow_sm']} !important;
    transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
  }}

  [data-baseweb="input"]:focus-within,
  [data-baseweb="textarea"]:focus-within,
  [data-baseweb="select"] > div:focus-within {{
    border-color: {p['accent']} !important;
    box-shadow: 0 0 0 3.5px {p['accent_ring']} !important;
  }}

  input::placeholder, textarea::placeholder {{
    color: {p['muted']} !important;
    opacity: 0.8 !important;
  }}

  [data-baseweb="select"] span,
  [data-baseweb="select"] div,
  [data-baseweb="select"] svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
  }}

  /* Menus dropdown e Popovers com vidro suave */
  [data-baseweb="popover"],
  [data-baseweb="menu"],
  [role="listbox"],
  [role="option"],
  [data-testid="stPopoverBody"] {{
    background-color: {p['surface_solid']} !important;
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 18px !important;
    box-shadow: {p['shadow_md']} !important;
  }}

  [role="option"]:hover,
  [role="option"][aria-selected="true"] {{
    background-color: {p['surface_soft']} !important;
    color: {p['accent']} !important;
  }}

  /* Sliders e Toggles no tom calmo do Ressona */
  [data-testid="stSlider"] [role="slider"] {{
    background-color: {p['accent']} !important;
    border: 2.5px solid {p['surface_solid']} !important;
    box-shadow: 0 2px 8px {p['accent_ring']} !important;
    width: 19px !important;
    height: 19px !important;
  }}

  [data-testid="stSlider"] [data-testid="stThumbValue"] {{
    color: {p['accent']} !important;
    font-weight: 700 !important;
  }}

  [data-baseweb="slider"] > div > div > div {{
    background-color: {p['surface_soft']} !important;
  }}

  [data-testid="stCheckbox"] input:checked + div,
  [data-baseweb="checkbox"] [aria-checked="true"] {{
    background-color: {p['accent']} !important;
    border-color: {p['accent']} !important;
  }}

  /* Controle segmentado para etapas */
  [data-testid="stRadio"] > div[role="radiogroup"] {{
    display: inline-flex !important;
    background: {p['surface_soft']} !important;
    padding: 4px !important;
    border-radius: 14px !important;
    border: {border_width} solid {p['border']} !important;
    gap: 4px !important;
    margin-bottom: 0.85rem !important;
  }}

  [data-testid="stRadio"] label[data-baseweb="radio"] {{
    background: transparent !important;
    border-radius: 11px !important;
    padding: 0.38rem 0.95rem !important;
    margin: 0 !important;
    transition: background-color 0.18s ease, box-shadow 0.18s ease !important;
  }}

  [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {{
    background: {p['surface_solid']} !important;
    box-shadow: {p['shadow_sm']} !important;
  }}

  [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {{
    color: {p['accent']} !important;
    font-weight: 700 !important;
  }}

  /* Blocos de código (Cartão pronto / Resposta pronta) */
  [data-testid="stCode"],
  [data-testid="stCode"] pre,
  [data-testid="stCode"] code {{
    background-color: {p['code_bg']} !important;
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 16px !important;
  }}

  /* Expanders elegantes */
  div[data-testid="stExpander"] {{
    background: {p['surface']} !important;
    backdrop-filter: blur(8px);
    border: {border_width} solid {p['border']} !important;
    border-radius: 16px !important;
    box-shadow: {p['shadow_sm']} !important;
  }}

  div[data-testid="stExpander"] summary,
  div[data-testid="stExpander"] summary p,
  div[data-testid="stExpander"] summary svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
    font-weight: 600 !important;
  }}

  /* Mascote Onda flutuante com vidro fosco e brilho suave */
  .onda-floating-dock {{
    position: fixed;
    right: 22px;
    bottom: 58px;
    z-index: 999;
    display: flex;
    align-items: flex-end;
    gap: 0.6rem;
    pointer-events: auto;
    max-width: 280px;
    transition: transform 0.22s ease;
  }}

  .onda-floating-dock:hover {{
    transform: translateY(-4px);
  }}

  .onda-floating-bubble {{
    background: {p['mascot_bg']};
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: {border_width} solid {p['border']};
    border-radius: 18px 18px 4px 18px;
    padding: 0.6rem 0.9rem;
    box-shadow: {p['shadow_md']};
  }}

  .onda-floating-title {{
    font-weight: 700;
    font-size: 0.82em;
    color: {p['accent']} !important;
    margin-bottom: 0.12rem;
  }}

  .onda-floating-msg {{
    font-size: 0.78em;
    color: {p['text']} !important;
    line-height: 1.4;
  }}

  .onda-floating-orb {{
    flex: 0 0 auto;
    width: 66px;
    height: 66px;
    border-radius: 50%;
    background: {p['surface_solid']};
    border: 2px solid {p['accent']};
    box-shadow: {p['shadow_md']};
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .onda-stage {{
    display: flex;
    align-items: center;
    gap: 1.2rem;
    background: {p['surface']};
    backdrop-filter: blur(10px);
    border: {border_width} solid {p['border']};
    border-radius: 22px;
    padding: 1.25rem 1.4rem;
    margin: 0.75rem 0 1rem 0;
    box-shadow: {p['shadow_md']};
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
    padding: 0.18rem 0.7rem;
    font-size: 0.76em;
    font-weight: 700;
    margin-bottom: 0.35rem;
  }}

  .onda-title {{
    font-weight: 700;
    font-size: 1.08em;
    color: {p['accent']} !important;
    margin: 0 0 0.22rem 0;
  }}

  .onda-text {{
    color: {p['text']} !important;
    margin: 0;
    line-height: 1.55;
  }}

  /* Cartões web modernos com hover suave */
  .calm-card, .live-preview-card {{
    background: {p['surface']};
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: {border_width} solid {p['border']};
    border-radius: 20px;
    padding: 1.2rem 1.35rem;
    margin-bottom: 0.9rem;
    box-shadow: {p['shadow_sm']};
    transition: transform 0.18s ease, box-shadow 0.2s ease, border-color 0.2s ease;
  }}

  .calm-card:hover {{
    transform: translateY(-2px);
    box-shadow: {p['shadow_md']};
    border-color: {p['accent']};
  }}

  .ressona-pill {{
    display: inline-block;
    background: {p['badge_bg']};
    color: {p['badge_text']} !important;
    border-radius: 999px;
    padding: 0.2rem 0.72rem;
    font-size: 0.78em;
    font-weight: 600;
    margin-right: 0.35rem;
    margin-top: 0.4rem;
  }}

  .metric-box {{
    background: {p['surface']};
    backdrop-filter: blur(8px);
    border: {border_width} solid {p['border']};
    border-radius: 20px;
    padding: 1.05rem 0.9rem;
    text-align: center;
    margin-bottom: 0.85rem;
    box-shadow: {p['shadow_sm']};
  }}

  .metric-value {{
    font-size: 1.55rem;
    font-weight: 800;
    color: {p['accent']} !important;
    letter-spacing: -0.025em;
  }}

  .metric-label {{
    font-size: 0.83em;
    color: {p['muted']} !important;
    margin-top: 0.15rem;
    font-weight: 600;
  }}

  .pause-box {{
    background: {p['surface']};
    border: 2px solid {p['accent']};
    border-radius: 22px;
    padding: 1.3rem 1.45rem;
    margin-bottom: 1rem;
    box-shadow: {p['shadow_md']};
  }}

  /* Botões táteis com acabamento de web app nativo */
  .stButton > button,
  .stDownloadButton > button {{
    background: linear-gradient(135deg, {p['accent_2']} 0%, {p['accent']} 100%) !important;
    color: {p['btn_text']} !important;
    border: {border_width} solid {p['accent']} !important;
    border-radius: 999px !important;
    min-height: 44px !important;
    padding: 0.45rem 1.15rem !important;
    font-weight: 700 !important;
    font-size: 0.92em !important;
    letter-spacing: -0.01em;
    width: 100%;
    white-space: nowrap !important;
    box-shadow: {p['btn_shadow']} !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease, filter 0.18s ease !important;
  }}

  .stButton > button *,
  .stDownloadButton > button * {{
    color: {p['btn_text']} !important;
  }}

  .stButton > button:hover,
  .stDownloadButton > button:hover {{
    filter: brightness(1.06);
    transform: translateY(-2px);
  }}

  .stButton > button:active,
  .stDownloadButton > button:active {{
    transform: translateY(0px);
  }}

  .stButton > button:focus-visible,
  .stDownloadButton > button:focus-visible,
  div[data-testid="stPopover"] > button:focus-visible {{
    outline: 2.5px dashed {p['accent']} !important;
    outline-offset: 3px !important;
  }}

  /* Botões secundários e ícones (pílulas limpas de vidro) */
  .stButton > button[kind="secondary"] {{
    background: {p['surface']} !important;
    backdrop-filter: blur(8px);
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    box-shadow: {p['shadow_sm']} !important;
    font-weight: 600 !important;
  }}

  .stButton > button[kind="secondary"] * {{
    color: {p['text']} !important;
  }}

  .stButton > button[kind="secondary"]:hover {{
    background: {p['surface_hover']} !important;
    border-color: {p['accent']} !important;
    transform: translateY(-1.5px);
  }}

  div[data-testid="stPopover"] > button {{
    background: {p['surface']} !important;
    backdrop-filter: blur(8px);
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 14px !important;
    min-height: 44px !important;
    padding: 0.4rem 0.65rem !important;
    font-weight: 600 !important;
    font-size: 0.96em !important;
    width: 100%;
    white-space: nowrap !important;
    box-shadow: {p['shadow_sm']} !important;
    transition: transform 0.15s ease, background 0.18s ease, border-color 0.18s ease !important;
  }}

  div[data-testid="stPopover"] > button:hover {{
    background: {p['surface_hover']} !important;
    border-color: {p['accent']} !important;
    transform: translateY(-1.5px);
  }}

  div[data-testid="stPopover"] > button *,
  div[data-testid="stPopover"] > button svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
  }}

  /* Abas em barra segmentada moderna */
  div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
  div[data-testid="stTabs"] [data-baseweb="tab-border"] {{
    display: none !important;
  }}

  div[data-testid="stTabs"] [role="tablist"] {{
    background: {p['surface_soft']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 999px !important;
    padding: 5px !important;
    gap: 5px !important;
    flex-wrap: wrap;
    margin-top: 0.75rem !important;
    margin-bottom: 1.35rem !important;
    box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.04);
  }}

  div[data-testid="stTabs"] button {{
    flex: 1 1 auto !important;
    border-radius: 999px !important;
    padding: 0.5rem 1.05rem !important;
    min-height: 42px !important;
    font-weight: 600 !important;
    font-size: 0.92em !important;
    color: {p['muted']} !important;
    background: transparent !important;
    border: none !important;
    transition: background-color 0.18s ease, color 0.18s ease, box-shadow 0.18s ease !important;
  }}

  div[data-testid="stTabs"] button:hover {{
    color: {p['text']} !important;
    background: {p['surface_hover']} !important;
  }}

  div[data-testid="stTabs"] button[aria-selected="true"] {{
    background: linear-gradient(135deg, {p['accent_2']} 0%, {p['accent']} 100%) !important;
    color: {p['btn_text']} !important;
    font-weight: 700 !important;
    box-shadow: {p['btn_shadow']} !important;
  }}

  div[data-testid="stTabs"] button[aria-selected="true"] p {{
    color: {p['btn_text']} !important;
  }}

  /* Mapa com moldura moderna */
  [data-testid="stDeckGlJsonChart"],
  [data-testid="stMap"] {{
    border-radius: 20px !important;
    overflow: hidden !important;
    border: {border_width} solid {p['border']} !important;
    box-shadow: {p['shadow_md']} !important;
  }}
  /* Cabeçalho da bolha da Onda e selo de sintonia */
  .onda-floating-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.4rem;
    margin-bottom: 0.14rem;
  }}

  .onda-mini-badge {{
    display: inline-block;
    background: {p['badge_bg']};
    color: {p['badge_text']};
    font-size: 0.72em;
    font-weight: 700;
    padding: 0.12rem 0.45rem;
    border-radius: 999px;
    white-space: nowrap;
  }}

  /* Faixa compacta de gamificação calma (HUD) */
  .syntony-hud {{
    background: {p['surface']};
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: {border_width} solid {p['border']};
    border-radius: 18px;
    padding: 0.72rem 1rem 0.78rem 1rem;
    margin: 0.65rem 0 0.35rem 0;
    box-shadow: {p['shadow_sm']};
  }}

  .syntony-hud-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.42rem;
  }}

  .syntony-hud-title {{
    display: flex;
    align-items: center;
    gap: 0.48rem;
    font-size: 0.92em;
    color: {p['text']};
  }}

  .hud-level-pill {{
    display: inline-block;
    background: linear-gradient(135deg, {p['accent_2']} 0%, {p['accent']} 100%);
    color: {p['btn_text']} !important;
    font-size: 0.76em;
    font-weight: 800;
    padding: 0.14rem 0.56rem;
    border-radius: 999px;
    letter-spacing: 0.01em;
  }}

  .hud-xp-text {{
    font-size: 0.8em;
    font-weight: 700;
    color: {p['muted']};
  }}

  .hud-badges {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.38rem;
    margin-top: 0.12rem;
  }}

  .hud-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.22rem;
    font-size: 0.76em;
    font-weight: 700;
    padding: 0.18rem 0.62rem;
    border-radius: 999px;
    transition: transform 0.16s ease, background-color 0.2s ease;
  }}

  .hud-badge-on {{
    background: {p['badge_bg']};
    color: {p['badge_text']} !important;
    border: 1px solid {p['accent']};
  }}

  .hud-badge-off {{
    background: {p['surface_soft']};
    color: {p['muted']} !important;
    border: 1px solid {p['border']};
    opacity: 0.78;
  }}

  .syntony-hud-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
  }}

  .hud-star {{
    color: {p['accent']};
    font-size: 1.05em;
  }}

  .hud-inline-track {{
    flex: 1 1 130px;
    margin-bottom: 0 !important;
    min-width: 110px;
  }}

  /* Cabeçalho editorial de seção e tags de intenção */
  .section-head {{
    font-size: 1.24rem;
    font-weight: 800;
    color: {p['text']};
    letter-spacing: -0.02em;
    margin: 0 0 0.15rem 0;
  }}

  .section-sub {{
    font-size: 0.88em;
    color: {p['muted']};
    margin: 0 0 0.9rem 0;
  }}

  .intent-tags {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin: 0.45rem 0 0.8rem 0;
  }}

  .intent-tag {{
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    background: {p['surface_soft']};
    color: {p['badge_text']};
    border: 1px solid {p['border']};
    border-radius: 999px;
    padding: 0.2rem 0.68rem;
    font-size: 0.78em;
    font-weight: 600;
  }}

  /* Medidor calmo de ambiguidade (sem vermelho agressivo) */
  .ambiguity-meter {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.85rem;
    background: {p['surface_soft']};
    border: {border_width} solid {p['border']};
    border-radius: 14px;
    padding: 0.6rem 0.88rem;
    margin: 0.6rem 0 0.9rem 0;
  }}

  .ambiguity-label {{
    font-size: 0.84em;
    color: {p['text']};
    white-space: nowrap;
  }}

  .ambiguity-track {{
    flex: 1 1 90px;
    max-width: 150px;
    height: 8px;
    border-radius: 999px;
    background: {p['surface_solid']};
    border: 1px solid {p['border']};
    overflow: hidden;
  }}

  .ambiguity-fill {{
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, {p['accent_2']} 0%, {p['accent']} 100%);
    transition: width 0.3s ease;
  }}

  /* Jornada de Sintonia (gamificação calma) */
  .syntony-card {{
    background: {p['surface_soft']};
    border: {border_width} solid {p['border']};
    border-radius: 16px;
    padding: 0.75rem 0.9rem;
    margin-bottom: 0.75rem;
  }}

  .syntony-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.42rem;
    font-size: 0.88em;
    font-weight: 700;
    color: {p['text']};
  }}

  .syntony-bar-track {{
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: {p['surface_solid']};
    border: 1px solid {p['border']};
    overflow: hidden;
    margin-bottom: 0.5rem;
  }}

  .syntony-bar-fill {{
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, {p['accent_2']} 0%, {p['accent']} 100%);
    transition: width 0.35s ease;
  }}

  .syntony-list {{
    display: flex;
    flex-direction: column;
    gap: 0.22rem;
    font-size: 0.82em;
    color: {p['muted']};
  }}

  .syntony-item-done {{
    color: {p['text']};
    font-weight: 600;
  }}

  /* Cartão visual de Combinados (prévia editorial) */
  .agreement-hero-card {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-top: 4px solid {p['accent']};
    border-radius: 20px;
    padding: 1.15rem 1.25rem;
    margin: 0.45rem 0 1rem 0;
    box-shadow: {p['shadow_md']};
  }}

  .agreement-hero-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 0.8rem;
  }}

  .agreement-hero-name {{
    font-size: 1.16em;
    font-weight: 800;
    color: {p['text']};
    letter-spacing: -0.02em;
  }}

  .agreement-hero-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 0.55rem 0.9rem;
  }}

  .agreement-hero-item {{
    background: {p['surface_soft']};
    border-radius: 13px;
    padding: 0.58rem 0.78rem;
    font-size: 0.88em;
    color: {p['text']};
  }}

  .agreement-hero-item span {{
    display: block;
    font-size: 0.82em;
    font-weight: 700;
    color: {p['muted']};
    margin-bottom: 0.12rem;
  }}

  /* Respiração guiada 4 / 4 / 4 no Modo Pausa */
  .breathing-ring-wrap {{
    display: flex;
    align-items: center;
    gap: 1.15rem;
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 20px;
    padding: 1.05rem 1.25rem;
    margin: 0.65rem 0 0.95rem 0;
    box-shadow: {p['shadow_sm']};
  }}

  .breathing-ring-outer {{
    width: 84px;
    height: 84px;
    flex: 0 0 auto;
    border-radius: 50%;
    background: radial-gradient(circle, {p['badge_bg']} 0%, {p['surface_soft']} 72%);
    border: 2px solid {p['accent']};
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 0 6px {p['accent_ring']};
  }}

  .breathing-ring-core {{
    font-weight: 800;
    font-size: 0.86em;
    color: {p['accent']};
    letter-spacing: 0.02em;
  }}

  .breathing-copy {{
    flex: 1 1 auto;
    min-width: 0;
  }}

  /* Barras de progresso e checkboxes com estética orgânica */
  [data-testid="stProgress"] > div > div > div {{
    background: linear-gradient(90deg, {p['accent_2']} 0%, {p['accent']} 100%) !important;
    border-radius: 999px !important;
  }}

  [data-testid="stCheckbox"] {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 14px;
    padding: 0.45rem 0.78rem;
    margin-bottom: 0.42rem;
    transition: border-color 0.16s ease, background-color 0.16s ease;
  }}

  [data-testid="stCheckbox"]:hover {{
    border-color: {p['accent']};
    background: {p['surface_hover']};
  }}

  {animation_css}
  @media (max-width: 768px) {{
    .block-container {{
      padding-top: 4rem !important;
      padding-bottom: 6.5rem !important;
      padding-left: 0.9rem !important;
      padding-right: 0.9rem !important;
    }}

    .onda-floating-dock {{
      right: 12px;
      bottom: 52px;
      max-width: 228px;
      gap: 0.42rem;
    }}

    .onda-floating-orb {{
      width: 54px;
      height: 54px;
    }}

    .onda-floating-bubble {{
      padding: 0.45rem 0.68rem;
      font-size: 0.86em;
    }}

    .onda-stage {{
      flex-direction: column;
      text-align: center;
      padding: 1rem;
      gap: 0.7rem;
    }}

    div[data-testid="stTabs"] button {{
      padding: 0.45rem 0.55rem !important;
      font-size: 0.86em !important;
    }}
  }}
</style>
""".strip()
