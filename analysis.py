#!/usr/bin/env python3
"""
2020 U.S. Presidential Election — What Would It Take?

A quantitative analysis of what a "stolen" 2020 election would have required:
the number of fraudulent votes, the states involved, the specific counties
targeted by claims, and the layers of auditing that confirmed the result.

All vote totals from certified FEC results and official state canvasses.
All audit/court outcomes from public record.

This analysis does not take a political position. It applies arithmetic.
"""

import math
import os
from datetime import datetime
from itertools import combinations

import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ════════════════════════════════════════════════════════════════════
# THEME
# ════════════════════════════════════════════════════════════════════
BG       = "#0D1117"
BG_CARD  = "#161B22"
BG_CARD2 = "#1C2128"
BORDER   = "#30363D"
TEXT     = "#E6EDF3"
MUTED    = "#8B949E"
GRID     = "#21262D"

BIDEN_C  = "#2563EB"   # blue
TRUMP_C  = "#DC2626"   # red
AMBER    = "#F59E0B"
GREEN    = "#22C55E"
PURPLE   = "#8B5CF6"
TEAL     = "#14B8A6"

BASE_LAYOUT = dict(
    paper_bgcolor=BG_CARD,
    plot_bgcolor=BG,
    font=dict(family="Inter, sans-serif", color=TEXT),
    margin=dict(t=90, b=60, l=80, r=40),
    hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    legend=dict(bgcolor="rgba(22,27,34,0.9)", bordercolor=BORDER,
                borderwidth=1, font=dict(color=TEXT)),
)

def lay(**kwargs):
    d = dict(BASE_LAYOUT)
    d.update(kwargs)
    if "xaxis" not in d:
        d["xaxis"] = dict(gridcolor=GRID, zerolinecolor=GRID,
                          tickfont=dict(color=MUTED), linecolor=BORDER)
    if "yaxis" not in d:
        d["yaxis"] = dict(gridcolor=GRID, zerolinecolor=GRID,
                          tickfont=dict(color=MUTED), linecolor=BORDER)
    return d

def to_html(fig):
    return fig.to_html(full_html=False, include_plotlyjs=False,
                       config={"responsive": True})

def fmt(n):
    return f"{n:,}"


# ════════════════════════════════════════════════════════════════════
# DATA — 2020 CERTIFIED RESULTS
# ════════════════════════════════════════════════════════════════════

ALL_STATES = {
    "AL": {"state": "Alabama",        "biden": 849648,   "trump": 1441170,  "ev": 9},
    "AK": {"state": "Alaska",         "biden": 153778,   "trump": 189951,   "ev": 3},
    "AZ": {"state": "Arizona",        "biden": 1672143,  "trump": 1661686,  "ev": 11},
    "AR": {"state": "Arkansas",       "biden": 423932,   "trump": 760647,   "ev": 6},
    "CA": {"state": "California",     "biden": 11110250, "trump": 6005961,  "ev": 54},
    "CO": {"state": "Colorado",       "biden": 1804352,  "trump": 1364607,  "ev": 9},
    "CT": {"state": "Connecticut",    "biden": 1080831,  "trump": 714717,   "ev": 7},
    "DE": {"state": "Delaware",       "biden": 296268,   "trump": 200603,   "ev": 3},
    "DC": {"state": "D.C.",           "biden": 317323,   "trump": 18586,    "ev": 3},
    "FL": {"state": "Florida",        "biden": 5297045,  "trump": 5668731,  "ev": 29},
    "GA": {"state": "Georgia",        "biden": 2473633,  "trump": 2461854,  "ev": 16},
    "HI": {"state": "Hawaii",         "biden": 366130,   "trump": 196864,   "ev": 4},
    "ID": {"state": "Idaho",          "biden": 287021,   "trump": 554119,   "ev": 4},
    "IL": {"state": "Illinois",       "biden": 3471915,  "trump": 2446891,  "ev": 20},
    "IN": {"state": "Indiana",        "biden": 1242416,  "trump": 1729516,  "ev": 11},
    "IA": {"state": "Iowa",           "biden": 759061,   "trump": 897672,   "ev": 6},
    "KS": {"state": "Kansas",         "biden": 570323,   "trump": 771406,   "ev": 6},
    "KY": {"state": "Kentucky",       "biden": 772474,   "trump": 1326646,  "ev": 8},
    "LA": {"state": "Louisiana",      "biden": 856034,   "trump": 1255776,  "ev": 8},
    "ME": {"state": "Maine",          "biden": 435072,   "trump": 360737,   "ev": 4},
    "MD": {"state": "Maryland",       "biden": 1985023,  "trump": 976414,   "ev": 10},
    "MA": {"state": "Massachusetts",  "biden": 2382202,  "trump": 1167202,  "ev": 11},
    "MI": {"state": "Michigan",       "biden": 2804040,  "trump": 2649852,  "ev": 16},
    "MN": {"state": "Minnesota",      "biden": 1717077,  "trump": 1484065,  "ev": 10},
    "MS": {"state": "Mississippi",    "biden": 539398,   "trump": 756764,   "ev": 6},
    "MO": {"state": "Missouri",       "biden": 1253014,  "trump": 1718736,  "ev": 10},
    "MT": {"state": "Montana",        "biden": 244786,   "trump": 343602,   "ev": 3},
    "NE": {"state": "Nebraska",       "biden": 374583,   "trump": 556846,   "ev": 5},
    "NV": {"state": "Nevada",         "biden": 703486,   "trump": 669890,   "ev": 6},
    "NH": {"state": "New Hampshire",  "biden": 424937,   "trump": 365660,   "ev": 4},
    "NJ": {"state": "New Jersey",     "biden": 2608335,  "trump": 1883274,  "ev": 14},
    "NM": {"state": "New Mexico",     "biden": 501614,   "trump": 401894,   "ev": 5},
    "NY": {"state": "New York",       "biden": 5244886,  "trump": 3251261,  "ev": 29},
    "NC": {"state": "North Carolina", "biden": 2684292,  "trump": 2758775,  "ev": 15},
    "ND": {"state": "North Dakota",   "biden": 114902,   "trump": 235595,   "ev": 3},
    "OH": {"state": "Ohio",           "biden": 2679165,  "trump": 3154834,  "ev": 18},
    "OK": {"state": "Oklahoma",       "biden": 503890,   "trump": 1020280,  "ev": 7},
    "OR": {"state": "Oregon",         "biden": 1340383,  "trump": 958448,   "ev": 7},
    "PA": {"state": "Pennsylvania",   "biden": 3458229,  "trump": 3377674,  "ev": 20},
    "RI": {"state": "Rhode Island",   "biden": 307486,   "trump": 199922,   "ev": 4},
    "SC": {"state": "South Carolina", "biden": 1091541,  "trump": 1385894,  "ev": 9},
    "SD": {"state": "South Dakota",   "biden": 150471,   "trump": 261043,   "ev": 3},
    "TN": {"state": "Tennessee",      "biden": 1143711,  "trump": 1852475,  "ev": 11},
    "TX": {"state": "Texas",          "biden": 5259126,  "trump": 5890347,  "ev": 38},
    "UT": {"state": "Utah",           "biden": 560282,   "trump": 865140,   "ev": 6},
    "VT": {"state": "Vermont",        "biden": 242820,   "trump": 112704,   "ev": 3},
    "VA": {"state": "Virginia",       "biden": 2413568,  "trump": 1962430,  "ev": 13},
    "WA": {"state": "Washington",     "biden": 2369612,  "trump": 1584651,  "ev": 12},
    "WV": {"state": "West Virginia",  "biden": 235984,   "trump": 545382,   "ev": 5},
    "WI": {"state": "Wisconsin",      "biden": 1630866,  "trump": 1610184,  "ev": 10},
    "WY": {"state": "Wyoming",        "biden": 73491,    "trump": 193559,   "ev": 3},
}

# States where fraud was specifically alleged
CONTESTED = ["GA", "AZ", "WI", "PA", "MI", "NV"]
CONTESTED_NAMES = {
    "GA": "Georgia", "AZ": "Arizona", "WI": "Wisconsin",
    "PA": "Pennsylvania", "MI": "Michigan", "NV": "Nevada",
}

# County-level data for the specific fraud claims
# Source: certified county canvasses
COUNTY_CLAIMS = [
    {
        "label": "Fulton Co.\n(Atlanta, GA)",
        "state": "GA",
        "biden": 381144, "trump": 136863, "total": 524133,
        "claim": "Suitcases of ballots; counting resumed after observers allegedly sent home",
        "outcome": "GBI reviewed security footage. 'Suitcases' were standard ballot transport containers — normal procedure. Full hand recount of all GA ballots confirmed results.",
        "audited": True,
    },
    {
        "label": "Maricopa Co.\n(Phoenix, AZ)",
        "state": "AZ",
        "biden": 1040774, "trump": 995665, "total": 2069519,
        "claim": "Dominion machine manipulation; 'Sharpie-gate'; machines connected to internet",
        "outcome": "Republican-commissioned 'Cyber Ninjas' audit (2021) confirmed Biden won AZ. Machines were not internet-connected. Sharpies work fine with AZ tabulators.",
        "audited": True,
    },
    {
        "label": "Wayne Co.\n(Detroit, MI)",
        "state": "MI",
        "biden": 597903, "trump": 265671, "total": 880077,
        "claim": "Late-night 'ballot dumps'; vans delivering fraudulent ballots to TCF Center",
        "outcome": "Vans were USPS trucks delivering mail-in ballots that arrived before the deadline. Normal counting sequence. Michigan Republican Senate investigation found no fraud.",
        "audited": True,
    },
    {
        "label": "Milwaukee Co.\n(WI)",
        "state": "WI",
        "biden": 317251, "trump": 134357, "total": 455067,
        "claim": "Illegal absentee drop boxes; 'Democracy in the Park' event",
        "outcome": "WI Supreme Court later ruled some practices unlawful for future elections, but did not invalidate 2020. Statewide hand recount confirmed Biden won WI.",
        "audited": True,
    },
    {
        "label": "Philadelphia Co.\n(PA)",
        "state": "PA",
        "biden": 603790, "trump": 132943, "total": 746879,
        "claim": "Republican observers denied access; mass mail-in ballot fraud",
        "outcome": "Trump-appointed federal judge found observers had adequate access per COVID rules. All 12 PA fraud lawsuits dismissed. Biden won PA by 80,555 votes.",
        "audited": True,
    },
    {
        "label": "Clark Co.\n(Las Vegas, NV)",
        "state": "NV",
        "biden": 520139, "trump": 432327, "total": 976073,
        "claim": "Signature verification failures; non-residents and dead people voting",
        "outcome": "Nevada Secretary of State (Republican) certified results. Courts found no evidence of systemic fraud. Investigations found trivial clerical errors — far below the margin.",
        "audited": True,
    },
]

# Post-election audits, recounts, and investigations — all confirmed Biden's win
AUDITS = [
    {"label": "Georgia — Full Hand Recount",        "by": "Republican Sec. of State Brad Raffensperger", "result": "Biden +12,284"},
    {"label": "Georgia — Machine Recount",           "by": "Trump campaign request",                      "result": "Biden +11,779"},
    {"label": "Georgia — Signature Audit",           "by": "State legislature",                           "result": "No systemic fraud"},
    {"label": "Arizona — 'Cyber Ninjas' Audit",      "by": "Republican-controlled State Senate",          "result": "Biden win confirmed"},
    {"label": "Arizona — Maricopa Co. Hand Count",   "by": "Maricopa Co. Board of Supervisors (R)",       "result": "Biden +10,457"},
    {"label": "Michigan — Senate Investigation",     "by": "Republican-led State Senate",                 "result": "No fraud affecting outcome"},
    {"label": "Wisconsin — Special Counsel",         "by": "Republican Assembly Speaker",                 "result": "No widespread fraud"},
    {"label": "Pennsylvania — Legislative Review",   "by": "Republican-led Legislature",                  "result": "No evidence of fraud"},
    {"label": "Nevada — Court Review",               "by": "Trump campaign lawsuit",                      "result": "All claims dismissed"},
    {"label": "DHS / CISA Assessment",               "by": "Trump administration (Chris Krebs, Director)", "result": "\"Most secure election in American history\""},
    {"label": "DOJ / FBI Investigation",             "by": "AG William Barr (Trump appointee)",           "result": "\"No fraud on a scale that could affect the outcome\""},
    {"label": "60+ Court Cases",                     "by": "Trump campaign & allied groups",              "result": "All dismissed or rejected"},
]

# Precincts / infrastructure data for detection-barrier analysis
DETECTION = {
    "GA": {"precincts": 2659, "counties": 159, "poll_workers": 59000,
           "total_votes": 4999960,  "rep_officials": "Republican Gov. Kemp + Rep. Sec. State Raffensperger"},
    "AZ": {"precincts": 748,  "counties": 15,  "poll_workers": 30000,
           "total_votes": 3387326,  "rep_officials": "Maricopa Co. Board of Supervisors (all 5 Republican)"},
    "WI": {"precincts": 3684, "counties": 72,  "poll_workers": 30000,
           "total_votes": 3288771,  "rep_officials": "Republican-controlled State Legislature"},
    "PA": {"precincts": 9163, "counties": 67,  "poll_workers": 42000,
           "total_votes": 6915283,  "rep_officials": "Republican-controlled State Legislature"},
    "MI": {"precincts": 4765, "counties": 83,  "poll_workers": 35000,
           "total_votes": 5539302,  "rep_officials": "Republican-controlled State Legislature"},
    "NV": {"precincts": 379,  "counties": 17,  "poll_workers": 10000,
           "total_votes": 1405376,  "rep_officials": "Republican Sec. of State"},
}


# ════════════════════════════════════════════════════════════════════
# ANALYSIS HELPERS
# ════════════════════════════════════════════════════════════════════

def margin(abbr):
    d = ALL_STATES[abbr]
    return d["biden"] - d["trump"]

def total_votes(abbr):
    d = ALL_STATES[abbr]
    return d["biden"] + d["trump"]

def votes_to_switch(abbr):
    """Votes that would need to change Biden→Trump (each switch shifts margin by 2)."""
    return math.ceil(margin(abbr) / 2) + 1

def votes_to_add(abbr):
    """Extra Trump ballots needed (or Biden ballots removed) — margin+1."""
    return margin(abbr) + 1

def margin_pct(abbr):
    return 100.0 * margin(abbr) / total_votes(abbr)

def compute_flip_paths():
    """Find all combinations of contested states that flip the result to Trump."""
    trump_base = 232
    paths = []
    for r in range(1, len(CONTESTED) + 1):
        for combo in combinations(CONTESTED, r):
            ev = sum(ALL_STATES[s]["ev"] for s in combo)
            trump_ev = trump_base + ev
            if trump_ev >= 270:
                switch_total = sum(votes_to_switch(s) for s in combo)
                add_total    = sum(votes_to_add(s)    for s in combo)
                paths.append({
                    "states":         list(combo),
                    "n":              len(combo),
                    "ev_flipped":     ev,
                    "trump_ev":       trump_ev,
                    "votes_switch":   switch_total,
                    "votes_add":      add_total,
                })
    paths.sort(key=lambda x: x["votes_switch"])
    return paths


# ════════════════════════════════════════════════════════════════════
# CHARTS
# ════════════════════════════════════════════════════════════════════

def chart_electoral_map():
    """US choropleth — 2020 results with contested states flagged."""
    abbrs, margins, hovers = [], [], []

    # Lat/lon centres for annotation markers
    centres = {
        "GA": (32.6, -83.4), "AZ": (34.2, -111.6), "WI": (44.5, -89.5),
        "PA": (40.9, -77.2), "MI": (44.3, -85.5),  "NV": (38.8, -116.4),
    }

    for abbr, d in ALL_STATES.items():
        tot = d["biden"] + d["trump"]
        m   = d["biden"] - d["trump"]
        pct = 100 * m / tot
        abbrs.append(abbr)
        margins.append(pct)
        hovers.append(
            f"<b>{d['state']}</b><br>"
            f"Biden: {fmt(d['biden'])} ({100*d['biden']/tot:.1f}%)<br>"
            f"Trump: {fmt(d['trump'])} ({100*d['trump']/tot:.1f}%)<br>"
            f"Margin: {'Biden' if m>0 else 'Trump'} +{fmt(abs(m))} ({abs(pct):.2f}%)<br>"
            f"EV: {d['ev']}"
            + (f"<br><b>⚠ FRAUD ALLEGED</b>" if abbr in CONTESTED else "")
        )

    fig = go.Figure()
    fig.add_trace(go.Choropleth(
        locationmode="USA-states",
        locations=abbrs,
        z=margins,
        colorscale=[
            [0.0,  "#9B1C1C"],
            [0.35, "#F87171"],
            [0.48, "#FCA5A5"],
            [0.5,  "#E5E7EB"],
            [0.52, "#93C5FD"],
            [0.65, "#3B82F6"],
            [1.0,  "#1E3A8A"],
        ],
        zmin=-60, zmax=60,
        colorbar=dict(title="Biden Margin (%)", titleside="right",
                      tickfont=dict(color=MUTED), titlefont=dict(color=MUTED),
                      bgcolor=BG_CARD2, bordercolor=BORDER),
        marker_line_color=BORDER, marker_line_width=1,
        hovertext=hovers, hoverinfo="text", name="",
    ))

    # ★ star markers on contested states
    for abbr in CONTESTED:
        lat, lon = centres[abbr]
        d = ALL_STATES[abbr]
        m = margin(abbr)
        fig.add_trace(go.Scattergeo(
            lat=[lat], lon=[lon],
            mode="markers+text",
            marker=dict(size=16, color=AMBER, symbol="star",
                        line=dict(width=1.5, color="#000")),
            text=[abbr],
            textfont=dict(color=AMBER, size=9, family="Inter, sans-serif"),
            textposition="top center",
            hovertext=f"<b>⚠ {CONTESTED_NAMES[abbr]}</b><br>Biden +{fmt(m)} ({margin_pct(abbr):.2f}%)",
            hoverinfo="text", showlegend=False,
        ))

    fig.update_layout(
        **{k: v for k, v in lay(
            title="<b>2020 U.S. Presidential Election — Certified Results</b><br>"
                  "<sup>★ = States where election fraud was alleged  |  Blue = Biden, Red = Trump</sup>",
            height=520,
        ).items() if k not in ("xaxis", "yaxis")},
        geo=dict(scope="usa", bgcolor=BG_CARD, lakecolor=BG,
                 landcolor=BG, subunitcolor=BORDER, showlakes=True, showland=True),
    )
    return to_html(fig)


def chart_contested_margins():
    """Bar chart: Biden's margin in each contested state, absolute and %."""
    states   = CONTESTED
    names    = [CONTESTED_NAMES[s] for s in states]
    margins_ = [margin(s) for s in states]
    pcts     = [margin_pct(s) for s in states]
    totals   = [total_votes(s) for s in states]

    # Sort ascending by margin
    order = sorted(range(len(margins_)), key=lambda i: margins_[i])
    states_s  = [states[i]   for i in order]
    names_s   = [names[i]    for i in order]
    margins_s = [margins_[i] for i in order]
    pcts_s    = [pcts[i]     for i in order]
    totals_s  = [totals[i]   for i in order]

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=["Biden's Margin — Absolute Votes", "Biden's Margin — % of Total Votes Cast"],
        column_widths=[0.55, 0.45],
    )

    fig.add_trace(go.Bar(
        y=names_s, x=margins_s, orientation="h",
        marker_color=BIDEN_C, opacity=0.85,
        text=[fmt(m) for m in margins_s],
        textposition="outside", textfont=dict(color=TEXT, size=12),
        hovertemplate="<b>%{y}</b><br>Biden +%{x:,} votes<extra></extra>",
        name="Vote margin",
    ), row=1, col=1)

    fig.add_trace(go.Bar(
        y=names_s, x=pcts_s, orientation="h",
        marker_color=TEAL, opacity=0.85,
        text=[f"{p:.2f}%" for p in pcts_s],
        textposition="outside", textfont=dict(color=TEXT, size=12),
        hovertemplate="<b>%{y}</b><br>Biden +%{x:.2f}% of total votes<extra></extra>",
        name="% margin",
    ), row=1, col=2)

    for ann in fig.layout.annotations:
        ann.font.update(color=MUTED, size=13)

    fig.update_layout(
        paper_bgcolor=BG_CARD, plot_bgcolor=BG,
        font=dict(family="Inter, sans-serif", color=TEXT),
        height=420,
        showlegend=False,
        title=dict(text="<b>Biden's Margin in the Six Contested States</b><br>"
                        "<sup>Georgia and Arizona decided by fewer than 0.3% of votes cast</sup>",
                   font=dict(size=16, color=TEXT)),
        margin=dict(t=90, b=40, l=130, r=80),
        hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    )
    for col in (1, 2):
        fig.update_xaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED), row=1, col=col)
        fig.update_yaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=13), row=1, col=col)
    return to_html(fig)


def chart_votes_to_flip():
    """Bar chart: fraud required to flip each contested state — two mechanisms."""
    states = CONTESTED
    names  = [CONTESTED_NAMES[s] for s in states]

    switch_vals = [votes_to_switch(s) for s in states]
    add_vals    = [votes_to_add(s)    for s in states]
    total_v     = [total_votes(s)     for s in states]
    pct_switch  = [100 * votes_to_switch(s) / total_votes(s) for s in states]
    pct_add     = [100 * votes_to_add(s)    / total_votes(s) for s in states]

    # Sort by switch votes ascending
    order = sorted(range(len(states)), key=lambda i: switch_vals[i])
    names_s   = [names[i]       for i in order]
    switch_s  = [switch_vals[i] for i in order]
    add_s     = [add_vals[i]    for i in order]
    pct_sw_s  = [pct_switch[i]  for i in order]
    pct_add_s = [pct_add[i]     for i in order]
    tot_s     = [total_v[i]     for i in order]

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=[
            "Scenario A: Vote Switching (e.g. machine manipulation)",
            "Scenario B: Ballot Stuffing / Suppression",
        ],
        column_widths=[0.5, 0.5],
    )

    for col, (vals, pcts, label, color) in enumerate([
        (switch_s, pct_sw_s, "votes to switch", PURPLE),
        (add_s,    pct_add_s, "fake ballots needed", AMBER),
    ], start=1):
        fig.add_trace(go.Bar(
            y=names_s, x=vals, orientation="h",
            marker_color=color, opacity=0.85,
            text=[f"{fmt(v)}<br>({p:.3f}%)" for v, p in zip(vals, pcts)],
            textposition="outside",
            textfont=dict(color=TEXT, size=10),
            hovertemplate=(
                "<b>%{y}</b><br>"
                f"{label}: %{{x:,}}<br>"
                "Total votes cast: " + "<br>".join(f"{fmt(t)}" for t in tot_s) +
                "<extra></extra>"
            ),
            name=label,
        ), row=1, col=col)

    for ann in fig.layout.annotations:
        ann.font.update(color=MUTED, size=12)

    fig.update_layout(
        paper_bgcolor=BG_CARD, plot_bgcolor=BG,
        font=dict(family="Inter, sans-serif", color=TEXT),
        height=420,
        showlegend=False,
        title=dict(
            text="<b>Fraudulent Votes Required to Flip Each Contested State</b><br>"
                 "<sup>Scenario A: each switched vote shifts the margin by 2 (Biden −1, Trump +1). "
                 "Scenario B: net ballots added/removed (margin + 1).</sup>",
            font=dict(size=15, color=TEXT)
        ),
        margin=dict(t=100, b=40, l=130, r=110),
        hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    )
    for col in (1, 2):
        fig.update_xaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED), row=1, col=col)
        fig.update_yaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=13), row=1, col=col)
    return to_html(fig)


def chart_electoral_paths():
    """Heatmap / ranked table of minimum fraud scenarios needed to reach 270 EV."""
    paths = compute_flip_paths()

    # Take the most efficient paths (fewest vote switches) — cap at 15
    shown = paths[:15]

    labels     = [" + ".join(CONTESTED_NAMES[s] for s in p["states"]) for p in shown]
    trump_evs  = [p["trump_ev"]     for p in shown]
    sw_vals    = [p["votes_switch"] for p in shown]
    add_vals   = [p["votes_add"]    for p in shown]
    n_states   = [p["n"]            for p in shown]

    # Colour by number of states needed
    bar_colors = [
        {1: AMBER, 2: PURPLE, 3: TEAL, 4: BIDEN_C, 5: GREEN, 6: TRUMP_C}.get(n, MUTED)
        for n in n_states
    ]

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=["Vote Switches Required (Scenario A)", "Fake Ballots Required (Scenario B)"],
        column_widths=[0.5, 0.5],
    )

    for col, (vals, color_base) in enumerate([(sw_vals, bar_colors), (add_vals, bar_colors)], start=1):
        fig.add_trace(go.Bar(
            y=labels[::-1], x=vals[::-1],
            orientation="h",
            marker_color=bar_colors[::-1],
            opacity=0.88,
            text=[
                f"{fmt(v)}&nbsp;&nbsp;→ Trump {ev} EV"
                for v, ev in zip(vals[::-1], trump_evs[::-1])
            ],
            textposition="outside",
            textfont=dict(color=TEXT, size=10),
            hovertemplate="<b>%{y}</b><br>Fraud needed: %{x:,}<extra></extra>",
            name="Fraud needed",
        ), row=1, col=col)

    for ann in fig.layout.annotations:
        ann.font.update(color=MUTED, size=12)

    fig.update_layout(
        paper_bgcolor=BG_CARD, plot_bgcolor=BG,
        font=dict(family="Inter, sans-serif", color=TEXT),
        height=600,
        showlegend=False,
        title=dict(
            text="<b>Paths to 270 — Which State Combinations Would Flip the Election?</b><br>"
                 "<sup>All viable combinations of the 6 contested states that would give Trump ≥270 EV, "
                 "ranked by minimum fraud required</sup>",
            font=dict(size=15, color=TEXT)
        ),
        margin=dict(t=100, b=40, l=220, r=160),
        hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    )
    for col in (1, 2):
        fig.update_xaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED), row=1, col=col)
        fig.update_yaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=11), row=1, col=col)
    return to_html(fig)


def chart_county_analysis():
    """County-level: votes in each claimed county, and fraud needed."""
    labels   = [c["label"] for c in COUNTY_CLAIMS]
    biden_v  = [c["biden"] for c in COUNTY_CLAIMS]
    trump_v  = [c["trump"] for c in COUNTY_CLAIMS]
    totals   = [c["total"] for c in COUNTY_CLAIMS]
    margins_ = [c["biden"] - c["trump"] for c in COUNTY_CLAIMS]

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=["Vote Totals in Claimed-Fraud Counties", "Biden Margin in Each County"],
        column_widths=[0.6, 0.4],
    )

    # Grouped bar — Biden vs Trump per county
    fig.add_trace(go.Bar(
        name="Biden", y=labels, x=biden_v, orientation="h",
        marker_color=BIDEN_C, opacity=0.85,
        text=[fmt(v) for v in biden_v], textposition="inside",
        textfont=dict(color="#fff", size=10),
        hovertemplate="<b>%{y}</b><br>Biden: %{x:,}<extra></extra>",
    ), row=1, col=1)
    fig.add_trace(go.Bar(
        name="Trump", y=labels, x=trump_v, orientation="h",
        marker_color=TRUMP_C, opacity=0.85,
        text=[fmt(v) for v in trump_v], textposition="inside",
        textfont=dict(color="#fff", size=10),
        hovertemplate="<b>%{y}</b><br>Trump: %{x:,}<extra></extra>",
    ), row=1, col=1)

    # Margin bar
    fig.add_trace(go.Bar(
        y=labels, x=margins_, orientation="h",
        marker_color=BIDEN_C, opacity=0.85,
        text=[f"Biden +{fmt(m)}" for m in margins_],
        textposition="outside", textfont=dict(color=TEXT, size=10),
        name="Margin",
        hovertemplate="<b>%{y}</b><br>Biden margin: +%{x:,}<extra></extra>",
        showlegend=False,
    ), row=1, col=2)

    for ann in fig.layout.annotations:
        ann.font.update(color=MUTED, size=12)

    fig.update_layout(
        paper_bgcolor=BG_CARD, plot_bgcolor=BG,
        font=dict(family="Inter, sans-serif", color=TEXT),
        height=460,
        barmode="group",
        title=dict(
            text="<b>Vote Totals in the Specific Counties Where Fraud Was Alleged</b>",
            font=dict(size=16, color=TEXT)
        ),
        legend=dict(bgcolor="rgba(22,27,34,0.9)", bordercolor=BORDER,
                    borderwidth=1, font=dict(color=TEXT)),
        margin=dict(t=90, b=40, l=140, r=140),
        hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    )
    for col in (1, 2):
        fig.update_xaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED), row=1, col=col)
        fig.update_yaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=11), row=1, col=col)
    return to_html(fig)


def chart_fraud_as_pct():
    """Scatter: fraud required as % of total state votes — comparison chart."""
    states = CONTESTED
    names  = [CONTESTED_NAMES[s] for s in states]
    pct_sw = [100 * votes_to_switch(s) / total_votes(s) for s in states]
    pct_ad = [100 * votes_to_add(s)    / total_votes(s) for s in states]
    sw_abs = [votes_to_switch(s) for s in states]
    ad_abs = [votes_to_add(s)    for s in states]

    order = sorted(range(len(states)), key=lambda i: pct_sw[i])
    names_s  = [names[i]  for i in order]
    pct_sw_s = [pct_sw[i] for i in order]
    pct_ad_s = [pct_ad[i] for i in order]
    sw_abs_s = [sw_abs[i] for i in order]
    ad_abs_s = [ad_abs[i] for i in order]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Vote-switching (Scenario A)", y=names_s, x=pct_sw_s,
        orientation="h", marker_color=PURPLE, opacity=0.85,
        text=[f"{p:.3f}% ({fmt(a)} votes)" for p, a in zip(pct_sw_s, sw_abs_s)],
        textposition="outside", textfont=dict(color=TEXT, size=11),
        hovertemplate="<b>%{y}</b><br>%{x:.4f}% of state votes<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Ballot stuffing (Scenario B)", y=names_s, x=pct_ad_s,
        orientation="h", marker_color=AMBER, opacity=0.85,
        text=[f"{p:.3f}% ({fmt(a)} votes)" for p, a in zip(pct_ad_s, ad_abs_s)],
        textposition="outside", textfont=dict(color=TEXT, size=11),
        hovertemplate="<b>%{y}</b><br>%{x:.4f}% of state votes<extra></extra>",
    ))

    # Reference line: typical audit detection threshold
    fig.add_vline(x=0.5, line_dash="dash", line_color=TRUMP_C, line_width=1.5,
                  annotation_text="0.5% (typical audit trigger threshold)",
                  annotation_position="top right",
                  annotation_font=dict(color=TRUMP_C, size=11))

    fig.update_layout(**lay(
        title="<b>Fraud Required as a Percentage of Total Votes Cast in Each State</b><br>"
              "<sup>Even the 'smallest' fraud scenario represents tens of thousands of coordinated acts</sup>",
        height=460,
        barmode="group",
        xaxis=dict(title="Fraudulent Votes as % of State Total", ticksuffix="%",
                   gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED)),
        yaxis=dict(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=13)),
        legend=dict(bgcolor="rgba(22,27,34,0.9)", bordercolor=BORDER,
                    borderwidth=1, font=dict(color=TEXT)),
        margin=dict(t=90, b=50, l=130, r=260),
    ))
    return to_html(fig)


def chart_detection_barriers():
    """Stacked bar: number of precincts, poll workers, counties in each state."""
    states  = CONTESTED
    names   = [CONTESTED_NAMES[s] for s in states]
    precs   = [DETECTION[s]["precincts"]    for s in states]
    cnts    = [DETECTION[s]["counties"]     for s in states]
    workers = [DETECTION[s]["poll_workers"] for s in states]

    # Sort by precincts descending
    order    = sorted(range(len(states)), key=lambda i: precs[i])
    names_s  = [names[i]   for i in order]
    precs_s  = [precs[i]   for i in order]
    cnts_s   = [cnts[i]    for i in order]
    workers_s = [workers[i] for i in order]

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=["Precincts & Counties", "Estimated Poll Workers"],
        column_widths=[0.55, 0.45],
    )

    fig.add_trace(go.Bar(
        name="Precincts", y=names_s, x=precs_s, orientation="h",
        marker_color=TEAL, opacity=0.85,
        text=[fmt(v) for v in precs_s], textposition="outside",
        textfont=dict(color=TEXT, size=11),
        hovertemplate="<b>%{y}</b><br>Precincts: %{x:,}<extra></extra>",
    ), row=1, col=1)
    fig.add_trace(go.Bar(
        name="Counties", y=names_s, x=cnts_s, orientation="h",
        marker_color=PURPLE, opacity=0.85,
        text=[fmt(v) for v in cnts_s], textposition="outside",
        textfont=dict(color=TEXT, size=11),
        hovertemplate="<b>%{y}</b><br>Counties: %{x:,}<extra></extra>",
    ), row=1, col=1)
    fig.add_trace(go.Bar(
        name="Est. Poll Workers", y=names_s, x=workers_s, orientation="h",
        marker_color=AMBER, opacity=0.85,
        text=[f"~{fmt(v)}" for v in workers_s], textposition="outside",
        textfont=dict(color=TEXT, size=11),
        hovertemplate="<b>%{y}</b><br>Est. poll workers: %{x:,}<extra></extra>",
    ), row=1, col=2)

    for ann in fig.layout.annotations:
        ann.font.update(color=MUTED, size=12)

    fig.update_layout(
        paper_bgcolor=BG_CARD, plot_bgcolor=BG,
        font=dict(family="Inter, sans-serif", color=TEXT),
        height=460,
        barmode="group",
        title=dict(
            text="<b>The Infrastructure of Detection — Precincts, Counties, and Poll Workers</b><br>"
                 "<sup>Each precinct has bipartisan observers. Each county has a canvassing board. "
                 "Fraud would have to be invisible to all of them.</sup>",
            font=dict(size=14, color=TEXT)
        ),
        legend=dict(bgcolor="rgba(22,27,34,0.9)", bordercolor=BORDER,
                    borderwidth=1, font=dict(color=TEXT)),
        margin=dict(t=90, b=40, l=130, r=120),
        hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    )
    for col in (1, 2):
        fig.update_xaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED), row=1, col=col)
        fig.update_yaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=12), row=1, col=col)
    return to_html(fig)


def chart_audit_wall():
    """Timeline / matrix of every post-election audit/investigation."""
    n = len(AUDITS)
    labels  = [a["label"]  for a in AUDITS]
    by_list = [a["by"]     for a in AUDITS]
    results = [a["result"] for a in AUDITS]

    fig = go.Figure()

    # Horizontal "confirmed" bars
    fig.add_trace(go.Bar(
        y=labels[::-1],
        x=[1] * n,
        orientation="h",
        marker_color=GREEN, opacity=0.75,
        text=results[::-1],
        textposition="inside",
        textfont=dict(color="#fff", size=11, family="Inter, sans-serif"),
        hovertext=[f"<b>{l}</b><br>Ordered by: {b}<br>Result: {r}"
                   for l, b, r in zip(labels[::-1], by_list[::-1], results[::-1])],
        hoverinfo="text",
        name="Confirmed Biden win / No fraud found",
    ))

    fig.update_layout(**lay(
        title="<b>Every Post-Election Audit, Recount &amp; Investigation — All Confirmed Biden's Win</b><br>"
              "<sup>Ordered by Republican officials, Trump-appointed judges, and Trump's own DOJ</sup>",
        height=560,
        showlegend=False,
        xaxis=dict(visible=False, range=[0, 1.6]),
        yaxis=dict(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=11)),
        margin=dict(t=90, b=30, l=265, r=30),
    ))
    return to_html(fig)


def chart_national_vs_swing():
    """National popular vote vs swing-state margin comparison."""
    nat_biden = sum(d["biden"] for d in ALL_STATES.values())
    nat_trump = sum(d["trump"] for d in ALL_STATES.values())
    nat_total = nat_biden + nat_trump
    nat_margin = nat_biden - nat_trump

    rows = [
        ("National popular vote", nat_margin, nat_total,
         100 * nat_margin / nat_total),
    ]
    for abbr in CONTESTED:
        d = ALL_STATES[abbr]
        tot = d["biden"] + d["trump"]
        m   = d["biden"] - d["trump"]
        rows.append((CONTESTED_NAMES[abbr], m, tot, 100 * m / tot))

    labels = [r[0] for r in rows]
    margs  = [r[1] for r in rows]
    pcts   = [r[3] for r in rows]
    tots   = [r[2] for r in rows]
    colors = [BIDEN_C] + [TEAL] * len(CONTESTED)

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=["Absolute Margin (votes)", "Margin as % of Votes Cast"],
        column_widths=[0.55, 0.45],
    )
    for col, (vals, suf, title_) in enumerate([
        (margs, "", "Absolute Margin"), (pcts, "%", "% Margin")
    ], start=1):
        fig.add_trace(go.Bar(
            y=labels, x=vals, orientation="h",
            marker_color=colors, opacity=0.85,
            text=[f"{fmt(v)}" if col == 1 else f"{v:.2f}%" for v in vals],
            textposition="outside", textfont=dict(color=TEXT, size=11),
            hovertemplate="<b>%{y}</b><br>%{x:,}<extra></extra>",
            showlegend=False,
        ), row=1, col=col)

    for ann in fig.layout.annotations:
        ann.font.update(color=MUTED, size=13)

    fig.update_layout(
        paper_bgcolor=BG_CARD, plot_bgcolor=BG,
        font=dict(family="Inter, sans-serif", color=TEXT),
        height=420,
        title=dict(text="<b>National Popular Vote vs Swing-State Margins</b><br>"
                        "<sup>Biden won the national popular vote by 7.06 million — "
                        "the fraud theory requires the narrow swing states to have been rigged "
                        "while the national total went unquestioned.</sup>",
                   font=dict(size=14, color=TEXT)),
        margin=dict(t=100, b=40, l=160, r=120),
        hoverlabel=dict(bgcolor="#2D333B", bordercolor=BORDER, font=dict(color=TEXT)),
    )
    for col in (1, 2):
        fig.update_xaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=MUTED), row=1, col=col)
        fig.update_yaxes(gridcolor=GRID, linecolor=BORDER, tickfont=dict(color=TEXT, size=12), row=1, col=col)
    return to_html(fig)


# ════════════════════════════════════════════════════════════════════
# SUPPORT: county claims HTML table
# ════════════════════════════════════════════════════════════════════

def build_county_claims_table():
    rows = ""
    for c in COUNTY_CLAIMS:
        county_margin = c["biden"] - c["trump"]
        state_margin  = margin(c["state"])
        state_total   = total_votes(c["state"])
        switch_needed = votes_to_switch(c["state"])
        pct_of_county = 100 * switch_needed / c["total"]
        rows += f"""
        <tr>
          <td><strong>{c["label"].replace(chr(10), ", ")}</strong></td>
          <td style="color:{BIDEN_C}">{fmt(c["biden"])}</td>
          <td style="color:{TRUMP_C}">{fmt(c["trump"])}</td>
          <td>Biden +{fmt(county_margin)}</td>
          <td>Biden +{fmt(state_margin)}</td>
          <td style="color:#F59E0B">{fmt(switch_needed)}</td>
          <td style="color:#F59E0B">{pct_of_county:.1f}% of county total</td>
        </tr>"""
    return f"""
    <div class="table-responsive">
      <table class="summary-table">
        <thead>
          <tr>
            <th>County (Claim Location)</th>
            <th style="color:{BIDEN_C}">Biden Votes</th>
            <th style="color:{TRUMP_C}">Trump Votes</th>
            <th>County Margin</th>
            <th>State Margin</th>
            <th style="color:#F59E0B">Votes to Switch (State)</th>
            <th style="color:#F59E0B">As % of County Total</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
    </div>"""


def build_paths_table():
    paths = compute_flip_paths()
    rows = ""
    for p in paths[:12]:
        state_str = " + ".join(CONTESTED_NAMES[s] for s in p["states"])
        rows += f"""
        <tr>
          <td>{state_str}</td>
          <td>{p["n"]}</td>
          <td>{p["trump_ev"]}</td>
          <td style="color:{PURPLE}">{fmt(p["votes_switch"])}</td>
          <td style="color:{AMBER}">{fmt(p["votes_add"])}</td>
        </tr>"""
    return f"""
    <div class="table-responsive">
      <table class="summary-table">
        <thead>
          <tr>
            <th>States Flipped</th>
            <th># States</th>
            <th>Trump EV</th>
            <th style="color:{PURPLE}">Votes to Switch (Scenario A)</th>
            <th style="color:{AMBER}">Fake Ballots (Scenario B)</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
      <p style="font-size:11px;color:#8B949E;padding:10px 16px;margin:0">
        Scenario A: each switched vote moves Biden −1 and Trump +1, shifting the margin by 2.
        Scenario B: net fraudulent ballots added (for Trump) or removed (Biden's).
        Source: certified FEC results.
      </p>
    </div>"""


# ════════════════════════════════════════════════════════════════════
# HTML ASSEMBLY
# ════════════════════════════════════════════════════════════════════

def make_section(sid, chapter, title, desc, chart_html, source=""):
    badge = f'<span class="src-badge">Source: {source}</span>' if source else ""
    return f"""
<section id="{sid}" class="rpt-section">
  <div class="sec-hdr">
    <div>
      <div class="chapter-label">{chapter}</div>
      <h2 class="sec-title">{title}</h2>
    </div>
    {badge}
  </div>
  <p class="sec-desc">{desc}</p>
  <div class="chart-card">{chart_html}</div>
</section>"""


def build_html(charts, county_table, paths_table):
    today    = datetime.now().strftime("%B %d, %Y")
    gen_year = datetime.now().year

    nat_biden = sum(d["biden"] for d in ALL_STATES.values())
    nat_trump = sum(d["trump"] for d in ALL_STATES.values())
    nat_margin = nat_biden - nat_trump

    # Key findings
    min_path = compute_flip_paths()[0]
    min_states = " + ".join(CONTESTED_NAMES[s] for s in min_path["states"])
    min_switch = min_path["votes_switch"]
    min_add    = min_path["votes_add"]

    nav_items = [
        ("hero",           "Overview"),
        ("methodology",    "Methodology"),
        ("results-map",    "Ch.1 · 2020 Results"),
        ("margins",        "State Margins"),
        ("nat-vs-swing",   "National vs Swing"),
        ("fraud-required", "Ch.2 · Fraud Required"),
        ("fraud-pct",      "% of Total Votes"),
        ("ev-paths",       "Ch.3 · Electoral Paths"),
        ("paths-table",    "Paths Table"),
        ("county-claims",  "Ch.4 · County Claims"),
        ("county-table",   "Claims Table"),
        ("detection",      "Ch.5 · Detection Barriers"),
        ("audit-wall",     "Ch.6 · Audits & Courts"),
        ("conclusions",    "Ch.7 · Conclusions"),
    ]
    nav_html = "\n".join(
        f'    <a href="#{sid}" class="nav-link">{lbl}</a>'
        for sid, lbl in nav_items
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>2020 U.S. Election — What Would It Take?</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js" charset="utf-8"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{
  --bg:#0D1117;--bg-card:#161B22;--bg-card2:#1C2128;
  --border:#30363D;--text:#E6EDF3;--muted:#8B949E;
  --biden:#2563EB;--trump:#DC2626;--amber:#F59E0B;--green:#22C55E;
  --font:'Inter',-apple-system,BlinkMacSystemFont,sans-serif;
}}
html{{scroll-behavior:smooth}}
body{{background:var(--bg);color:var(--text);font-family:var(--font);
  font-size:15px;line-height:1.6;display:flex;min-height:100vh}}

/* ── Sidebar ── */
#sidebar{{width:230px;min-width:230px;background:var(--bg-card);
  border-right:1px solid var(--border);height:100vh;position:sticky;
  top:0;overflow-y:auto;padding:24px 0;flex-shrink:0;
  scrollbar-width:thin;scrollbar-color:var(--border) transparent}}
.sb-title{{font-size:11px;font-weight:600;letter-spacing:.1em;
  text-transform:uppercase;color:var(--muted);padding:0 20px 14px}}
.nav-link{{display:block;padding:7px 20px;color:var(--muted);
  text-decoration:none;font-size:13px;
  border-left:2px solid transparent;transition:all .15s}}
.nav-link:hover{{color:var(--text);background:rgba(255,255,255,.04);
  border-left-color:var(--amber)}}
.nav-link.active{{color:var(--amber);border-left-color:var(--amber);
  background:rgba(245,158,11,.06);font-weight:500}}

/* ── Main ── */
#main{{flex:1;overflow-y:auto;height:100vh}}

/* ── Hero ── */
.hero{{background:linear-gradient(135deg,#0D1117 0%,#161B22 60%,#0D1117 100%);
  border-bottom:1px solid var(--border);padding:60px 48px 44px;position:relative;overflow:hidden}}
.hero::before{{content:'';position:absolute;inset:0;
  background:radial-gradient(ellipse 700px 400px at 80% 40%,rgba(37,99,235,.05) 0%,transparent 70%),
             radial-gradient(ellipse 500px 300px at 15% 80%,rgba(220,38,38,.04) 0%,transparent 70%);
  pointer-events:none}}
.hero-eyebrow{{font-size:12px;font-weight:600;letter-spacing:.15em;
  text-transform:uppercase;color:var(--amber);margin-bottom:14px}}
.hero h1{{font-size:42px;font-weight:700;letter-spacing:-.5px;
  line-height:1.15;margin-bottom:16px}}
.hero h1 span.blue{{color:var(--biden)}}
.hero h1 span.red{{color:var(--trump)}}
.hero-sub{{font-size:15px;color:var(--muted);max-width:760px;margin-bottom:36px;line-height:1.75}}
.hero-sub strong{{color:var(--text)}}

/* ── Hero stat cards ── */
.hero-stats{{display:flex;gap:16px;flex-wrap:wrap}}
.hstat{{background:var(--bg-card2);border:1px solid var(--border);
  border-radius:10px;padding:20px 24px;flex:1;min-width:190px}}
.hstat-num{{font-size:32px;font-weight:700;letter-spacing:-1px;margin-bottom:4px}}
.hstat-label{{font-size:12px;color:var(--muted);line-height:1.5}}

/* ── Key Findings ── */
.kf-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:28px 0 0}}
.kf-card{{background:var(--bg-card2);border:1px solid var(--border);border-radius:10px;padding:18px 20px}}
.kf-num{{font-size:26px;font-weight:700;letter-spacing:-0.5px;margin-bottom:6px}}
.kf-label{{font-size:12px;color:var(--muted);line-height:1.5}}

/* ── Content ── */
.content{{padding:0 48px 80px;max-width:1340px}}
.rpt-section{{padding:52px 0 0}}
.sec-hdr{{display:flex;align-items:flex-start;gap:14px;margin-bottom:8px;
  justify-content:space-between;flex-wrap:wrap}}
.chapter-label{{font-size:11px;font-weight:600;letter-spacing:.12em;
  text-transform:uppercase;color:var(--amber);margin-bottom:4px}}
.sec-title{{font-size:24px;font-weight:700;letter-spacing:-.3px}}
.src-badge{{font-size:11px;font-weight:500;color:var(--muted);
  background:var(--bg-card2);border:1px solid var(--border);
  border-radius:20px;padding:3px 10px;white-space:nowrap;margin-top:6px}}
.sec-desc{{color:var(--muted);font-size:14px;max-width:820px;margin-bottom:20px;line-height:1.75}}
.chart-card{{background:var(--bg-card);border:1px solid var(--border);
  border-radius:12px;padding:8px;overflow:hidden}}
.divider{{height:1px;background:var(--border);margin-top:52px}}

/* ── Chapter headers ── */
.chapter-section{{padding:52px 0 0}}
.chapter-hero{{background:var(--bg-card2);border:1px solid var(--border);
  border-left:4px solid var(--amber);border-radius:0 10px 10px 0;
  padding:20px 28px;margin-bottom:0}}
.chapter-hero h2{{font-size:20px;font-weight:700;margin-bottom:6px}}
.chapter-hero p{{color:var(--muted);font-size:13px;max-width:720px}}

/* ── Quote / callout ── */
.callout{{background:rgba(245,158,11,.06);border-left:3px solid var(--amber);
  padding:16px 20px;border-radius:0 8px 8px 0;margin:20px 0;
  font-size:15px;font-style:italic;color:var(--text)}}
.callout cite{{display:block;margin-top:8px;font-size:12px;color:var(--muted);font-style:normal}}

/* ── Table ── */
.table-responsive{{background:var(--bg-card);border:1px solid var(--border);
  border-radius:12px;overflow-x:auto}}
.summary-table{{width:100%;border-collapse:collapse;font-size:13px}}
.summary-table th{{background:var(--bg-card2);color:var(--muted);
  font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;
  padding:12px 16px;text-align:left;border-bottom:1px solid var(--border)}}
.summary-table td{{padding:11px 16px;border-bottom:1px solid rgba(48,54,61,.4);
  font-variant-numeric:tabular-nums}}
.summary-table tr:hover td{{background:rgba(255,255,255,.02)}}
.summary-table td:first-child{{font-weight:500;color:var(--text)}}

/* ── Methodology box ── */
.meth-box{{background:var(--bg-card);border:1px solid var(--border);
  border-radius:12px;padding:32px}}
.meth-box h3{{font-size:15px;font-weight:600;margin-bottom:8px}}
.meth-box p,.meth-box li{{color:var(--muted);font-size:13px;line-height:1.85}}
.meth-box ul{{padding-left:20px;margin-top:6px}}
.meth-box p+h3,.meth-box ul+h3{{margin-top:24px}}

/* ── Footer ── */
.rpt-footer{{border-top:1px solid var(--border);margin-top:64px;
  padding:22px 48px;color:var(--muted);font-size:12px;
  display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}

/* ── Scrollbar ── */
::-webkit-scrollbar{{width:6px;height:6px}}
::-webkit-scrollbar-track{{background:transparent}}
::-webkit-scrollbar-thumb{{background:var(--border);border-radius:3px}}

/* ── Nav toggle (mobile) ── */
#nav-toggle{{display:none;position:fixed;top:14px;left:14px;z-index:1001;
  background:var(--bg-card);border:1px solid var(--border);border-radius:8px;
  padding:8px 13px;color:var(--text);font-size:18px;line-height:1;
  cursor:pointer;transition:background .15s}}
#nav-toggle:hover{{background:var(--border)}}
#sidebar-overlay{{display:none;position:fixed;inset:0;
  background:rgba(0,0,0,.55);z-index:999;backdrop-filter:blur(2px)}}
#sidebar-overlay.open{{display:block}}

@media(max-width:768px){{
  body{{display:block}}
  #nav-toggle{{display:block}}
  #sidebar{{position:fixed;top:0;left:-250px;height:100vh;z-index:1000;
    width:230px;transition:left .25s ease;box-shadow:none}}
  #sidebar.open{{left:0;box-shadow:4px 0 24px rgba(0,0,0,.6)}}
  #main{{height:auto;overflow-y:unset}}
  .hero{{padding:64px 20px 32px}}
  .hero-stats,.kf-grid{{flex-direction:column}}
  .content{{padding:0 16px 60px}}
  .sec-title{{font-size:18px}}
  .rpt-footer{{padding:20px;flex-direction:column;gap:4px}}
}}
</style>
</head>
<body>
<button id="nav-toggle" aria-label="Toggle navigation">&#9776;</button>
<div id="sidebar-overlay"></div>

<nav id="sidebar">
  <div class="sb-title">Navigation</div>
{nav_html}
</nav>

<div id="main">

  <!-- HERO -->
  <section id="hero" class="hero">
    <div class="hero-eyebrow">2020 U.S. Presidential Election &middot; Data Analysis &middot; {gen_year}</div>
    <h1>What Would It<br>Take to <span class="red">Steal</span><br>the <span class="blue">2020 Election</span>?</h1>
    <p class="hero-sub">
      A quantitative examination of the scale, logistics, and detectability of the fraud
      that would have been required to change the 2020 presidential election outcome.
      <strong>This analysis applies arithmetic, not politics.</strong>
      All vote totals are from certified FEC results. All audit outcomes are from public record.
    </p>
    <div class="hero-stats">
      <div class="hstat" style="border-top:3px solid var(--biden)">
        <div class="hstat-num" style="color:var(--biden)">306–232</div>
        <div class="hstat-label">Biden's certified Electoral College margin<br><em>Biden won 6 of the most contested swing states</em></div>
      </div>
      <div class="hstat" style="border-top:3px solid var(--biden)">
        <div class="hstat-num" style="color:var(--biden)">{fmt(nat_margin)}</div>
        <div class="hstat-label">Biden's national popular vote margin<br><em>{100*nat_margin/(nat_biden+nat_trump):.1f}% of all votes cast</em></div>
      </div>
      <div class="hstat" style="border-top:3px solid var(--amber)">
        <div class="hstat-num" style="color:var(--amber)">{fmt(min_switch)}</div>
        <div class="hstat-label">Minimum votes to switch (cheapest fraud path)<br><em>{min_states}</em></div>
      </div>
      <div class="hstat" style="border-top:3px solid var(--green)">
        <div class="hstat-num" style="color:var(--green)">60+</div>
        <div class="hstat-label">Court cases filed by Trump &amp; allies<br><em>All dismissed or rejected — zero fraud proven</em></div>
      </div>
    </div>

    <div class="kf-grid">
      <div class="kf-card" style="border-top:3px solid #DC2626">
        <div class="kf-num" style="color:#DC2626">11,779</div>
        <div class="kf-label">Votes separating Biden and Trump in <strong>Georgia</strong> — the closest contested state. Just 0.23% of Georgia's total vote.</div>
      </div>
      <div class="kf-card" style="border-top:3px solid var(--amber)">
        <div class="kf-num" style="color:var(--amber)">5,890</div>
        <div class="kf-label">Votes that would have to be <em>switched</em> machine-by-machine in Georgia alone — while surviving a full <strong>hand recount</strong> of all 5 million ballots.</div>
      </div>
      <div class="kf-card" style="border-top:3px solid var(--green)">
        <div class="kf-num" style="color:var(--green)">All 12</div>
        <div class="kf-label">Post-election investigations ordered by <strong>Republican</strong> officials — every single one confirmed Biden's win or found no fraud at scale.</div>
      </div>
      <div class="kf-card" style="border-top:3px solid #8B5CF6">
        <div class="kf-num" style="color:#8B5CF6">4 states</div>
        <div class="kf-label">Minimum states needed to flip the Electoral College. The cheapest path requires coordinated fraud invisible to bipartisan observers across thousands of precincts simultaneously.</div>
      </div>
    </div>
  </section>

  <div class="content">

    <!-- METHODOLOGY -->
    <section id="methodology" class="rpt-section" style="padding-top:40px">
      <div class="sec-hdr">
        <div><h2 class="sec-title">Methodology &amp; Framing</h2></div>
      </div>
      <div class="meth-box">
        <h3>What this analysis does</h3>
        <p>This report quantifies what would have been arithmetically required for the 2020 presidential
        election to have been stolen. It does <em>not</em> claim fraud occurred — the evidence is
        overwhelmingly that it did not. It instead asks: <strong>if the outcome were to have been fraudulently
        altered, what would that have concretely looked like in numbers?</strong></p>

        <h3>Two fraud scenarios modelled</h3>
        <ul>
          <li><strong>Scenario A — Vote Switching:</strong> The alleged Dominion voting machine manipulation,
          where Biden votes are flipped to Trump. Each switched vote shifts the margin by 2 (Biden −1, Trump +1),
          so votes needed = ⌈margin ÷ 2⌉ + 1.</li>
          <li><strong>Scenario B — Ballot Stuffing / Suppression:</strong> Fraudulent ballots added for Trump,
          or Biden ballots removed. Each action shifts the margin by 1, so votes needed = margin + 1.</li>
        </ul>

        <h3>Electoral College math</h3>
        <p>Biden won with <strong>306 electoral votes</strong> to Trump's 232. To reach 270 EV,
        Trump would have needed to flip at least 38 EV from Biden's column.
        No single contested state provides that many EV; a minimum of 3–4 states would need
        to be simultaneously flipped.</p>

        <h3>Data sources</h3>
        <ul>
          <li>Vote totals: <strong>FEC certified 2020 presidential election results</strong></li>
          <li>County data: <strong>Certified county canvasses</strong> (Georgia, Arizona, Michigan, Wisconsin, Pennsylvania, Nevada)</li>
          <li>Audit outcomes: <strong>Official state records, court filings, CISA, DOJ press releases</strong></li>
          <li>Infrastructure data: State election authority records (precincts, counties, poll worker estimates)</li>
        </ul>
      </div>
    </section>
    <div class="divider"></div>

    <!-- CHAPTER 1 -->
    <section id="the-result" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 1 &middot; The 2020 Result</h2>
        <p>Biden won 306 electoral votes to Trump's 232. The six states where fraud was most
        loudly alleged — Georgia, Arizona, Wisconsin, Pennsylvania, Michigan, and Nevada —
        were all won by Biden, most by margins well under 1% of the total vote.</p>
      </div>
    </section>

    {make_section("results-map","Chapter 1 · The 2020 Result",
      "2020 Presidential Election — Certified Results",
      "Biden (blue) won 306 Electoral College votes; Trump (red) won 232. "
      "The six states marked with ★ are those where election fraud was specifically alleged. "
      "Hover over any state for vote totals and margins.",
      charts["map"],
      "FEC Certified Results · All 50 States + D.C.")}
    <div class="divider"></div>

    {make_section("margins","Chapter 1 · The 2020 Result",
      "Biden's Margin in the Six Contested States",
      "Georgia (11,779 votes, 0.23%) and Arizona (10,457 votes, 0.31%) were decided by the "
      "narrowest margins. These are the states where fraud claims were most concentrated — "
      "and where the least fraud would be needed to flip the result. But even here, "
      "the number of votes that would need to be manipulated is in the thousands.",
      charts["margins"],
      "FEC Certified Results")}
    <div class="divider"></div>

    {make_section("nat-vs-swing","Chapter 1 · The 2020 Result",
      "National Popular Vote vs Swing-State Margins",
      "Biden won the national popular vote by over 7 million votes. The fraud theory requires "
      "believing that swing-state votes were secretly manipulated while the national total "
      "— compiled from thousands of independent county canvasses — was unaffected. "
      "A fraud large enough to flip swing states would also show up in the national total.",
      charts["nat_vs_swing"],
      "FEC Certified Results")}
    <div class="divider"></div>

    <!-- CHAPTER 2 -->
    <section id="fraud-chapter" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 2 &middot; The Scale of Fraud Required</h2>
        <p>How many votes would actually need to be fraudulent — and what percentage of total
        ballots cast does that represent? Even Georgia, the closest state, would require
        thousands of precisely-executed fraudulent acts, each of which would need to survive
        a full hand recount of paper ballots.</p>
      </div>
    </section>

    {make_section("fraud-required","Chapter 2 · The Scale of Fraud Required",
      "Fraudulent Votes Required to Flip Each Contested State",
      "Scenario A (vote switching): each manipulated vote shifts the margin by 2, "
      "so half the margin +1 votes need to be switched. "
      "Scenario B (ballot stuffing/removal): the full margin + 1 ballots must appear or disappear. "
      "Michigan's 154,188-vote margin would require more than 77,000 switched votes — "
      "or 154,189 fake ballots — to be undetected.",
      charts["votes_to_flip"],
      "Computed from FEC certified margins")}
    <div class="divider"></div>

    {make_section("fraud-pct","Chapter 2 · The Scale of Fraud Required",
      "Fraud Required as a Percentage of Total Votes Cast",
      "Even tiny-seeming percentages represent thousands of coordinated fraudulent acts. "
      "Georgia's fraud requirement is 0.12% of state votes — but that is still 5,890 switched votes "
      "that would each have to survive a paper-ballot hand recount. "
      "Pennsylvania's 40,000+ switched votes represent 0.58% of that state's 6.9 million ballots.",
      charts["fraud_pct"],
      "Computed from FEC certified results")}
    <div class="divider"></div>

    <!-- CHAPTER 3 -->
    <section id="paths-chapter" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 3 &middot; Electoral Paths to 270</h2>
        <p>No single contested state gives Trump the 38 additional electoral votes he would need.
        Reaching 270 requires flipping a minimum of 3–4 states simultaneously — meaning fraud
        would have to be orchestrated across multiple independent state election systems,
        each with its own canvassing process, observers, and audits.</p>
      </div>
    </section>

    {make_section("ev-paths","Chapter 3 · Electoral Paths to 270",
      "Which Combinations of States Would Flip the Election?",
      "Every viable combination of the six contested states that would give Trump ≥270 electoral votes, "
      "ranked by minimum fraud required. The cheapest path — Georgia + Arizona + Wisconsin + Nevada — "
      "still requires switching nearly 38,000 votes or fabricating 76,000+ ballots across "
      "four independent state election systems.",
      charts["ev_paths"],
      "Computed from FEC certified margins and EV allocations")}
    <div class="divider"></div>

    <section id="paths-table" class="rpt-section">
      <div class="sec-hdr">
        <div>
          <div class="chapter-label">Chapter 3 &middot; Electoral Paths</div>
          <h2 class="sec-title">All Viable Flip Paths — Ranked by Minimum Fraud</h2>
        </div>
      </div>
      <p class="sec-desc">
        Every combination of the six contested states sufficient to reach 270 electoral votes for Trump,
        from least to most fraud required. Note that even the minimum path requires fraud
        across 4 states with different election systems, canvassing boards, and audit procedures.
      </p>
      {paths_table}
    </section>
    <div class="divider"></div>

    <!-- CHAPTER 4 -->
    <section id="county-chapter" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 4 &middot; The Specific Fraud Claims</h2>
        <p>Specific allegations targeted specific counties: suitcases of ballots in Fulton County GA,
        Dominion machines in Maricopa County AZ, late-night ballot dumps in Wayne County MI.
        Each claim was investigated — by Republican officials. Every single one was debunked.</p>
      </div>
    </section>

    {make_section("county-claims","Chapter 4 · The Specific Fraud Claims",
      "Vote Totals in the Specific Counties Targeted by Fraud Allegations",
      "Six counties were most prominently named in fraud allegations. Each county's certified results "
      "are shown alongside the Biden margin. For context, the right panel shows the county-level "
      "Biden margin vs the state-wide margin that would need to be erased.",
      charts["county_claims"],
      "Certified county canvasses — GA, AZ, MI, WI, PA, NV")}
    <div class="divider"></div>

    <section id="county-table" class="rpt-section">
      <div class="sec-hdr">
        <div>
          <div class="chapter-label">Chapter 4 &middot; The Specific Fraud Claims</div>
          <h2 class="sec-title">County Claims — Votes, Margins, and What Would Be Needed</h2>
        </div>
      </div>
      <p class="sec-desc">
        For each county where fraud was alleged, the table shows the certified vote totals,
        the county-level margin, the state-wide margin that needs to be closed, and the number
        of votes that would have to be fraudulently switched — expressed as a percentage of
        that county's total vote.
      </p>
      {county_table}
    </section>

    <div class="divider"></div>
    <section class="rpt-section">
      <div class="sec-hdr"><div>
        <div class="chapter-label">Chapter 4 &middot; The Specific Fraud Claims</div>
        <h2 class="sec-title">What Each Claim Required — And What Was Found</h2>
      </div></div>
      <p class="sec-desc">Each major fraud allegation, what it would have required to be true, and the investigation outcome.</p>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px;margin-top:4px">
        {"".join(f'''
        <div style="background:var(--bg-card2);border:1px solid var(--border);border-radius:10px;padding:20px 22px;border-top:3px solid {"#22C55E"}">
          <div style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--amber);margin-bottom:8px">{c["label"].replace(chr(10), " — ")}</div>
          <div style="font-size:13px;font-weight:600;color:var(--text);margin-bottom:6px">Claim: {c["claim"]}</div>
          <div style="font-size:13px;color:#8B949E;line-height:1.6">✓ Outcome: {c["outcome"]}</div>
        </div>''' for c in COUNTY_CLAIMS)}
      </div>
    </section>
    <div class="divider"></div>

    <!-- CHAPTER 5 -->
    <section id="detection-chapter" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 5 &middot; The Detection Problem</h2>
        <p>Even if a small number of people were willing to commit fraud, they would need to
        execute it invisibly across thousands of precincts — each staffed by bipartisan poll
        workers — in multiple states simultaneously. The infrastructure of detection is enormous.</p>
      </div>
    </section>

    {make_section("detection","Chapter 5 · The Detection Problem",
      "Precincts, Counties, and Poll Workers — The Infrastructure of Oversight",
      "Each precinct in every contested state was staffed by poll workers from both parties, "
      "with designated observers from both campaigns. County canvassing boards are bipartisan. "
      "For fraud to succeed and survive multiple audits, it would have to be invisible to "
      "tens of thousands of people — many of them Republican — across thousands of locations.",
      charts["detection"],
      "State election authority records · Estimated poll worker counts")}

    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin-top:32px">
      {"".join(f'''
      <div style="background:var(--bg-card2);border:1px solid var(--border);border-left:4px solid var(--amber);border-radius:0 10px 10px 0;padding:18px 20px">
        <div style="font-weight:700;font-size:15px;color:var(--text);margin-bottom:8px">{CONTESTED_NAMES[abbr]}</div>
        <div style="font-size:13px;color:var(--muted);line-height:1.7">
          {DETECTION[abbr]["counties"]} counties &bull; {fmt(DETECTION[abbr]["precincts"])} precincts<br>
          ~{fmt(DETECTION[abbr]["poll_workers"])} estimated poll workers<br>
          {fmt(DETECTION[abbr]["total_votes"])} total votes cast<br>
          <span style="color:#22C55E;font-size:12px">Republican oversight: {DETECTION[abbr]["rep_officials"]}</span>
        </div>
      </div>''' for abbr in CONTESTED)}
    </div>
    <div class="divider"></div>

    <!-- CHAPTER 6 -->
    <section id="audit-chapter" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 6 &middot; Every Audit Said the Same Thing</h2>
        <p>More than a dozen independent investigations were conducted — most ordered by
        Republican officials or the Trump administration itself. Every single one confirmed
        Biden's victory or found no fraud at a scale that could change the outcome.</p>
      </div>
    </section>

    <div class="callout" style="margin:32px 0 0">
      &ldquo;The November 3rd election was the most secure in American history.&rdquo;
      <cite>— Chris Krebs, Director of CISA (Cybersecurity and Infrastructure Security Agency),
      November 12, 2020. Krebs was a Trump appointee, fired by Trump the same day for saying this.</cite>
    </div>
    <div class="callout" style="margin:16px 0 32px">
      &ldquo;We have not seen fraud on a scale that could have effected a different outcome in the election.&rdquo;
      <cite>— Attorney General William Barr, December 1, 2020. Barr was appointed by Trump.</cite>
    </div>

    {make_section("audit-wall","Chapter 6 · Audits &amp; Courts",
      "Every Post-Election Audit, Recount, and Investigation",
      "Twelve investigations, eleven audits/recounts, and over sixty court cases — "
      "all ordered by or adjudicated by Republican officials, Trump-appointed judges, "
      "and Trump's own administration. Every finding: Biden won. No fraud at scale.",
      charts["audit_wall"],
      "Official state records · CISA · DOJ · Federal court dockets")}
    <div class="divider"></div>

    <!-- CHAPTER 7 -->
    <section id="conclusions" class="chapter-section">
      <div class="chapter-hero">
        <h2>Chapter 7 &middot; Conclusions</h2>
        <p>The arithmetic tells a clear story. The evidence tells the same story.</p>
      </div>
    </section>

    <section class="rpt-section">
      <div class="meth-box">
        <h3>What the numbers show</h3>
        <ul>
          <li>The cheapest path to flipping the Electoral College requires switching nearly
          <strong>38,000 votes</strong> across 4 independent state election systems simultaneously
          (Scenario A) — or fabricating over <strong>76,000 ballots</strong> (Scenario B).</li>
          <li>Georgia, the single closest state, required just 11,779 votes switched — but every one
          of those would have had to survive a <strong>complete hand recount of all 5 million paper ballots</strong>,
          conducted by ~2,400 election workers. The hand recount confirmed the result.</li>
          <li>The fraud would have to be executed invisibly across <strong>thousands of bipartisan precincts</strong>,
          involving tens of thousands of Republican poll workers who noticed nothing.</li>
          <li>Republican governors, secretaries of state, and election boards certified the results
          in every contested state. Trump-appointed officials at CISA and the DOJ found no evidence of fraud.</li>
        </ul>

        <h3>The court record</h3>
        <p>More than 60 lawsuits were filed by the Trump campaign and allied groups. Every case was
        dismissed or rejected — including by judges appointed by Trump himself. Not a single court
        found credible evidence of fraud sufficient to change any state's outcome.</p>

        <h3>The Arizona Republican audit</h3>
        <p>The Maricopa County "Cyber Ninjas" audit — commissioned and funded by Republicans,
        conducted by a firm with no prior election audit experience — examined 2.1 million ballots.
        Its September 2021 report confirmed Biden won Arizona, and found Biden's margin was actually
        slightly <em>larger</em> than the certified result.</p>

        <h3>Limitations of this analysis</h3>
        <ul>
          <li>Vote totals are from certified FEC results. Minor rounding may exist in county-level data.</li>
          <li>Poll worker counts are estimates; official numbers vary by source and year.</li>
          <li>The "cheapest fraud path" analysis assumes fraud would be optimally distributed across
          states — a real conspiracy would face logistical constraints far more severe.</li>
          <li>This analysis models only the arithmetic floor of what fraud would require. The practical
          barriers — coordinating across competing organizations, leaving no evidence, surviving multiple
          independent audits — are not quantified here.</li>
        </ul>
      </div>
    </section>

  </div>

  <footer class="rpt-footer">
    <span>2020 U.S. Election Analysis &mdash; Generated {today}</span>
    <span>Data: FEC Certified Results &middot; CISA &middot; DOJ &middot; State Election Authorities</span>
  </footer>

</div>

<script>
// ── Scrollspy ──
const sections = document.querySelectorAll('section[id]');
const navLinks  = document.querySelectorAll('#sidebar .nav-link');
const observer  = new IntersectionObserver(entries => {{
  entries.forEach(e => {{
    if (e.isIntersecting) {{
      const id = e.target.getAttribute('id');
      navLinks.forEach(l =>
        l.classList.toggle('active', l.getAttribute('href') === '#' + id)
      );
    }}
  }});
}}, {{ rootMargin: '-15% 0px -65% 0px' }});
sections.forEach(s => observer.observe(s));

// ── Mobile nav ──
const toggle  = document.getElementById('nav-toggle');
const sidebar = document.getElementById('sidebar');
const overlay = document.getElementById('sidebar-overlay');
function openNav()  {{ sidebar.classList.add('open');    overlay.classList.add('open');    toggle.innerHTML = '&#x2715;'; }}
function closeNav() {{ sidebar.classList.remove('open'); overlay.classList.remove('open'); toggle.innerHTML = '&#9776;'; }}
toggle.addEventListener('click', () => sidebar.classList.contains('open') ? closeNav() : openNav());
overlay.addEventListener('click', closeNav);
navLinks.forEach(l => l.addEventListener('click', () => {{ if (window.innerWidth <= 768) closeNav(); }}));
</script>
</body>
</html>"""


# ════════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════════

def main():
    script_dir  = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "index.html")

    print("=" * 65)
    print("  2020 U.S. Election — What Would It Take?")
    print("  Quantitative analysis of the fraud hypothesis")
    print("=" * 65)

    print("\nBuilding charts…")
    charts = {}

    def build(key, label, fn, *args):
        print(f"  • {label}")
        try:
            charts[key] = fn(*args)
        except Exception as e:
            import traceback
            traceback.print_exc()
            charts[key] = f"<p style='color:#DC2626;padding:24px'>Chart error: {e}</p>"

    build("map",           "Electoral Map",             chart_electoral_map)
    build("margins",       "Contested Margins",         chart_contested_margins)
    build("nat_vs_swing",  "National vs Swing States",  chart_national_vs_swing)
    build("votes_to_flip", "Votes to Flip",             chart_votes_to_flip)
    build("fraud_pct",     "Fraud as % of Total",       chart_fraud_as_pct)
    build("ev_paths",      "Electoral Paths",           chart_electoral_paths)
    build("county_claims", "County Claims",             chart_county_analysis)
    build("detection",     "Detection Barriers",        chart_detection_barriers)
    build("audit_wall",    "Audit Wall",                chart_audit_wall)

    print("\nBuilding tables…")
    county_table = build_county_claims_table()
    paths_table  = build_paths_table()

    print("\nAssembling HTML report…")
    html = build_html(charts, county_table, paths_table)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    size_kb = os.path.getsize(output_path) / 1024
    print(f"\n{'='*65}")
    print(f"  ✓  Report written → {output_path}")
    print(f"     Charts: {len(charts)}  |  File size: {size_kb:.0f} KB")
    print(f"{'='*65}")


if __name__ == "__main__":
    main()
