from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Starbucks | Promotional Campaign",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- Brand and layout ----------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
    :root {
      --green:#006241; --deep:#1e3932; --cream:#f7f5ef;
      --paper:#fff; --gold:#cba258; --ink:#20312b;
      --muted:#6b7771; --line:#e7e5dd;
    }
    .stApp {background:var(--cream);color:var(--ink);}
    html,body,[class*="css"] {font-family:'DM Sans',sans-serif;}
    [data-testid="stHeader"] {background:rgba(247,245,239,.95);}
    [data-testid="stSidebar"] {background:var(--deep);}
    [data-testid="stSidebar"] * {color:#f7f5ef!important;}
    [data-testid="stSidebar"] [data-testid="stNumberInput"] input {color:#20312b!important;background:#fff!important;}
    .block-container {padding-top:1.5rem;padding-bottom:3rem;max-width:1500px;}
    .topline {display:flex;align-items:center;gap:18px;margin-bottom:18px;}
    .brand-name {font-family:'Playfair Display',serif;font-size:31px;font-weight:700;color:#1e3932;line-height:1.1;}
    .brand-sub {font-size:12px;color:#6b7771;margin-top:5px;letter-spacing:.3px;}
    .hero {background:linear-gradient(115deg,#1e3932 0%,#006241 72%,#147653 100%);
      border-radius:18px;padding:26px 32px;color:#fff;margin-bottom:20px;
      box-shadow:0 10px 28px rgba(0,76,56,.12);}
    .eyebrow {color:#e4c98f;text-transform:uppercase;letter-spacing:2px;font-size:10px;font-weight:700;}
    .hero-title {font-family:'Playfair Display',serif;font-size:34px;color:#fff;margin:7px 0 6px;line-height:1.2;}
    .hero-copy {font-size:14px;color:rgba(255,255,255,.84);margin:0;max-width:850px;}
    .section-kicker {color:#006241;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1.8px;margin:4px 0;}
    .section-title {font-family:'Playfair Display',serif;font-size:25px;font-weight:700;color:#20312b;margin:0 0 5px;}
    .section-sub {color:#6b7771;font-size:13px;margin-bottom:15px;}
    .metric {background:#fff;border:1px solid #e7e5dd;border-top:3px solid #006241;border-radius:13px;padding:16px 18px;min-height:112px;box-shadow:0 3px 12px rgba(35,48,41,.035);}
    .metric-label {color:#6b7771;font-size:10px;font-weight:700;letter-spacing:.8px;text-transform:uppercase;}
    .metric-value {font-size:28px;font-weight:700;color:#20312b;margin-top:7px;line-height:1.2;}
    .metric-note {font-size:11px;color:#6b7771;margin-top:4px;}
    .insight {background:#edf4ef;border-left:4px solid #006241;border-radius:8px;padding:14px 17px;font-size:13px;margin:12px 0 18px;color:#20312b;line-height:1.55;}
    .callout {background:#fff8e9;border-left:4px solid #cba258;border-radius:8px;padding:13px 16px;font-size:12px;margin:10px 0;color:#4d4537;line-height:1.5;}
    .footnote {font-size:11px;color:#6b7771;line-height:1.5;}
    div[data-testid="stDataFrame"],div[data-testid="stPlotlyChart"] {background:#fff;border-radius:12px;}
    .stTabs [data-baseweb="tab-list"] {gap:8px;}
    .stTabs [data-baseweb="tab"] {background:#ecebe4;border-radius:8px 8px 0 0;padding:10px 18px;color:#1e3932;}
    .stTabs [aria-selected="true"] {background:#006241!important;color:#fff!important;}
    [data-testid="stSidebar"] hr {border-color:rgba(255,255,255,.18);}
    footer {visibility:hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- Paths and data ----------------
def find_project_root():
    for candidate in [Path.cwd(), Path.cwd().parent]:
        if (candidate / "data").exists():
            return candidate
    return Path.cwd()

ROOT = find_project_root()
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
TRAIN_PATH = next((p for p in [RAW / "Training.csv", RAW / "training.csv"] if p.exists()), None)
TEST_PATH = next((p for p in [RAW / "Test.csv", RAW / "test.csv"] if p.exists()), None)
PRED_PATH = PROCESSED / "uplift_predictions_test.csv"

def metric_card(label, value, note=""):
    st.markdown(
        f"<div class='metric'><div class='metric-label'>{label}</div>"
        f"<div class='metric-value'>{value}</div><div class='metric-note'>{note}</div></div>",
        unsafe_allow_html=True,
    )

def summarize_split(frame, label):
    df = frame.copy()
    df["Promotion"] = df["Promotion"].astype(str).str.strip().str.lower()
    df["purchase"] = pd.to_numeric(df["purchase"], errors="coerce")
    treat = df[df["Promotion"].isin(["yes", "treatment", "1"])]["purchase"].dropna()
    control = df[df["Promotion"].isin(["no", "control", "0"])]["purchase"].dropna()
    nt, nc = len(treat), len(control)
    xt, xc = int(treat.sum()), int(control.sum())
    pt, pc = xt / nt, xc / nc
    diff = pt - pc
    return {
        "Sample": label, "Treatment customers": nt, "Treatment purchases": xt,
        "Treatment conversion": pt, "Control customers": nc,
        "Control purchases": xc, "Control conversion": pc,
        "Conversion lift": diff, "Relative lift": diff / pc if pc else np.nan,
    }

# ---------------- Sidebar ----------------
with st.sidebar:
    st.image("https://cdn.simpleicons.org/starbucks/FFFFFF", width=76)
    st.markdown(
        "<div style='font-family:Playfair Display,serif;font-size:23px;font-weight:700;'>"
        "Campaign performance</div><div style='color:#d8c18f;font-size:10px;"
        "letter-spacing:1.7px;text-transform:uppercase;'>Management view</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("### Business assumptions")
    product_price = st.number_input("Product price (USD)", min_value=.01, value=10.00, step=.50)
    promotion_cost = st.number_input("Promotion cost per customer (USD)", min_value=0.00, value=.15, step=.05)
    margin_pct = st.slider("Contribution margin", min_value=5, max_value=100, value=30, step=5)
    margin = margin_pct / 100
    st.markdown("---")
    st.markdown("<div class='footnote'>Price and promotion cost are taken from the original case description. Contribution margin is an editable planning assumption.</div>", unsafe_allow_html=True)

# ---------------- Header ----------------
left, right = st.columns([1, 9])
with left:
    st.image("https://cdn.simpleicons.org/starbucks/006241", width=76)
with right:
    st.markdown(
        "<div class='brand-name'>Starbucks Promotional Campaign</div>"
        "<div class='brand-sub'>Campaign performance · Customer response · Growth opportunities</div>",
        unsafe_allow_html=True,
    )
st.markdown(
    "<div class='hero'><div class='eyebrow'>Executive performance overview</div>"
    "<div class='hero-title'>Did the promotion drive more purchases?</div>"
    "<p class='hero-copy'>A business-first view of campaign performance, followed by an opportunity to improve targeting through customer-level analytics.</p></div>",
    unsafe_allow_html=True,
)

if TRAIN_PATH is None or TEST_PATH is None:
    st.error("Training.csv and Test.csv were not found in data/raw. Place both source files in the project's data/raw folder.")
    st.stop()

train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)
train_result = summarize_split(train, "Training")
test_result = summarize_split(test, "Test")
combined_result = summarize_split(pd.concat([train, test], ignore_index=True), "Combined")
results = pd.DataFrame([train_result, test_result, combined_result])

# ---------------- A/B story ----------------
st.markdown("<div class='section-kicker'>01 / Campaign performance</div>"
            "<div class='section-title'>The promotion increased purchase conversion</div>"
            "<div class='section-sub'>The Treatment group converted at a higher rate than the Control group in both available samples.</div>",
            unsafe_allow_html=True)

# Lead with Test sample; Training is shown as supporting evidence.
lead = test_result
cols = st.columns(4)
with cols[0]: metric_card("TREATMENT CONVERSION", f"{lead['Treatment conversion']:.2%}", f"{lead['Treatment purchases']:,} purchases")
with cols[1]: metric_card("CONTROL CONVERSION", f"{lead['Control conversion']:.2%}", f"{lead['Control purchases']:,} purchases")
with cols[2]: metric_card("CONVERSION LIFT", f"+{lead['Conversion lift']*100:.2f} pp", "Treatment vs. Control")
with cols[3]: metric_card("RELATIVE IMPROVEMENT", f"+{lead['Relative lift']:.0%}", "Compared with Control")

st.markdown(
    f"<div class='insight'><b>Management takeaway:</b> In the Test sample, purchase conversion was "
    f"<b>{lead['Treatment conversion']:.2%}</b> among customers offered the promotion versus "
    f"<b>{lead['Control conversion']:.2%}</b> in Control — an observed improvement of "
    f"<b>{lead['Conversion lift']*100:.2f} percentage points</b>. The direction of the result is consistent in the Training sample.</div>",
    unsafe_allow_html=True,
)

# Conversion chart and supporting comparison
chart_col, summary_col = st.columns([1.25, 1])
with chart_col:
    conversion_chart = pd.DataFrame({
        "Group": ["Treatment", "Control"],
        "Conversion": [lead["Treatment conversion"], lead["Control conversion"]],
        "Purchases": [lead["Treatment purchases"], lead["Control purchases"]],
    })
    fig = px.bar(
        conversion_chart, x="Group", y="Conversion", text="Conversion",
        color="Group", color_discrete_map={"Treatment":"#006241","Control":"#cba258"},
    )
    fig.update_traces(texttemplate="%{y:.2%}", textposition="outside", cliponaxis=False)
    fig.update_layout(
        title="Test sample · purchase conversion",
        showlegend=False, paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="DM Sans",color="#20312b"),
        yaxis_title="Customers who purchased", xaxis_title="",
        margin=dict(l=10,r=15,t=55,b=10),
    )
    fig.update_yaxes(tickformat=".1%",gridcolor="#eceae3")
    st.plotly_chart(fig,use_container_width=True)

with summary_col:
    st.markdown("#### Consistency across samples")
    consistency = results.iloc[:2][["Sample","Treatment conversion","Control conversion","Conversion lift"]].copy()
    consistency["Treatment conversion"] = consistency["Treatment conversion"].map(lambda x:f"{x:.2%}")
    consistency["Control conversion"] = consistency["Control conversion"].map(lambda x:f"{x:.2%}")
    consistency["Conversion lift"] = consistency["Conversion lift"].map(lambda x:f"+{x*100:.2f} pp")
    st.dataframe(consistency,use_container_width=True,hide_index=True)
    st.markdown(
        "<div class='callout'><b>What this means:</b> the positive conversion gap appears in both samples, which supports the consistency of the observed pattern. The available documentation does not specify the assignment process, so results should not be described as definitive causal proof.</div>",
        unsafe_allow_html=True,
    )

with st.expander("Additional experiment detail"):
    details = results[["Sample","Treatment customers","Treatment purchases","Treatment conversion",
                       "Control customers","Control purchases","Control conversion",
                       "Conversion lift","Relative lift"]].copy()
    for c in ["Treatment conversion","Control conversion","Conversion lift","Relative lift"]:
        details[c] = details[c].map(lambda x:f"{x:.3%}")
    st.dataframe(details,use_container_width=True,hide_index=True)
    st.caption("Training and Test are presented separately. The combined row is descriptive only. The original files do not document the treatment assignment mechanism or exact split procedure.")

# ---------------- Machine learning / business opportunity ----------------
st.markdown("---")
st.markdown("<div class='section-kicker'>02 / Growth opportunity</div>"
            "<div class='section-title'>Can we make promotions more efficient?</div>"
            "<div class='section-sub'>Machine learning helps prioritize customers who have higher model-estimated responsiveness to the promotion.</div>",
            unsafe_allow_html=True)

if not PRED_PATH.exists():
    st.warning("Customer-level predictions are not available yet. Run the export cell at the end of Notebook 04.")
else:
    pred = pd.read_csv(PRED_PATH)
    required = {"ID","predicted_purchase_treatment","predicted_purchase_control","uplift"}
    missing = required - set(pred.columns)
    if missing:
        st.error(f"Prediction file is missing columns: {sorted(missing)}")
    elif not np.allclose(pred["uplift"],pred["predicted_purchase_treatment"]-pred["predicted_purchase_control"],atol=1e-8):
        st.error("The uplift values do not match the Treatment minus Control predictions.")
    else:
        ranked = pred.sort_values("uplift",ascending=False).reset_index(drop=True)
        n = len(ranked)
        definitions = [
            ("Top 10%",int(np.ceil(n*.10))),
            ("Top 20%",int(np.ceil(n*.20))),
            ("Top 30%",int(np.ceil(n*.30))),
            ("Positive uplift only",int((ranked.uplift>0).sum())),
            ("All customers",n),
        ]
        policy_rows = []
        for policy,count in definitions:
            selected = ranked[ranked.uplift>0] if policy=="Positive uplift only" else ranked.head(count)
            customers = len(selected)
            incremental = float(selected.uplift.sum())
            cost = customers*promotion_cost
            sales_value = incremental*product_price
            net_value = sales_value*margin-cost
            policy_rows.append({
                "Targeting approach":policy,
                "Customers reached":customers,
                "Estimated additional purchases":incremental,
                "Promotion investment":cost,
                "Estimated sales value":sales_value,
                "Estimated contribution after promotion cost":net_value,
            })
        policies = pd.DataFrame(policy_rows)
        preferred = policies.iloc[0]
        mk = st.columns(4)
        with mk[0]: metric_card("CUSTOMERS ANALYZED",f"{n:,}","Test population")
        with mk[1]: metric_card("TOP 10% REACH",f"{preferred['Customers reached']:,}",f"{preferred['Customers reached']/n:.0%} of customers")
        with mk[2]: metric_card("ADDITIONAL PURCHASES",f"{preferred['Estimated additional purchases']:.0f}","Model-estimated · Top 10%")
        with mk[3]: metric_card("PROMOTION INVESTMENT",f"${preferred['Promotion investment']:,.0f}","Top 10% targeting scenario")

        st.markdown("#### Targeting options")
        st.dataframe(
            policies.style.format({
                "Estimated additional purchases":"{:,.0f}",
                "Promotion investment":"${:,.0f}",
                "Estimated sales value":"${:,.0f}",
                "Estimated contribution after promotion cost":"${:,.0f}",
            }),
            use_container_width=True,hide_index=True,
        )
        lcol,rcol=st.columns(2)
        with lcol:
            f=px.bar(
                policies,x="Targeting approach",y="Estimated additional purchases",
                color_discrete_sequence=["#006241"],
                title="Estimated additional purchases",
            )
            f.update_layout(paper_bgcolor="white",plot_bgcolor="white",font_family="DM Sans",
                            xaxis_title="",yaxis_title="Estimated purchases")
            f.update_yaxes(gridcolor="#eceae3")
            st.plotly_chart(f,use_container_width=True)
        with rcol:
            f2=px.bar(
                policies,x="Targeting approach",y="Estimated contribution after promotion cost",
                color_discrete_sequence=["#cba258"],
                title=f"Estimated contribution after promotion cost · {margin_pct}% margin",
            )
            f2.add_hline(y=0,line_dash="dash",line_color="#8a8f8b")
            f2.update_layout(paper_bgcolor="white",plot_bgcolor="white",font_family="DM Sans",
                             xaxis_title="",yaxis_title="Estimated value (USD)")
            f2.update_yaxes(gridcolor="#eceae3")
            st.plotly_chart(f2,use_container_width=True)

        st.markdown(
            "<div class='callout'><b>Management perspective:</b> targeting can reduce the number of customers receiving an offer and focus investment on customers with higher predicted responsiveness. Financial results depend on product economics and the assumed contribution margin.</div>",
            unsafe_allow_html=True,
        )
        with st.expander("Explore the customer response distribution"):
            hist=px.histogram(ranked,x="uplift",nbins=45,color_discrete_sequence=["#006241"])
            hist.add_vline(x=0,line_dash="dash",line_color="#cba258")
            hist.update_layout(paper_bgcolor="white",plot_bgcolor="white",font_family="DM Sans",
                               xaxis_title="Model-estimated response difference",yaxis_title="Customers")
            hist.update_xaxes(tickformat=".1%")
            st.plotly_chart(hist,use_container_width=True)
            st.dataframe(ranked[["ID","predicted_purchase_treatment","predicted_purchase_control","uplift"]],
                         use_container_width=True,hide_index=True)
            st.download_button("Download customer-level predictions",pred.to_csv(index=False).encode("utf-8"),
                               file_name="uplift_predictions_test.csv",mime="text/csv")

# ---------------- Executive notes ----------------
with st.expander("Notes, assumptions and interpretation"):
    st.markdown(
        """
        **Campaign performance**
        - Conversion and lift are calculated from observed Treatment and Control purchase outcomes.
        - Training and Test results are shown separately. The combined view is descriptive.
        - The source files do not document the treatment assignment mechanism or split procedure. The observed differences should therefore not be presented as definitive causal proof.

        **Targeting opportunity**
        - Customer prioritization uses model-estimated uplift: predicted purchase probability under Treatment minus predicted probability under Control.
        - Estimated additional purchases are model-based scenarios, not observed incremental purchases at the individual level.
        - Product price and promotion cost come from the original case description. Contribution margin is an editable planning assumption.
        - Other operating costs and prediction uncertainty are not included.
        """
    )

st.markdown("<hr><div class='footnote' style='text-align:center;'>STARBUCKS PROMOTIONAL CAMPAIGN · MANAGEMENT DASHBOARD · BUSINESS ANALYTICS PORTFOLIO</div>",unsafe_allow_html=True)
