"""Who Locks the Door? Digital Safety Gap Explorer.

An interactive companion to the working paper "Who Locks the Door? Education Gaps in Mobile Phone
Protection across 74 Economies" by Prajwal Chand. It reads only aggregated results built from the
World Bank Global Findex 2025 microdata (see scripts/build_app_data.py); no microdata is included.

Run locally:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"

NAVY = "#1F4E79"
RED = "#E5484D"
ORANGE = "#E8913A"
SLATE = "#8DA2C0"
GREY = "#9AA4B1"
INK = "#1B2433"
MUTED = "#5B6576"
SMALL_N = 50

OUTCOMES = {
    "protection": "Phone is locked",
    "pin_change": "Can change PIN without help",
    "exposure": "Targeted by a scam",
    "victim": "Sent money (if targeted)",
}
EDUC = {1: "Primary or less", 2: "Secondary", 3: "Tertiary"}
EDUC_SHORT = {1: "Primary", 2: "Secondary", 3: "Tertiary"}
EDUC_COLOR = {1: ORANGE, 2: SLATE, 3: NAVY}

PAGES = [
    "100 doors",
    "Guess first",
    "Country explorer",
    "World map",
    "Rankings",
    "Access or skills?",
    "Internet and the gap",
    "The scam paradox",
    "About & cite",
]

st.set_page_config(page_title="Who Locks the Door? Digital Safety Gap Explorer", page_icon="🔒", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2.2rem; max-width: 1180px;}
    h1, h2, h3 {color: #1B2433; letter-spacing: -0.01em;}
    .lead {color: #5B6576; font-size: 1.02rem; margin-top: -0.6rem; margin-bottom: 1.2rem;}
    .card {background: #F7F8FA; border: 1px solid #E6E9EE; border-radius: 14px; padding: 16px 18px;}
    .card h4 {margin: 0 0 2px 0; font-size: 0.98rem; color: #1B2433;}
    .big {font-size: 2.3rem; font-weight: 700; line-height: 1.1; color: #1F4E79;}
    .big small {font-size: 0.95rem; font-weight: 400; color: #5B6576;}
    .doors {display: grid; grid-template-columns: repeat(10, 1fr); gap: 6px; max-width: 300px; margin-top: 10px;}
    .door {aspect-ratio: 2 / 3; border-radius: 3px; background: #EEF1F5; border: 1px solid #DCE1E8;
           display: flex; align-items: center; justify-content: center;}
    .door.locked {background: #1F4E79; border-color: #1F4E79;}
    .door svg {width: 55%; height: 55%;}
    .note {color: #8A5A00; font-size: 0.85rem;}
    .pill {display: inline-block; background: #1B2433; color: #fff; border-radius: 999px; padding: 4px 12px;
           font-size: 0.85rem; margin-right: 6px;}
    .reveal {font-size: 1.15rem; margin: 0.6rem 0 0.4rem 0;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- data
@st.cache_data
def load():
    rates = pd.read_csv(DATA / "economy_rates.csv")
    overall = pd.read_csv(DATA / "overall_rates.csv")
    profile = pd.read_csv(DATA / "economy_profile.csv")
    ames = pd.read_csv(DATA / "ames.csv")
    slopes = pd.read_csv(DATA / "economy_slopes.csv")
    lines = pd.read_csv(DATA / "twostep_lines.csv")
    robust = pd.read_csv(DATA / "robustness.csv")
    for df in (rates, profile, slopes):
        df["region_short"] = df["region"].str.replace(r" \(excluding high income\)", "", regex=True)
    return rates, overall, profile, ames, slopes, lines, robust


rates, overall, profile, ames, slopes, lines, robust = load()
ECONOMIES = sorted(profile["economy"].unique())


def rate(economy, outcome, educ):
    """Weighted rate (%) and number of respondents for one economy, outcome and education level."""
    r = rates[(rates.economy == economy) & (rates.outcome == outcome) & (rates.educ == educ)]
    if r.empty or pd.isna(r["rate"].iloc[0]):
        return None, 0
    return float(r["rate"].iloc[0]), int(r["n"].iloc[0])


def all_rate(outcome, educ):
    r = overall[(overall.outcome == outcome) & (overall.educ == educ)]
    return float(r["rate"].iloc[0])


def base_layout(fig, height=320, **kw):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=36, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=13, color=INK),
        hoverlabel=dict(bgcolor="white"),
        **kw,
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#EDF0F4", zeroline=False)
    return fig


def show(fig):
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


LOCK_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2" fill="white"/>'
            '<path d="M8 11V8a4 4 0 0 1 8 0v3" stroke="white" stroke-width="2.2" fill="none"/></svg>')


def doors_html(n_locked, label, n_people):
    n_locked = int(round(n_locked))
    cells = "".join(f'<div class="door locked">{LOCK_SVG}</div>' if i < n_locked else '<div class="door"></div>'
                    for i in range(100))
    warn = f'<div class="note">* based on only {n_people} people: treat with care</div>' if n_people < SMALL_N else ""
    return (f'<div class="card"><h4>{label}</h4><div class="big">{n_locked} <small>of 100 lock their phone</small></div>'
            f'<div class="doors" role="img" aria-label="{n_locked} of 100 doors locked">{cells}</div>{warn}</div>')


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown("### Who Locks the Door?\n<span style='color:#5B6576'>Digital Safety Gap Explorer</span>",
                unsafe_allow_html=True)
    page = st.radio("Go to", PAGES, label_visibility="collapsed")
    st.divider()
    default = ECONOMIES.index("Nepal") if "Nepal" in ECONOMIES else 0
    economy = st.selectbox("Your economy", ECONOMIES, index=default,
                           help="Used on every page that looks at one economy.")
    st.caption("Data: World Bank Global Findex 2025 · 74 economies · aggregated results only")


# ---------------------------------------------------------------- pages
def page_doors():
    st.title(f"100 adults in {economy}")
    st.markdown("<p class='lead'>Each door is one adult who owns a mobile phone. A <b style='color:#1F4E79'>locked "
                "door</b> means they use a PIN, password or fingerprint lock.</p>", unsafe_allow_html=True)
    compare = st.segmented_control("Compare with", ["Tertiary", "Secondary"], default="Tertiary") or "Tertiary"
    other = 3 if compare == "Tertiary" else 2
    low, n_low = rate(economy, "protection", 1)
    high, n_high = rate(economy, "protection", other)
    c1, c2 = st.columns(2)
    with c1:
        if low is None:
            st.info("No respondents with primary education or less in this economy.")
        else:
            st.markdown(doors_html(low, "Primary education or less", n_low), unsafe_allow_html=True)
    with c2:
        if high is None:
            st.info(f"No respondents with {compare.lower()} education in this economy.")
        else:
            st.markdown(doors_html(high, f"{compare} education", n_high), unsafe_allow_html=True)
    if low is not None and high is not None:
        st.markdown(f"<p class='reveal'>In {economy}, <b>{round(high) - round(low)} more people in every 100</b> lock "
                    f"their phone when they have {compare.lower()} education. Across all 74 economies the gap between "
                    f"primary and tertiary is {all_rate('protection', 3) - all_rate('protection', 1):.0f} points.</p>",
                    unsafe_allow_html=True)


def page_guess():
    st.title("Guess first")
    st.markdown(f"<p class='lead'>Out of 100 adults in {economy} with primary education or less, how many do you "
                "think lock their phone?</p>", unsafe_allow_html=True)
    key = f"revealed_{economy}"
    guess = st.slider("Your guess", 0, 100, 50, key=f"guess_{economy}")
    if st.button("Reveal the answer", type="primary"):
        st.session_state[key] = True
    if st.session_state.get(key):
        actual, n = rate(economy, "protection", 1)
        if actual is None:
            st.info("This economy has no respondents with primary education or less.")
            return
        diff = guess - round(actual)
        verdict = ("Spot on!" if abs(diff) <= 3 else
                   f"You guessed {abs(diff)} too {'high' if diff > 0 else 'low'}.")
        st.markdown(f"<p class='reveal'><b>{round(actual)} of 100</b> lock their phone. {verdict}</p>",
                    unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=["Your guess", "Actual"], y=[guess, actual], marker_color=[GREY, NAVY],
                             text=[f"{guess}", f"{actual:.0f}"], textposition="outside", width=0.5))
        base_layout(fig, height=300, showlegend=False)
        fig.update_yaxes(range=[0, 110], title="People out of 100")
        c1, c2 = st.columns([1, 1])
        with c1:
            show(fig)
        with c2:
            st.markdown(doors_html(actual, "Primary education or less", n), unsafe_allow_html=True)
        high, _ = rate(economy, "protection", 3)
        if high is not None:
            st.caption(f"For comparison: {high:.0f} of 100 adults with tertiary education in {economy} lock their phone.")


def page_explorer():
    st.title("Country explorer")
    st.markdown(f"<p class='lead'>The red line is {economy}; the grey dashed line is all 74 economies together. "
                "Change the economy in the sidebar.</p>", unsafe_allow_html=True)
    p = profile[profile.economy == economy].iloc[0]
    m = st.columns(4)
    m[0].metric("Phone owners surveyed", f"{int(p['n']):,}")
    m[1].metric("Use the internet", f"{p['internet_use_share']:.0f}%")
    m[2].metric("Have an account", f"{p['account_share']:.0f}%")
    m[3].metric("Own a smartphone", f"{p['smartphone_share']:.0f}%")
    cols = st.columns(3)
    small = False
    for col, out in zip(cols, ["protection", "pin_change", "exposure"]):
        xs = [EDUC_SHORT[e] for e in (1, 2, 3)]
        vals, ns = zip(*[rate(economy, out, e) for e in (1, 2, 3)])
        labels = [("" if v is None else f"{v:.1f}" + ("*" if n < SMALL_N else "")) for v, n in zip(vals, ns)]
        small = small or any(n < SMALL_N for v, n in zip(vals, ns) if v is not None)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=xs, y=[all_rate(out, e) for e in (1, 2, 3)], name="All 74 economies",
                                 mode="lines", line=dict(color=GREY, dash="dash", width=2)))
        fig.add_trace(go.Scatter(x=xs, y=list(vals), name=economy, mode="lines+markers+text", text=labels,
                                 textposition="top center", line=dict(color=RED, width=3),
                                 marker=dict(size=9), textfont=dict(color=RED)))
        base_layout(fig, height=300, title=dict(text=OUTCOMES[out] + " (%)", font=dict(size=14)), showlegend=False)
        fig.update_yaxes(range=[0, 108], ticksuffix="%")
        with col:
            show(fig)
    legend = (f"<span style='color:{RED}'>━ {economy}</span> &nbsp; <span style='color:{GREY}'>┅ All 74 economies"
              "</span>")
    if small:
        legend += " &nbsp; <span class='note'>* fewer than 50 people: treat with care</span>"
    st.markdown(legend, unsafe_allow_html=True)
    with st.expander("See the numbers"):
        t = rates[(rates.economy == economy) & (rates.outcome.isin(OUTCOMES))].copy()
        t["Outcome"] = t["outcome"].map(OUTCOMES)
        t["Education"] = t["educ"].map({**EDUC, 0: "All"})
        t = t[["Outcome", "Education", "rate", "n"]].rename(columns={"rate": "Rate (%)", "n": "People"})
        st.dataframe(t, hide_index=True, use_container_width=True)
        st.download_button("Download as CSV", t.to_csv(index=False).encode(), f"{economy}_digital_safety.csv",
                           "text/csv")


MAP_METRICS = {
    "Phone is locked: all phone owners (%)": ("rate", "protection", 0),
    "Phone is locked: primary education or less (%)": ("rate", "protection", 1),
    "Locking gap: secondary or more vs primary (points)": ("gap", None, None),
    "Can change PIN without help (%)": ("rate", "pin_change", 0),
    "Targeted by a scam (%)": ("rate", "exposure", 0),
    "Use the internet (%)": ("profile", "internet_use_share", None),
}


def page_map():
    st.title("World map")
    st.markdown("<p class='lead'>Where are phones protected, and where is the education gap widest? Hover over a "
                "country for its numbers.</p>", unsafe_allow_html=True)
    choice = st.selectbox("Show", list(MAP_METRICS))
    kind, var, educ = MAP_METRICS[choice]
    if kind == "rate":
        d = rates[(rates.outcome == var) & (rates.educ == educ)][["economy", "iso3", "rate", "n"]].rename(
            columns={"rate": "value"})
    elif kind == "gap":
        d = profile.assign(value=profile.lock_secondary_plus - profile.lock_primary)[["economy", "iso3", "value", "n"]]
    else:
        d = profile[["economy", "iso3", var, "n"]].rename(columns={var: "value"})
    d = d.dropna(subset=["value"])
    scale = "Reds" if kind == "gap" else ([[0, "#F3D9C4"], [0.5, "#7FA7CF"], [1, NAVY]])
    fig = go.Figure(go.Choropleth(
        locations=d["iso3"], z=d["value"], locationmode="ISO-3", text=d["economy"],
        colorscale=scale, marker_line_color="white", marker_line_width=0.5,
        colorbar=dict(title="", thickness=12, len=0.7, ticksuffix="" if kind == "gap" else "%"),
        hovertemplate="<b>%{text}</b><br>%{z:.1f}<extra></extra>"))
    sel = d[d.economy == economy]
    if not sel.empty:
        fig.add_trace(go.Choropleth(locations=sel["iso3"], z=[1], locationmode="ISO-3", showscale=False,
                                    colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                                    marker_line_color=RED, marker_line_width=2.5, hoverinfo="skip"))
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth", showland=True,
                    landcolor="#F1F3F6", showcountries=True, countrycolor="#FFFFFF", lataxis_range=[-58, 85])
    base_layout(fig, height=520)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    show(fig)
    st.caption(f"Outlined in red: {economy}. Grey countries are not among the 74 economies with digital-safety data.")
    top = d.sort_values("value", ascending=False)
    c1, c2 = st.columns(2)
    c1.markdown("**Highest**  \n" + "  \n".join(f"{r.economy}: {r.value:.1f}" for r in top.head(5).itertuples()))
    c2.markdown("**Lowest**  \n" + "  \n".join(f"{r.economy}: {r.value:.1f}" for r in top.tail(5)[::-1].itertuples()))


def page_rankings():
    st.title("Rankings: the locking gap in every economy")
    st.markdown("<p class='lead'>Each row is one economy: the orange dot is phone owners with primary education or "
                "less, the blue dot those with secondary or more. The longer the line, the wider the gap.</p>",
                unsafe_allow_html=True)
    regions = ["All regions"] + sorted(profile.region_short.unique())
    c1, c2 = st.columns([2, 1])
    region = c1.selectbox("Region", regions)
    order = c2.radio("Sort by", ["Gap", "Lock rate"], horizontal=True)
    d = profile.dropna(subset=["lock_primary", "lock_secondary_plus"]).copy()
    if region != "All regions":
        d = d[d.region_short == region]
    d["gap"] = d.lock_secondary_plus - d.lock_primary
    d = d.sort_values("gap" if order == "Gap" else "lock_secondary_plus")
    ys = d["economy"].tolist()
    lx, ly = [], []
    for r in d.itertuples():
        lx += [r.lock_primary, r.lock_secondary_plus, None]
        ly += [r.economy, r.economy, None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=lx, y=ly, mode="lines", line=dict(color="#CBD2DC", width=3), hoverinfo="skip",
                             showlegend=False))
    fig.add_trace(go.Scatter(x=d.lock_primary, y=ys, mode="markers", name="Primary or less",
                             marker=dict(color=ORANGE, size=10), customdata=d.n_primary,
                             hovertemplate="%{y}: %{x:.1f}% (n=%{customdata})<extra>Primary or less</extra>"))
    fig.add_trace(go.Scatter(x=d.lock_secondary_plus, y=ys, mode="markers", name="Secondary or more",
                             marker=dict(color=NAVY, size=10), customdata=d.n_secondary_plus,
                             hovertemplate="%{y}: %{x:.1f}% (n=%{customdata})<extra>Secondary or more</extra>"))
    base_layout(fig, height=max(360, 24 * len(d) + 80),
                legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"))
    fig.update_xaxes(range=[0, 102], ticksuffix="%", title="Share of phone owners who lock their phone",
                     showgrid=True, gridcolor="#EDF0F4", side="top")
    fig.update_yaxes(showgrid=False, tickfont=dict(size=12))
    if economy in ys:
        r = d[d.economy == economy].iloc[0]
        fig.add_shape(type="rect", x0=0, x1=102, y0=ys.index(economy) - 0.5, y1=ys.index(economy) + 0.5,
                      fillcolor="rgba(229,72,77,0.10)", line_width=0, layer="below")
        rank = d.sort_values("gap", ascending=False).economy.tolist().index(economy) + 1
        st.markdown(f"<span class='pill'>{economy}</span> gap of <b>{r.gap:.1f} points</b>, the {ordinal(rank)} "
                    f"widest of {len(d)} {'economies' if region == 'All regions' else 'in ' + region}.",
                    unsafe_allow_html=True)
    show(fig)
    st.caption("Raw weighted rates, not adjusted for income, age or other controls. The paper's adjusted ranking "
               "(education slopes) is on the page 'Internet and the gap'.")


def ordinal(n):
    return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def page_access():
    st.title("Access or skills?")
    st.markdown("<p class='lead'>How much more likely are adults with tertiary education to protect their phone "
                "than adults with primary education, within the same economy? Switch on the comparison to see "
                "what happens when people have the same internet use, account and smartphone.</p>",
                unsafe_allow_html=True)
    same = st.toggle("Compare people with the same internet use, account and smartphone")
    model = "M2" if same else "M1"
    rows = []
    for out in ["protection", "pin_change", "exposure"]:
        a1 = ames[(ames.outcome == out) & (ames.model == "M1") & (ames.education == "tertiary")].iloc[0]
        a = ames[(ames.outcome == out) & (ames.model == model) & (ames.education == "tertiary")].iloc[0]
        rows.append(dict(out=OUTCOMES[out], m1=100 * a1.ame, v=100 * a.ame, lo=100 * a.lo, hi=100 * a.hi,
                         share=100 * (1 - a.ame / a1.ame)))
    d = pd.DataFrame(rows)[::-1]
    fig = go.Figure()
    if same:
        fig.add_trace(go.Bar(y=d.out, x=d.m1, orientation="h", marker_color="rgba(31,78,121,0.15)",
                             name="Before (all people)", hoverinfo="skip"))
    fig.add_trace(go.Bar(y=d.out, x=d.v, orientation="h", marker_color=NAVY, name="Gap",
                         error_x=dict(type="data", symmetric=False, array=d.hi - d.v, arrayminus=d.v - d.lo,
                                      color=INK, thickness=1.2, width=4),
                         text=[f"{v:.1f}" for v in d.v], textposition="inside", insidetextanchor="start",
                         textfont=dict(color="white", size=15)))
    base_layout(fig, height=300, barmode="overlay", showlegend=False)
    fig.update_xaxes(range=[0, 32], title="Education gap, tertiary vs primary (percentage points)")
    show(fig)
    if same:
        c = st.columns(3)
        for col, r in zip(c, rows):
            col.metric(r["out"], f"{r['share']:.0f}% explained by access", f"{r['m1']:.1f} → {r['v']:.1f} points",
                       delta_color="off")
        st.success("Access explains about half of the locking gap but only 15% of the gap in changing one's own "
                   "PIN. The second gap is about skills and confidence, not about having a phone or the internet.")
    else:
        st.caption("Gaps are average marginal effects from survey-weighted logit models with economy fixed effects "
                   "and controls for gender, age, income, work status and rural residence; bars show 95% "
                   "confidence intervals (standard errors clustered by economy).")
    with st.expander("Is this result robust? Eight alternative ways of estimating the gap"):
        out = st.radio("Outcome", ["protection", "pin_change", "exposure"], format_func=OUTCOMES.get,
                       horizontal=True)
        r = robust[::-1]
        fig = go.Figure(go.Scatter(x=r[out], y=r["check"], mode="markers",
                                   marker=dict(color=[RED if c == "Baseline" else NAVY for c in r["check"]], size=11),
                                   error_x=dict(type="data", array=1.96 * r[f"{out}_se"], color=GREY, width=0)))
        base_layout(fig, height=360)
        fig.update_xaxes(title="Tertiary vs primary gap (points)", range=[0, max(r[out] + 2.5 * r[f"{out}_se"]) + 2],
                         showgrid=True, gridcolor="#EDF0F4")
        show(fig)


def page_internet():
    st.title("Internet and the gap")
    st.markdown("<p class='lead'>Each dot is one economy. Higher dots mean education matters more for staying safe. "
                "The line shows the paper's two-step estimate: where more adults use the internet, the education "
                "gap is smaller.</p>", unsafe_allow_html=True)
    out = st.radio("Outcome", ["protection", "pin_change", "exposure"], format_func=OUTCOMES.get, horizontal=True)
    s = slopes[slopes.outcome == out].dropna(subset=["slope", "internet_share"]).copy()
    ln = lines[lines.outcome == out].iloc[0]
    s["x"] = 100 * s.internet_share
    xs = [s.x.min(), s.x.max()]
    ys = [ln.intercept + ln.per10pp * (x - ln.mean_internet_share) / 10 for x in xs]
    hl = s[s.economy == economy]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=s.x, y=s.slope, mode="markers", text=s.economy, name="Economies",
                             marker=dict(size=(1 / s.se).clip(upper=12) + 4, color=SLATE, opacity=0.8,
                                         line=dict(color="white", width=1)),
                             hovertemplate="<b>%{text}</b><br>Internet use %{x:.0f}%<br>Slope %{y:.2f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=INK, width=2.5), name="Two-step fit",
                             hoverinfo="skip"))
    if not hl.empty:
        fig.add_trace(go.Scatter(x=hl.x, y=hl.slope, mode="markers+text", text=hl.economy, textposition="top center",
                                 marker=dict(size=16, color=RED, line=dict(color="white", width=2)),
                                 textfont=dict(color=RED, size=14), hoverinfo="skip", name=economy))
    base_layout(fig, height=460, showlegend=False)
    fig.update_xaxes(title="Adults who use the internet (%)", ticksuffix="%", showgrid=True, gridcolor="#EDF0F4")
    fig.update_yaxes(title="Education slope (log-odds per education level)")
    show(fig)
    c = st.columns(3)
    c[0].metric("Economies", int(ln.economies))
    c[1].metric("Change per +10 points of internet use", f"{ln.per10pp:+.3f}")
    c[2].metric("Variation between economies (I²)", f"{100 * ln.i2:.0f}%")
    if not hl.empty:
        rank = s.sort_values("slope", ascending=False).economy.tolist().index(economy) + 1
        st.markdown(f"<span class='pill'>{economy}</span> has the {ordinal(rank)} steepest education slope of "
                    f"{len(s)} economies for this outcome.", unsafe_allow_html=True)
    elif economy:
        st.caption(f"{economy} is not in this analysis (too few respondents in one of the outcome categories).")
    st.caption("Slopes come from a weighted logit within each economy (education scored 0, 1, 2; same controls as "
               "the main model). Dot size reflects precision. Stage two is a random-effects meta-regression.")


def page_scam():
    st.title("The scam paradox")
    st.markdown("<p class='lead'>Educated phone owners are <b>more</b> likely to be targeted by scams, but they are "
                "not more likely to lose money once targeted.</p>", unsafe_allow_html=True)
    scope = st.radio("Show", ["All 74 economies", economy], horizontal=True)
    fig = go.Figure()
    note = False
    for e in (1, 2, 3):
        if scope == "All 74 economies":
            vals = [all_rate("exposure", e), all_rate("victim", e)]
            ns = [99999, 99999]
        else:
            (v1, n1), (v2, n2) = rate(economy, "exposure", e), rate(economy, "victim", e)
            vals, ns = [v1, v2], [n1, n2]
        note = note or any(n < SMALL_N for n in ns)
        fig.add_trace(go.Bar(x=["Targeted by a scam", "Sent money (if targeted)"], y=vals, name=EDUC[e],
                             marker_color=EDUC_COLOR[e],
                             text=["" if v is None else f"{v:.1f}" + ("*" if n < SMALL_N else "")
                                   for v, n in zip(vals, ns)],
                             textposition="outside"))
    base_layout(fig, height=380, barmode="group", legend=dict(orientation="h", y=1.08, x=0))
    fig.update_yaxes(ticksuffix="%", title="Share of phone owners (%)")
    show(fig)
    if note:
        st.markdown("<span class='note'>* fewer than 50 people: treat with care</span>", unsafe_allow_html=True)
    c = st.columns(2)
    a = ames[(ames.model == "M1") & (ames.education == "tertiary")].set_index("outcome")
    c[0].metric("Tertiary vs primary: targeted", f"+{100 * a.loc['exposure', 'ame']:.1f} points", "p < 0.001",
                delta_color="off")
    c[1].metric("Tertiary vs primary: sent money", f"{100 * a.loc['victim', 'ame']:.1f} points",
                "not statistically significant", delta_color="off")
    st.markdown("One reading: educated adults are more visible online and transact more, so scammers reach them more "
                "often, but they are better at recognising a scam when it arrives. Exposure and vulnerability are "
                "different problems.")


def page_about():
    st.title("About & cite")
    st.markdown("""
This app accompanies the working paper **"Who Locks the Door? Education Gaps in Mobile Phone Protection across
74 Economies"** by **Prajwal Chand** (work in progress, 2026).

**Data.** World Bank (2025), *The Global Findex Database 2025*, ref. WLD_2024_FINDEX_v02_M,
doi:[10.48529/bk9n-8r43](https://doi.org/10.48529/bk9n-8r43). Nationally representative surveys of adults
in 2024; 74 low- and middle-income economies with complete digital-safety questions.

**What the app shows.** Only aggregated, survey-weighted results: rates by economy and education, model
estimates and economy slopes. The individual microdata are not included; anyone can download them free of
charge from the [World Bank Microdata Library](https://microdata.worldbank.org/catalog/7860).

**Measures.**
- *Phone is locked*: the phone has a PIN, password or fingerprint lock (phone owners, 62,745 people).
- *Can change PIN without help*: asked of lock users (38,085 people), a measure of digital self-efficacy.
- *Targeted by a scam* and *Sent money*: unsolicited requests for money or personal details, and whether the
  person sent money.

**Method in one paragraph.** Survey-weighted logistic regressions with economy fixed effects and controls for
gender, age, income, work status and rural residence, estimated with a Newton–Raphson routine written in Python
and checked against statsmodels. Gaps are average marginal effects with standard errors clustered by economy.
Model 2 adds internet use, account ownership and smartphone ownership. A two-step analysis estimates the
education slope in each economy and relates it to internet use with a random-effects meta-regression.

**Limits.** The data are cross-sectional, so the gaps are associations, not causal effects; the answers are
self-reported; numbers based on fewer than 50 people are marked with an asterisk.
""")
    st.markdown("**Cite this app**")
    st.code("Chand, P. (2026). Who Locks the Door? Digital Safety Gap Explorer [Interactive web app]. "
            "Data: World Bank Global Findex Database 2025.", language=None)
    st.download_button("Download all aggregated data (CSV)", rates.to_csv(index=False).encode(),
                       "findex2025_digital_safety_rates.csv", "text/csv")


{
    "100 doors": page_doors,
    "Guess first": page_guess,
    "Country explorer": page_explorer,
    "World map": page_map,
    "Rankings": page_rankings,
    "Access or skills?": page_access,
    "Internet and the gap": page_internet,
    "The scam paradox": page_scam,
    "About & cite": page_about,
}[page]()
