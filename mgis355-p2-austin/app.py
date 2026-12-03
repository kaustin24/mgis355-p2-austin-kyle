import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path

TEAL, AMBER, INK, MUTED, RULE = "#0F8DA6", "#E09A20", "#2E4752", "#6E8892", "#DCE7EB"
plt.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": RULE, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.labelcolor": INK, "font.size": 10,
})

HERE = Path(__file__).parent          # relative paths, so the app runs on any machine
MODEL_PATH = HERE / "model.joblib"
REVIEW_GAP = 200                      # a miss bigger than this (€) would change the listed price

st.set_page_config(page_title="Laptop list-price check", layout="wide")


# ---------------------------------------------------------------- model
@st.cache_resource
def load_model(path=MODEL_PATH):
    return joblib.load(path)


bundle = load_model()
model, columns, allowed = bundle["model"], bundle["columns"], bundle["allowed"]
metrics, by_band, test_results = bundle["metrics"], bundle["by_band"], bundle["test_results"]
train_specs = bundle["train_specs"]

model_mae = metrics["Random forest"]["MAE"]
mean_mae = metrics["Baseline: mean price"]["MAE"]
rule_mae = metrics["Baseline: brand + status median"]["MAE"]
within_gap = (test_results["Miss"] <= REVIEW_GAP).mean()


def predict_price(case):
    """One laptop's specs -> predicted list price, using the same encoding as the notebook."""
    row = pd.get_dummies(pd.DataFrame([case]), dtype=int)
    row = row.reindex(columns=columns, fill_value=0)
    return float(model.predict(row)[0])


def band_of(price):
    edges = [0, 700, 1200, 2000, np.inf]
    return pd.cut([price], bins=edges, labels=list(by_band["Price band"]))[0]


# ---------------------------------------------------------------- inputs (only values the model was trained on)
st.sidebar.header("Laptop specs")
status = st.sidebar.radio("Condition", allowed["Status"], horizontal=True)
brand = st.sidebar.selectbox("Brand", allowed["Brand"], index=allowed["Brand"].index("HP"),
                             help="Brands with fewer than 5 laptops in training are grouped as 'Other'.")
cpu = st.sidebar.selectbox("Processor", allowed["CPU"], index=allowed["CPU"].index("Intel Core i5"))
gpu = st.sidebar.selectbox("Graphics", allowed["GPU"], index=allowed["GPU"].index("Integrated"),
                           help="'Integrated' = no separate graphics card listed.")
ram = st.sidebar.select_slider("RAM (GB)", allowed["RAM"], value=16)
storage = st.sidebar.select_slider("Storage (GB)", allowed["Storage"], value=512)
storage_type = st.sidebar.radio("Storage type", allowed["Storage type"], horizontal=True)
screen = st.sidebar.select_slider("Screen (inches)", allowed["Screen"], value=15.6)
touch = st.sidebar.radio("Touchscreen", allowed["Touch"], horizontal=True)

case = {"RAM": ram, "Storage": storage, "Screen": screen, "Status": status, "Brand": brand,
        "CPU": cpu, "Storage type": storage_type, "GPU": gpu, "Touch": touch}
pred = predict_price(case)
band = band_of(pred)
band_row = by_band[by_band["Price band"] == band].iloc[0]
typical_miss = band_row["MAE"]

# flag spec combinations the model never saw in training (e.g. a top-end GPU with very little RAM)
unusual = []
for col, val in [("GPU", gpu), ("CPU", cpu)]:
    same = train_specs[train_specs[col] == val]
    for spec, unit in [("RAM", "GB RAM"), ("Storage", "GB storage")]:
        lo, hi = same[spec].min(), same[spec].max()
        if not lo <= case[spec] <= hi:
            unusual.append(f"training laptops with {val} had {lo:,}–{hi:,} {unit}")

# ---------------------------------------------------------------- headline
st.title("What should this laptop list for?")
st.caption("For a pricing analyst at an IT reseller: get a suggested list price for a new or refurbished "
           "laptop from its specs, and see when a planned price is far enough off to review.")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Suggested list price", f"€{pred:,.0f}")
k2.metric("Typical miss at this price", f"± €{typical_miss:,.0f}",
          help=f"Average miss on test laptops priced {band}.")
k3.metric("Working range", f"€{max(pred - typical_miss, 0):,.0f} – €{pred + typical_miss:,.0f}")
k4.metric("Test laptops priced within €200", f"{within_gap:.0%}",
          help="Share of the 618 held-out test laptops the model priced within €200 of the real price.")

# ---------------------------------------------------------------- tabs
tab1, tab2, tab3 = st.tabs(["Price check", "How good is it?", "When not to trust it"])

with tab1:
    if unusual:
        st.error("**Unusual combination — don't rely on this price.** The model never saw these specs together: "
                 + "; ".join(unusual) + ".")
    planned = st.number_input("Your planned list price (€)", min_value=0, max_value=10000,
                              value=int(round(pred, -1)), step=10)
    gap = planned - pred
    if abs(gap) > REVIEW_GAP:
        direction = "above" if gap > 0 else "below"
        risk = "it may sit unsold" if gap > 0 else "you may be giving away margin"
        st.warning(f"**Review this listing.** Your price is €{abs(gap):,.0f} {direction} the suggestion, "
                   f"more than the €{REVIEW_GAP} review limit, so {risk}.")
    else:
        st.success(f"**OK to list.** Your price is within €{REVIEW_GAP} of the suggestion "
                   f"({'+' if gap >= 0 else '−'}€{abs(gap):,.0f}).")

    # where this laptop sits among similar test laptops
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.hist(test_results["Final Price"].clip(upper=5000), bins=np.arange(0, 5100, 100), color=TEAL, alpha=0.6)
    ax.axvline(pred, color=AMBER, linewidth=2)
    ax.axvspan(max(pred - typical_miss, 0), pred + typical_miss, color=AMBER, alpha=0.15)
    ax.text(pred + 40, ax.get_ylim()[1] * 0.88, f"Suggested €{pred:,.0f}", color=AMBER, fontweight="bold")
    ax.set_xlabel("List price of the 618 test laptops (€, capped at €5,000)")
    ax.set_ylabel("Laptops")
    st.pyplot(fig)
    plt.close(fig)

with tab2:
    c1, c2, c3 = st.columns(3)
    c1.metric("Model: average miss", f"€{model_mae:,.0f}")
    c2.metric("Rule: brand + new/refurbished median", f"€{rule_mae:,.0f}",
              delta=f"model misses {1 - model_mae / rule_mae:.0%} less", delta_color="off")
    c3.metric("One average price for everything", f"€{mean_mae:,.0f}",
              delta=f"model misses {1 - model_mae / mean_mae:.0%} less", delta_color="off")

    left, right = st.columns(2)
    with left:
        names = ["One average price", "Brand + condition rule", "Linear regression", "Random forest (used)"]
        vals = [mean_mae, rule_mae, metrics["Linear regression"]["MAE"], model_mae]
        fig, ax = plt.subplots(figsize=(5.5, 3.2))
        bars = ax.barh(names, vals, color=[RULE, RULE, MUTED, TEAL])
        ax.bar_label(bars, labels=[f"€{v:,.0f}" for v in vals], padding=4, color=INK)
        ax.set_xlabel("Average miss on test laptops (€)")
        ax.invert_yaxis()
        st.pyplot(fig)
        plt.close(fig)
    with right:
        fig, ax = plt.subplots(figsize=(5.5, 3.2))
        bars = ax.bar(by_band["Price band"].astype(str), by_band["MAE"], color=TEAL)
        ax.bar_label(bars, labels=[f"€{v:,.0f}" for v in by_band["MAE"]], padding=3, color=INK)
        ax.set_ylabel("Average miss (€)")
        ax.set_xlabel("Real list price")
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("**Biggest misses on the test set**")
    worst = (test_results.nlargest(8, "Miss")[["Laptop", "Status", "Final Price", "Predicted", "Miss"]]
             .rename(columns={"Final Price": "Real price (€)", "Predicted": "Suggested (€)", "Miss": "Miss (€)"})
             .round(0))
    st.dataframe(worst, hide_index=True, use_container_width=True)

with tab3:
    seg = test_results.groupby("Status")["Miss"].mean()
    top = by_band.iloc[-1]
    st.markdown(
        f"- **Weakest segment: refurbished laptops.** Average miss €{seg['Refurbished']:,.0f}, against "
        f"€{seg['New']:,.0f} for new ones.\n"
        f"- **Expensive laptops miss by the most euros.** Above €2,000 the average miss is €{top['MAE']:,.0f}. "
        f"Review high-end gaming and workstation suggestions by hand.\n"
        f"- **Trained range:** RAM {min(allowed['RAM'])}–{max(allowed['RAM'])} GB, storage "
        f"{min(allowed['Storage'])}–{max(allowed['Storage']):,} GB, screens {min(allowed['Screen'])}–"
        f"{max(allowed['Screen'])} inches. The inputs only offer values the model has seen, and the app warns "
        f"when a combination (e.g. a top graphics card with little RAM) never appeared in training.\n"
        "- **Data:** 2,058 real retail listings (new and refurbished) from one Spanish store, PC Componentes, "
        "in euros, from a single snapshot. Prices elsewhere or at other times may differ.\n"
        "- **Assumption:** a laptop with no graphics card listed is treated as integrated graphics. "
        "A listing that left out its card would be underpriced.\n"
        "- **Do not use it for** second-hand or trade-in values. It learned retail list prices, "
        "not what used laptops resell for."
    )

# ---------------------------------------------------------------- summary
st.subheader("Summary")
st.markdown(
    f"A {status.lower()} {'other-brand' if brand == 'Other' else brand} laptop ({cpu}, {ram} GB RAM, "
    f"{storage:,} GB {storage_type}, {'integrated graphics' if gpu == 'Integrated' else gpu + ' graphics'}) "
    f"should list at about **€{pred:,.0f}**. "
    f"On test laptops priced {band}, the model missed by **€{typical_miss:,.0f}** on average "
    f"({band_row['MAE as % of price']:.0f}% of a typical price in that range), so treat "
    f"**€{max(pred - typical_miss, 0):,.0f} – €{pred + typical_miss:,.0f}** as the working range. "
    f"Your planned price of €{planned:,.0f} is "
    f"{'outside' if abs(gap) > REVIEW_GAP else 'inside'} the €{REVIEW_GAP} review limit."
)
