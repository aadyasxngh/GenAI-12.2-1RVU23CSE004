import streamlit as st
from tools2 import get_exchange_rates, get_stock_indices, get_country_info, COUNTRY_DATA
from agent2 import get_currency_and_market_info

st.set_page_config(page_title="Currency & Stock Market Agent", page_icon="💹", layout="wide")

st.title("💹 Currency & Stock Market Intelligence Agent")
st.write("Get real-time currency exchange rates, stock market indices, and exchange locations — powered by Gemini AI.")
st.divider()

# Country selector
country = st.selectbox(
    "🌍 Select a Country",
    options=list(COUNTRY_DATA.keys()),
    index=0
)

if st.button("🔍 Get Market Details", use_container_width=True):
    info = get_country_info(country)

    if not info:
        st.error("Country data not available.")
    else:
        currency_code = info["currency"]
        currency_name = info["currency_name"]

        with st.spinner(f"Fetching live data for {country}..."):
            exchange_rates = get_exchange_rates(currency_code)
            indices = get_stock_indices(country)

        # ── Row 1: Currency Info + Exchange Rates ──
        st.subheader(f"💰 Official Currency: {currency_name} ({currency_code})")
        st.divider()

        st.subheader(f"💱 Exchange Rates — 1 {currency_code} equals:")
        col1, col2, col3, col4 = st.columns(4)
        flags = {"USD": "🇺🇸", "INR": "🇮🇳", "GBP": "🇬🇧", "EUR": "🇪🇺"}
        cols = [col1, col2, col3, col4]
        for i, (target, value) in enumerate(exchange_rates.items()):
            if target != "error":
                cols[i].metric(
                    label=f"{flags.get(target, '')} {target}",
                    value=f"{value}" if value != "N/A" else "N/A"
                )

        st.divider()

        # ── Row 2: Stock Indices ──
        st.subheader(f"📈 Stock Market Indices — {country}")
        idx_cols = st.columns(len(indices))
        for i, (name, data) in enumerate(indices.items()):
            val = data["value"]
            change = data["change"]
            pct = data["change_pct"]
            arrow = "▲" if change >= 0 else "▼"
            color = "normal" if change >= 0 else "inverse"
            idx_cols[i].metric(
                label=f"📊 {name}",
                value=f"{val:,.2f}" if isinstance(val, float) else str(val),
                delta=f"{arrow} {abs(change):,.2f} ({pct}%)"
            )

        st.divider()

        # ── Row 3: Google Maps ──
        st.subheader(f"📍 Stock Exchange Location — {info['exchange']}")
        lat = info["lat"]
        lng = info["lng"]
        maps_url = f"https://www.google.com/maps?q={info['maps_query']}&output=embed"

        # Display map using iframe embed
        map_html = f"""
        <iframe
            width="100%"
            height="400"
            style="border:0; border-radius: 10px;"
            loading="lazy"
            allowfullscreen
            src="https://maps.google.com/maps?q={lat},{lng}&z=15&output=embed">
        </iframe>
        """
        st.components.v1.html(map_html, height=420)
        st.caption(f"📌 {info['exchange']} — Coordinates: {lat}, {lng}")

        st.divider()

        # ── Row 4: AI Summary ──
        st.subheader("🤖 AI Market Summary")
        with st.spinner("Generating AI analysis..."):
            rates_str = "\n".join([f"  1 {currency_code} = {v} {k}" for k, v in exchange_rates.items() if k != "error"])
            indices_str = "\n".join([
                f"  {name}: {d['value']} (Change: {d['change']} / {d['change_pct']}%)"
                for name, d in indices.items()
            ])
            summary = get_currency_and_market_info(country, f"{currency_name} ({currency_code})", rates_str, indices_str)
        st.markdown(summary)