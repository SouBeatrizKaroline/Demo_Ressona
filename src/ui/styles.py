"""Estilos CSS limpos, minimalistas, fluidos e acessíveis (WCAG AAA) para o Ressona.

Garante legibilidade alta em todos os widgets do Streamlit (inclusive no Modo
Noturno: inputs, selects, menus, popovers, expanders, código e botões), respiro
amplo no topo e mascote Onda flutuante e discreta.
"""

from __future__ import annotations

PALETTES = {
    "Modo Calmo": {
        "bg": "#F6F8F7",
        "surface": "#FFFFFF",
        "surface_soft": "#ECF3F0",
        "input_bg": "#FFFFFF",
        "code_bg": "#EFF5F3",
        "mascot_bg": "#F5F3FB",
        "text": "#1B2D2B",
        "muted": "#344C48",
        "accent": "#174E49",
        "accent_hover": "#1C4E49",
        "link": "#1D5B55",
        "border": "#D5E2DD",
        "badge_bg": "#E4F0EC",
        "badge_text": "#1A4A45",
        "btn_text": "#FFFFFF",
        "shadow": "rgba(27, 45, 43, 0.08)",
    },
    "Alto Contraste (WCAG AAA)": {
        "bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_soft": "#F0F6F5",
        "input_bg": "#FFFFFF",
        "code_bg": "#F4F7F6",
        "mascot_bg": "#F3F2FC",
        "text": "#091110",
        "muted": "#182624",
        "accent": "#004D40",
        "accent_hover": "#00332A",
        "link": "#004D40",
        "border": "#091110",
        "badge_bg": "#E0F2F1",
        "badge_text": "#00332A",
        "btn_text": "#FFFFFF",
        "shadow": "rgba(9, 17, 16, 0.16)",
    },
    "Modo Noturno": {
        "bg": "#111918",
        "surface": "#1A2624",
        "surface_soft": "#223330",
        "input_bg": "#1F2E2C",
        "code_bg": "#182321",
        "mascot_bg": "#212435",
        "text": "#F1F7F6",
        "muted": "#C4D6D2",
        "accent": "#76C7B9",
        "accent_hover": "#8ED6C9",
        "link": "#8ED6C9",
        "border": "#3A5450",
        "badge_bg": "#233B37",
        "badge_text": "#DCF5F0",
        "btn_text": "#0C1917",
        "shadow": "rgba(0, 0, 0, 0.45)",
    },
}


def build_custom_css(
    visual_mode: str = "Modo Calmo",
    large_font: bool = False,
    gentle_animations: bool = True,
) -> str:
    """Retorna bloco <style> minimalista, legível em todos os modos e responsivo."""
    p = PALETTES.get(visual_mode, PALETTES["Modo Calmo"])
    base_size = "18px" if large_font else "15.5px"
    border_width = "2px" if visual_mode == "Alto Contraste (WCAG AAA)" else "1px"

    if gentle_animations and visual_mode != "Alto Contraste (WCAG AAA)":
        animation_css = """
  @keyframes ondaFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-2px); }
  }
  @keyframes ondaBreathe {
    0%, 100% { transform: scale(1.0); }
    33% { transform: scale(1.035); }
    66% { transform: scale(1.08); }
  }
  @keyframes ondaStarGlow {
    0%, 100% { opacity: 0.72; }
    50% { opacity: 1.0; }
  }
  .onda-float {
    animation: ondaFloat 6s ease-in-out 1;
  }
  .onda-breathe {
    animation: ondaBreathe 12s ease-in-out infinite;
    transform-origin: center;
  }
  .onda-star-glow {
    animation: none;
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

  html, body, .stApp, [data-testid="stAppViewContainer"] {{
    background-color: {p['bg']} !important;
    color: {p['text']} !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    font-size: {base_size} !important;
    line-height: 1.58 !important;
    overflow-x: hidden !important;
  }}

  [data-testid="stHeader"] {{
    background-color: transparent !important;
  }}

  /* Respiro amplo no topo e no rodapé */
  .block-container {{
    max-width: 740px !important;
    padding-top: 4.5rem !important;
    padding-bottom: 7.5rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
  }}

  /* Legibilidade garantida em textos, rótulos, links e widgets no Modo Noturno */
  .stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown strong,
  label, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"],
  [data-testid="stRadio"] label, [data-testid="stRadio"] p,
  [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] p {{
    color: {p['text']} !important;
  }}

  [data-testid="stCaptionContainer"] p {{
    color: {p['muted']} !important;
  }}

  a {{
    color: {p['link']} !important;
    font-weight: 600;
  }}

  /* Inputs, textareas e selectboxes legíveis em todos os modos */
  input, textarea,
  [data-baseweb="input"],
  [data-baseweb="textarea"],
  [data-baseweb="base-input"],
  [data-baseweb="select"] > div {{
    background-color: {p['input_bg']} !important;
    color: {p['text']} !important;
    border-color: {p['border']} !important;
    border-radius: 10px !important;
  }}

  input::placeholder, textarea::placeholder {{
    color: {p['muted']} !important;
    opacity: 0.85 !important;
  }}

  [data-baseweb="select"] span,
  [data-baseweb="select"] div,
  [data-baseweb="select"] svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
  }}

  /* Menus dropdown e corpo do Popover */
  [data-baseweb="popover"],
  [data-baseweb="menu"],
  [role="listbox"],
  [role="option"],
  [data-testid="stPopoverBody"] {{
    background-color: {p['surface']} !important;
    color: {p['text']} !important;
    border-color: {p['border']} !important;
  }}

  [role="option"]:hover,
  [role="option"][aria-selected="true"] {{
    background-color: {p['surface_soft']} !important;
    color: {p['accent']} !important;
  }}

  /* Blocos de código (Cartão pronto / Resposta pronta) */
  [data-testid="stCode"],
  [data-testid="stCode"] pre,
  [data-testid="stCode"] code {{
    background-color: {p['code_bg']} !important;
    color: {p['text']} !important;
    border-radius: 12px !important;
  }}

  /* Expanders legíveis */
  div[data-testid="stExpander"] {{
    background-color: {p['surface']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 12px !important;
  }}

  div[data-testid="stExpander"] summary,
  div[data-testid="stExpander"] summary p,
  div[data-testid="stExpander"] summary svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
  }}

  /* Marca limpa no topo */
  .ressona-brand {{
    font-size: 1.6rem;
    font-weight: 700;
    color: {p['accent']} !important;
    letter-spacing: -0.025em;
    margin: 0;
    line-height: 1.15;
  }}

  .ressona-space-badge {{
    display: inline-block;
    font-size: 0.76em;
    color: {p['badge_text']} !important;
    background: {p['badge_bg']};
    border-radius: 999px;
    padding: 0.1rem 0.55rem;
    margin-top: 0.2rem;
    font-weight: 600;
  }}

  /* Mascote Onda flutuante e discreta no canto inferior direito */
  .onda-floating-dock {{
    position: fixed;
    right: 18px;
    bottom: 56px;
    z-index: 999;
    display: flex;
    align-items: flex-end;
    gap: 0.5rem;
    pointer-events: none;
    max-width: 265px;
  }}

  .onda-floating-bubble {{
    background: {p['mascot_bg']};
    border: {border_width} solid {p['border']};
    border-radius: 16px 16px 4px 16px;
    padding: 0.5rem 0.75rem;
    box-shadow: 0 6px 18px {p['shadow']};
  }}

  .onda-floating-title {{
    font-weight: 700;
    font-size: 0.8em;
    color: {p['accent']} !important;
    margin-bottom: 0.1rem;
  }}

  .onda-floating-msg {{
    font-size: 0.76em;
    color: {p['text']} !important;
    line-height: 1.35;
  }}

  .onda-floating-orb {{
    flex: 0 0 auto;
    width: 62px;
    height: 62px;
    border-radius: 50%;
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    box-shadow: 0 6px 16px {p['shadow']};
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .onda-stage {{
    display: flex;
    align-items: center;
    gap: 1.1rem;
    background: {p['mascot_bg']};
    border: {border_width} solid {p['border']};
    border-radius: 18px;
    padding: 1.1rem 1.25rem;
    margin: 0.75rem 0 1rem 0;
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
    padding: 0.15rem 0.6rem;
    font-size: 0.76em;
    font-weight: 700;
    margin-bottom: 0.3rem;
  }}

  .onda-title {{
    font-weight: 700;
    font-size: 1.02em;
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
    border-radius: 14px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.8rem;
  }}

  .ressona-pill {{
    display: inline-block;
    background: {p['badge_bg']};
    color: {p['badge_text']} !important;
    border-radius: 999px;
    padding: 0.16rem 0.6rem;
    font-size: 0.78em;
    font-weight: 600;
    margin-right: 0.3rem;
    margin-top: 0.35rem;
  }}

  .metric-box {{
    background: {p['surface']};
    border: {border_width} solid {p['border']};
    border-radius: 14px;
    padding: 0.85rem;
    text-align: center;
    margin-bottom: 0.6rem;
  }}

  .metric-value {{
    font-size: 1.38rem;
    font-weight: 700;
    color: {p['accent']} !important;
  }}

  .metric-label {{
    font-size: 0.82em;
    color: {p['muted']} !important;
  }}

  .pause-box {{
    background: {p['surface']};
    border: 2px solid {p['accent']};
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    margin-bottom: 1rem;
  }}

  /* Botões limpos, refinados e com contraste garantido */
  .stButton > button,
  .stDownloadButton > button {{
    background-color: {p['accent']} !important;
    color: {p['btn_text']} !important;
    border: {border_width} solid {p['accent']} !important;
    border-radius: 10px !important;
    min-height: 40px !important;
    padding: 0.35rem 0.8rem !important;
    font-weight: 600 !important;
    font-size: 0.92em !important;
    width: 100%;
    white-space: nowrap !important;
    transition: background-color 0.18s ease, border-color 0.18s ease;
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
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
  }}

  .stButton > button[kind="secondary"] * {{
    color: {p['text']} !important;
  }}

  .stButton > button[kind="secondary"]:hover {{
    background-color: {p['surface_soft']} !important;
    border-color: {p['accent']} !important;
  }}

  div[data-testid="stPopover"] > button {{
    background-color: {p['surface']} !important;
    color: {p['text']} !important;
    border: {border_width} solid {p['border']} !important;
    border-radius: 10px !important;
    min-height: 40px !important;
    padding: 0.35rem 0.75rem !important;
    font-weight: 600 !important;
    font-size: 0.92em !important;
    width: 100%;
    white-space: nowrap !important;
  }}

  div[data-testid="stPopover"] > button *,
  div[data-testid="stPopover"] > button svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
  }}

  /* Abas limpas e leves */
  div[data-testid="stTabs"] [role="tablist"] {{
    gap: 0.25rem;
    flex-wrap: wrap;
    margin-top: 0.5rem;
    margin-bottom: 1rem;
    border-bottom: 1px solid {p['border']};
    padding-bottom: 0.25rem;
  }}

  div[data-testid="stTabs"] button {{
    border-radius: 8px !important;
    padding: 0.45rem 0.85rem !important;
    min-height: 40px !important;
    font-weight: 600 !important;
    color: {p['muted']} !important;
    background: transparent !important;
  }}

  div[data-testid="stTabs"] button[aria-selected="true"] {{
    background-color: {p['surface_soft']} !important;
    color: {p['accent']} !important;
  }}
  {animation_css}
  @media (max-width: 768px) {{
    .block-container {{
      padding-top: 4rem !important;
      padding-bottom: 6.5rem !important;
      padding-left: 0.85rem !important;
      padding-right: 0.85rem !important;
    }}

    .onda-floating-dock {{
      right: 12px;
      bottom: 52px;
      max-width: 220px;
      gap: 0.4rem;
    }}

    .onda-floating-orb {{
      width: 52px;
      height: 52px;
    }}

    .onda-floating-bubble {{
      padding: 0.45rem 0.65rem;
      font-size: 0.86em;
    }}

    .onda-stage {{
      flex-direction: column;
      text-align: center;
      padding: 1rem;
      gap: 0.7rem;
    }}

    div[data-testid="stTabs"] button {{
      flex: 1 1 auto;
      padding: 0.45rem 0.6rem !important;
      font-size: 0.88em !important;
    }}
  }}
  .st-key-cabecalho [data-testid="stHorizontalBlock"]:first-of-type {{
    display: grid; grid-template-columns: minmax(0,1fr) repeat(3,minmax(40px,auto)) minmax(54px,auto);
    align-items: center; gap: clamp(2px,1vw,12px);
  }}
  .st-key-cabecalho [data-testid="stColumn"] {{ width: 100% !important; min-width: 0 !important; }}
  .st-key-cabecalho button {{ padding-inline: 4px !important; min-height: 44px !important; }}
  .st-key-cabecalho [data-testid="stPopover"] button svg {{ display:none; }}
  .ressona-space-badge {{ overflow-wrap:anywhere; }}
  .onda-floating-dock {{ position:relative !important; inset:auto; margin:2rem 0 0 auto; }}
  :focus-visible {{ outline:3px solid {p['link']} !important; outline-offset:2px; }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation:none !important; transition:none !important; }}
  }}
  .block-container {{ max-width: 900px !important; }}
  .st-key-cabecalho {{ border-bottom:1px solid {p['border']}; padding-bottom:1rem; }}
  .ressona-brand {{ font-family:Georgia,serif; font-weight:700; letter-spacing:-.055em; }}
  .st-key-navegacao [role="radiogroup"] {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); background:{p['surface_soft']}; padding:.35rem; border-radius:16px; gap:.3rem; }}
  .st-key-navegacao [role="radiogroup"] label {{ position:relative; margin:0; padding:.6rem .25rem; min-height:44px; justify-content:center; border-radius:12px; cursor:pointer; }}
  .st-key-navegacao [role="radiogroup"] label > div:first-child {{ position:absolute; opacity:0; }}
  .st-key-navegacao label:has(input:checked) {{ background:{p['surface']}; box-shadow:inset 0 -3px {p['accent']}; font-weight:700; }}
  .st-key-navegacao label:focus-within {{ outline:3px solid {p['link']}; }}
  .st-key-painel_ativo {{ background:{p['surface']}; border:1px solid {p['border']}; border-radius:22px; padding:clamp(1rem,3.5vw,2.25rem); }}
  .st-key-painel_ativo h3 {{ color:{p['text']}; font-family:Georgia,serif; font-weight:600; font-size:clamp(1.55rem,3vw,2rem); line-height:1.22; letter-spacing:-.035em; }}
  .st-key-painel_ativo button {{ min-height:44px !important; white-space:normal !important; }}
  .st-key-suporte_onda {{ position:fixed !important; z-index:90; right:max(16px,env(safe-area-inset-right)); bottom:max(16px,env(safe-area-inset-bottom)); width:max-content !important; }}
  .st-key-suporte_onda [data-testid="stPopover"] > button {{ border:2px solid {p['accent']} !important; background:{p['surface']} !important; box-shadow:0 4px 16px {p['shadow']}; border-radius:32px !important; padding:4px 14px 4px 5px !important; gap:6px; }}
  .st-key-suporte_onda [data-testid="stPopover"] > button::before {{ content:""; width:42px; height:42px; background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20viewBox%3D%270%200%2056%2056%27%3E%3Crect%20width%3D%2756%27%20height%3D%2756%27%20rx%3D%2718%27%20fill%3D%27%23d7eee4%27%2F%3E%3Cpath%20d%3D%27M7%2034q1-15%2013-14c9%203%2011-13%2019-11%201%207-5%2012%201%2014%208%201%2011%206%2010%2013-2%2012-38%2014-43-2Z%27%20fill%3D%27%2365b6a7%27%20stroke%3D%27%23204c47%27%20stroke-width%3D%272.2%27%2F%3E%3Cpath%20d%3D%27M19%2031q2%204%205%200m10%200q2%204%205%200m-14%206q3%203%206%200%27%20fill%3D%27none%27%20stroke%3D%27%23204c47%27%20stroke-width%3D%272.5%27%20stroke-linecap%3D%27round%27%2F%3E%3C%2Fsvg%3E") center/contain no-repeat; }}
  .st-key-suporte_onda button svg {{ display:none; }}
  @media(max-width:1150px) {{
    [data-testid="stMain"]:has(.st-key-suporte_onda) {{ height:calc(100dvh - 78px - env(safe-area-inset-bottom)); overflow-y:auto; }}
    .st-key-suporte_onda {{ bottom:calc(10px + env(safe-area-inset-bottom)); }}
  }}
  @media(max-width:540px) {{
    .st-key-navegacao [role="radiogroup"] {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
    .st-key-painel_ativo {{ padding:1rem; border-radius:16px; }}
  }}
</style>
""".strip()
