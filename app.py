import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import __version__  # noqa: E402
from src.i18n import LANGUAGES, t  # noqa: E402


def _wordmark(text_color: str) -> str:
    """Logo de la barre latérale : graphique à barres + nom de l'app."""
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="152" height="32" viewBox="0 0 152 32">
  <rect x="0" y="2" width="28" height="28" rx="9" fill="#4F46E5"/>
  <rect x="7" y="17" width="3.6" height="7" rx="1.8" fill="#FFFFFF"/>
  <rect x="12.2" y="12" width="3.6" height="12" rx="1.8" fill="#FFFFFF"/>
  <rect x="17.4" y="7" width="3.6" height="17" rx="1.8" fill="#FFFFFF"/>
  <text x="36" y="22.5" font-family="system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
        font-size="18" font-weight="600" letter-spacing="-0.3" fill="{text_color}">Demografia</text>
</svg>
"""


def _is_dark() -> bool:
    """Apparence active ; faux hors d'une exécution Streamlit (tests)."""
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False

if "lang_choice" in st.session_state:
    st.session_state.lang = LANGUAGES[st.session_state["lang_choice"]]

# les widgets des pages portent un suffixe de langue ; on purge celui de
# l'autre langue pour qu'un retour en arrière reparte de la sélection en cours
other_lang = "en" if st.session_state.get("lang", "fr") == "fr" else "fr"
st.session_state.pop(f"country_iso_{other_lang}", None)
st.session_state.pop(f"map_metric_{other_lang}", None)
st.session_state.pop(f"compare_iso_{other_lang}", None)
st.session_state.pop(f"compare_metric_{other_lang}", None)

st.set_page_config(
    page_title=t("page_title"),
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Seule personnalisation CSS restante : la largeur de lecture du contenu.
# Couleurs, polices et espacements viennent de .streamlit/config.toml.
st.html(
    """
    <style>
    .block-container { max-width: 1160px; }
    </style>
    """
)

st.logo(
    _wordmark("#F2F3F8") if _is_dark() else _wordmark("#26292F"),
    size="large",
    icon_image=":material/analytics:",
)

with st.sidebar:
    st.caption(t("baseline"))
    current_lang = st.session_state.get("lang", "fr")
    choice = st.segmented_control(
        "Langue / Language",
        list(LANGUAGES),
        default=next(
            name for name, code in LANGUAGES.items() if code == current_lang
        ),
        key="lang_choice",
        required=True,
        width="stretch",
        label_visibility="collapsed",
    )
    if choice:
        st.session_state.lang = LANGUAGES[choice]

st.navigation(
    [
        st.Page(
            "views/home.py",
            title=t("nav_home"),
            icon=":material/public:",
            help=t("nav_home_help"),
            default=True,
        ),
        st.Page(
            "views/world_map.py",
            title=t("nav_map"),
            icon=":material/map:",
            help=t("nav_map_help"),
        ),
        st.Page(
            "views/country.py",
            title=t("nav_country"),
            icon=":material/insights:",
            help=t("nav_country_help"),
        ),
        st.Page(
            "views/compare.py",
            title=t("nav_compare"),
            icon=":material/compare_arrows:",
            help=t("nav_compare_help"),
        ),
    ]
).run()

with st.sidebar:
    st.space("small")
    with st.container(horizontal=True):
        st.link_button(
            "GitHub",
            "https://github.com/maxin-dac",
            icon=":material/code:",
        )
        st.link_button(
            "LinkedIn",
            "https://www.linkedin.com/in/maximendacleu",
            icon=":material/badge:",
        )
    st.caption(t("footer", version=__version__))
