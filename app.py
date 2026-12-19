import asyncio

import streamlit as st

from ai.assistant import QuantLensAssistant


st.set_page_config(
    page_title="QuantLens",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Session state initialization

if "messages" not in st.session_state:
    st.session_state.messages = []

if "assistant" not in st.session_state:
    st.session_state.assistant = QuantLensAssistant()


assistant = st.session_state.assistant


# Sidebar

with st.sidebar:

    st.title("📈 QuantLens")

    st.caption(
        "AI-powered Financial Research Assistant"
    )

    st.divider()

    if st.button(
        "＋ New Research",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    st.subheader("System Information")

    st.markdown(
        f"**Model:** `{assistant.llm.model}`"
    )

    st.markdown("**Runtime:** Ollama")
    st.markdown("**Market:** Indonesia (IDX)")
    st.markdown("**Protocol:** MCP")
    st.markdown("**Data Source:** Yahoo Finance")

    st.divider()

    st.subheader("Research Capabilities")

    st.markdown("""
    - Stock Price
    - Historical Performance
    - Risk Analysis
    - Technical Indicators
    - Stock Comparison
    """)

    st.divider()

    st.caption(
        "QuantLens v0.1.0 — AI Systems Capstone"
    )


# Main header

st.title("QuantLens")

st.markdown(
    "### Indonesian Stock Market Research Assistant"
)

st.caption(
    "Explore financial data, historical performance, "
    "risk, and technical indicators through AI."
)


# Tool trace renderer

def render_tool_trace(trace):

    if not trace:
        return

    with st.expander(
        f"MCP Tool Execution ({len(trace)})",
        expanded=False
    ):

        for item in trace:

            result = item.get("result", {})

            if (
                isinstance(result, dict)
                and result.get("status") == "success"
            ):
                st.success(item["tool"])

            else:
                st.warning(item["tool"])

            st.markdown("**Arguments**")

            st.json(item["arguments"])

            st.markdown("**Tool Result**")

            st.json(result)

            st.divider()


# Conversation history

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            render_tool_trace(
                message.get("tool_trace", [])
            )


# Suggested questions

selected_prompt = None

if not st.session_state.messages:

    st.subheader("Start your research")

    suggestions = [
        "Berapa harga saham BBCA terakhir?",
        "Analisis performa BBRI selama 6 bulan.",
        "Berapa risiko historis saham TLKM?",
        "Bandingkan saham BBCA dan BMRI."
    ]

    columns = st.columns(2)

    for index, suggestion in enumerate(suggestions):

        with columns[index % 2]:

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):
                selected_prompt = suggestion


# Chat input

user_input = st.chat_input(
    "Ask QuantLens about Indonesian stocks..."
)

prompt = user_input or selected_prompt


# Process user question

if prompt:

    history = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in st.session_state.messages
    ]

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        trace = []

        with st.spinner(
            "QuantLens is researching..."
        ):

            try:

                answer = asyncio.run(
                    assistant.ask(
                        prompt,
                        history=history
                    )
                )

                trace = list(
                    assistant.tool_trace
                )

            except Exception:

                answer = (
                    "QuantLens could not complete "
                    "the request. Please check "
                    "the Ollama connection and "
                    "try again."
                )

        st.markdown(answer)

        render_tool_trace(trace)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "tool_trace": trace
    })

    st.rerun()


# Footer

st.divider()

st.caption(
    "QuantLens is a financial research assistant, "
    "not a licensed financial advisor. "
    "Historical performance does not guarantee "
    "future results."
)