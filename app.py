import asyncio
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from ai.assistant import QuantLensAssistant


ICON = Path(__file__).with_name("quantlens.svg")
SUGGESTIONS = {
    "**BBCA** · Harga terakhir": "Berapa harga saham BBCA terakhir?",
    "**BBRI** · Kinerja 6 bulan": "Analisis kinerja BBRI selama 6 bulan.",
    "**TLKM** · Risiko historis": "Berapa risiko historis saham TLKM?",
    "**BBCA dan BMRI** · Perbandingan": "Bandingkan saham BBCA dan BMRI.",
}
PERIODS = {
    "1mo": "1 bulan", "3mo": "3 bulan", "6mo": "6 bulan",
    "1y": "1 tahun", "2y": "2 tahun", "5y": "5 tahun",
}


def format_date(value):
    months = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
    day = date.fromisoformat(value)
    return f"{day.day} {months[day.month - 1]} {day.year}"


def number(value):
    return f"{value:,.2f}".translate(str.maketrans(",.", ".,")).removesuffix(",00")


def render_comparison(result):
    columns = {}
    for ticker, stock in result["comparison"].items():
        metrics = stock["performance"]
        columns[ticker.removesuffix(".JK")] = {
            "Periode data": f'{format_date(stock["start_date"])} – {format_date(stock["end_date"])}',
            "Penutupan terakhir": f'Rp{number(metrics["latest_price"])}',
            "Imbal hasil periode": f'{number(metrics["period_return_pct"])}%',
            "Volatilitas tahunan": f'{number(stock["annualized_volatility_pct"])}%',
            "Penurunan maksimum": f'{number(stock["maximum_drawdown_pct"])}%',
        }
    st.subheader(f'Perbandingan saham · {PERIODS[result["period"]]}')
    st.table(pd.DataFrame(columns))
    st.caption(f'Sumber data · {result["source"]}')


def render_results(trace):
    for item in trace:
        result = item["result"]
        if not isinstance(result, dict) or result.get("status") != "success":
            st.warning("Data gagal diambil. Periksa kode saham dan periode, lalu coba lagi.")
            continue
        if item["tool"] == "compare_stocks":
            render_comparison(result)
            continue

        ticker = result["ticker"].removesuffix(".JK")
        if item["tool"] == "get_stock_price":
            st.metric(f"{ticker} · Harga penutupan", f'Rp{number(result["close"])}')
        if "date" in result:
            dates = format_date(result["date"])
        else:
            dates = f'{format_date(result["start_date"])} – {format_date(result["end_date"])}'
        st.caption(f'{ticker} · {dates} · {result["source"]}')


def render_answer(message):
    trace = message.get("tool_trace", [])
    render_results(trace)
    st.markdown(message["content"])
    if trace:
        with st.expander("Detail pengambilan data"):
            for item in trace:
                st.code(item["tool"], language=None)
                st.json({"parameter": item["arguments"], "hasil": item["result"]})


st.set_page_config(
    page_title="QuantLens",
    page_icon=ICON,
    layout="centered",
    initial_sidebar_state="expanded",
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "assistant" not in st.session_state:
    st.session_state.assistant = QuantLensAssistant()

assistant = st.session_state.assistant
messages = st.session_state.messages

with st.sidebar:
    with st.container(horizontal=True, vertical_alignment="center"):
        st.image(str(ICON), width=32)
        st.subheader("QuantLens")
    if st.button("Riset baru", width="stretch", type="primary"):
        messages.clear()
        assistant.tool_trace = []
        st.rerun()
    st.divider()
    with st.expander("Tentang aplikasi"):
        st.write("Pasar · Bursa Efek Indonesia")
        st.write("Sumber data · Yahoo Finance")
        st.write(f"Model · {assistant.llm.model}")
        st.write("Layanan model · Ollama")
        st.write("Protokol data · MCP")
        st.caption("QuantLens v0.1.0 · AI Systems Capstone")
    st.caption(
        "Untuk riset, bukan rekomendasi investasi. "
        "Kinerja historis tidak menjamin hasil di masa depan."
    )

st.title("Riset saham Indonesia")

for message in messages:
    if message["role"] == "user":
        with st.container(border=True):
            st.write(message["content"])
    else:
        render_answer(message)
        st.divider()

placeholder = "Cari harga, bandingkan saham, atau tanyakan kinerja emiten…"
if messages:
    prompt = st.chat_input(placeholder)
else:
    with st.container():
        prompt = st.chat_input(placeholder)
    st.space("small")
    st.caption("Contoh riset")
    columns = st.columns(2)
    for index, (label, question) in enumerate(SUGGESTIONS.items()):
        if columns[index % 2].button(label, width="stretch"):
            prompt = question

if prompt and prompt.strip():
    with st.container(border=True):
        st.write(prompt)
    with st.spinner("Menyiapkan hasil riset…"):
        try:
            answer = asyncio.run(assistant.ask(prompt, history=messages))
        except Exception:
            answer = "Riset terhenti karena kesalahan aplikasi. Coba lagi."
    messages.extend([
        {"role": "user", "content": prompt},
        {"role": "assistant", "content": answer, "tool_trace": list(assistant.tool_trace)},
    ])
    st.rerun()
