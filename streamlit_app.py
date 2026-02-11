import streamlit as st
import requests

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Kepler Data Explorer",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Theme state ──────────────────────────────────────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

dark = st.session_state.dark_mode

# ── Theme tokens ─────────────────────────────────────────────────────────────
if dark:
    T = {
        "bg":           "#0E1117",
        "card_bg":      "#161B28",
        "card_border":  "#232A3B",
        "text":         "#E8ECF1",
        "label":        "#8B95A5",
        "subtitle":     "#6B7B8D",
        "divider":      "#232A3B",
        "badge_bg":     "#232A3B",
        "badge_text":   "#8B95A5",
        "tag_bg":       "#1E3A5F",
        "tag_text":     "#7EB8E0",
        "toggle_bg":    "#232A3B",
        "toggle_text":  "#E8ECF1",
    }
else:
    T = {
        "bg":           "#FFFFFF",
        "card_bg":      "#F5F7FA",
        "card_border":  "#E2E6EC",
        "text":         "#1A1F2E",
        "label":        "#5F6B7A",
        "subtitle":     "#6B7B8D",
        "divider":      "#E2E6EC",
        "badge_bg":     "#E8ECF1",
        "badge_text":   "#5F6B7A",
        "tag_bg":       "#DCEEFB",
        "tag_text":     "#1A5A8A",
        "toggle_bg":    "#1A1F2E",
        "toggle_text":  "#E8ECF1",
    }

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
    /* Import professional font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global font */
    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    /* Override Streamlit background */
    .stApp {{
        background-color: {T["bg"]} !important;
    }}

    /* Tighten main container padding */
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1100px;
    }}

    /* Page title styling */
    h1 {{
        font-weight: 700 !important;
        letter-spacing: -0.5px !important;
        margin-bottom: 0.25rem !important;
        color: {T["text"]} !important;
    }}

    /* Section headers */
    h2, h3 {{
        font-weight: 600 !important;
        letter-spacing: -0.3px !important;
        color: {T["text"]} !important;
    }}

    /* General text color override */
    .stApp, .stApp p, .stApp span, .stApp label, .stApp li {{
        color: {T["text"]} !important;
    }}

    /* Metric card refinements */
    [data-testid="stMetric"] {{
        background-color: {T["card_bg"]};
        border: 1px solid {T["card_border"]};
        border-radius: 8px;
        padding: 14px 16px;
    }}
    [data-testid="stMetricLabel"] {{
        color: {T["label"]} !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    [data-testid="stMetricValue"] {{
        font-size: 1.15rem !important;
        font-weight: 600 !important;
        color: {T["text"]} !important;
    }}

    /* Expander styling */
    [data-testid="stExpander"] {{
        background-color: {T["card_bg"]};
        border: 1px solid {T["card_border"]};
        border-radius: 8px;
        margin-bottom: 8px;
    }}
    [data-testid="stExpander"] summary {{
        font-weight: 600;
        color: {T["text"]} !important;
    }}

    /* Divider */
    hr {{
        border-color: {T["divider"]} !important;
        margin: 1.5rem 0 !important;
    }}

    /* Info/warning boxes */
    [data-testid="stAlert"] {{
        border-radius: 8px;
    }}

    /* Hide Streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}

    /* Tag / badge style for features */
    .feature-tag {{
        display: inline-block;
        background-color: {T["tag_bg"]};
        color: {T["tag_text"]};
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 0.82rem;
        font-weight: 500;
        margin: 2px 4px 2px 0;
    }}

    /* Subtitle text */
    .subtitle {{
        color: {T["subtitle"]};
        font-size: 0.95rem;
        margin-top: -0.5rem;
        margin-bottom: 1.5rem;
    }}

    /* Catalog badge */
    .catalog-badge {{
        display: inline-block;
        background-color: {T["badge_bg"]};
        color: {T["badge_text"]};
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 0.78rem;
        font-weight: 500;
        letter-spacing: 0.3px;
    }}

    /* Theme toggle button */
    [data-testid="stBaseButton-secondary"] {{
        background-color: {T["toggle_bg"]} !important;
        color: {T["toggle_text"]} !important;
        border: 1px solid {T["card_border"]} !important;
    }}
    [data-testid="stBaseButton-secondary"] p {{
        color: {T["toggle_text"]} !important;
    }}
</style>
""", unsafe_allow_html=True)

# ── FastAPI backend URL ──────────────────────────────────────────────────────
API_URL = "http://localhost:8000"

# ── Header with theme toggle ────────────────────────────────────────────────
title_col, toggle_col = st.columns([5, 1])
with title_col:
    st.title("🔭 Kepler Data Explorer")
with toggle_col:
    st.markdown("<br>", unsafe_allow_html=True)
    toggle_label = "☀️ Light" if dark else "🌙 Dark"
    if st.button(toggle_label, use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

st.markdown('<p class="subtitle">Query NASA\'s Q1–Q17 DR25 Threshold Crossing Event catalog</p>', unsafe_allow_html=True)

# ── Search bar ───────────────────────────────────────────────────────────────
col_input, col_btn, col_spacer = st.columns([2, 1, 3])
with col_input:
    kepid = st.number_input(
        "Kepler ID (KepID)",
        min_value=1,
        step=1,
        help="Enter the numeric Kepler Input Catalog ID for a star system.",
    )
with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)  # vertical alignment nudge
    search_clicked = st.button("Search", type="primary", use_container_width=True)

st.divider()

# ── Main content ─────────────────────────────────────────────────────────────
if search_clicked:
    with st.spinner("Fetching data from NASA Exoplanet Archive…"):
        try:
            response = requests.get(f"{API_URL}/kepler/{kepid}", timeout=30)
            response.raise_for_status()
            st.session_state.kepler_data = response.json()
        except requests.exceptions.ConnectionError:
            st.error(
                "**Could not reach the API server.** "
                "Make sure the FastAPI backend is running: `uvicorn main:app --reload`"
            )
            st.session_state.kepler_data = None
        except requests.exceptions.Timeout:
            st.error("The request timed out. The NASA archive may be slow — try again shortly.")
            st.session_state.kepler_data = None
        except requests.exceptions.HTTPError as e:
            if response.status_code == 404:
                st.warning(f"No data found for KepID **{kepid}**. Double-check the ID and try again.")
            else:
                st.error(f"API error: {e}")
            st.session_state.kepler_data = None
        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
            st.session_state.kepler_data = None

# ── Render results from session state ────────────────────────────────────────
data = st.session_state.get("kepler_data")

if data:
    # ── Star System Header ───────────────────────────────────────────────
    header_col, badge_col = st.columns([3, 1])
    with header_col:
        st.header(data["star_system"])
    with badge_col:
        st.markdown(
            f'<div style="text-align:right; padding-top:1.2rem;">'
            f'<span class="catalog-badge">Q1–Q17 DR25 TCE</span></div>',
            unsafe_allow_html=True,
        )

    # ── Star Properties Grid (centered 2×2) ─────────────────────────────
    st.subheader("Star Properties")

    spacer_l, col_a, col_b, spacer_r = st.columns([1, 2, 2, 1])
    col_a.metric("Effective Temperature", data["star_temperature"])
    col_b.metric("Stellar Radius", data["star_size"])

    spacer_l2, col_c, col_d, spacer_r2 = st.columns([1, 2, 2, 1])
    col_c.metric("Candidate Planets", data["number_of_planets"])
    col_d.metric("Coordinates (RA / Dec)", data["ra_dec"])

    if data.get("star_mass") or data.get("star_age"):
        spacer_l3, col_e, col_f, spacer_r3 = st.columns([1, 2, 2, 1])
        if data.get("star_mass"):
            col_e.metric("Stellar Mass", data["star_mass"])
        if data.get("star_age"):
            col_f.metric("Stellar Age", data["star_age"])

    # ── System Note ──────────────────────────────────────────────────────
    if data.get("system_note"):
        st.warning(data["system_note"])

    st.divider()

    # ── AI Summary ───────────────────────────────────────────────────────
    if data.get("smart_summary"):
        st.subheader("AI Summary")
        st.markdown(data["smart_summary"])

    st.divider()

    # ── Potential Planets ────────────────────────────────────────────────
    st.subheader(f"Threshold Crossing Events ({data['number_of_planets']})")

    for planet in data["potential_planets"]:
        with st.expander(f"TCE #{planet['planet_number']}", expanded=False):
            # Metrics row 1
            p1, p2, p3 = st.columns(3)
            p1.metric("Orbital Period", planet["orbit"].replace("Circles its star every ", ""))
            p2.metric("Planet Radius", planet["size"].replace("About ", ""))
            p3.metric("Eq. Temperature", planet["temperature"].replace("Approximately ", ""))

            # Metrics row 2
            p4, p5, p6 = st.columns(3)
            p4.metric("Insolation Flux", planet["sunlight_received"].replace(" more than Earth gets", "× Earth"))
            p5.metric("Transit Duration", planet["transit_duration"])
            p6.metric("Transit Depth", planet["transit_depth"])

            # Detection quality
            q1, q2, _ = st.columns(3)
            q1.metric("Detection SNR", f"{planet['detection_snr']:.1f}")
            q2.metric("Impact Parameter", f"{planet['impact_parameter']:.3f}")

            # Feature tags
            if planet["interesting_features"]:
                st.markdown("**Notable Features**")
                tags_html = " ".join(
                    f'<span class="feature-tag">{feat}</span>'
                    for feat in planet["interesting_features"]
                )
                st.markdown(tags_html, unsafe_allow_html=True)

