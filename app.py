from datetime import datetime
import json
import os
from pathlib import Path

import autogen
import streamlit as st

from config.settings import get_llm_config
from main import (
    create_agent_team,
    create_group_chat,
    create_user_proxy,
    save_conversation,
)

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = PROJECT_DIR / "outputs"

AGENT_ACCENTS = {
    "User": ("🧑", "#38bdf8"),
    "Researcher": ("🔎", "#a78bfa"),
    "Coder": ("💻", "#34d399"),
    "Reviewer": ("🧐", "#fbbf24"),
}
DEFAULT_ACCENT = ("🤖", "#94a3b8")

CSS = """
<style>
.stApp {
    background: #0b1120;
    color: #e2e8f0;
}

header[data-testid="stHeader"] {
    background: #0b1120 !important;
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    height: 2.8rem;
}
header[data-testid="stHeader"] button,
header[data-testid="stHeader"] svg {
    color: #cbd5e1 !important;
    fill: #cbd5e1 !important;
}
footer { visibility: hidden; }

.block-container {
    padding-top: 3.1rem !important;
    padding-bottom: 2rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
    max-width: 100% !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0f172a !important;
    border-right: 1px solid rgba(148, 163, 184, 0.18);
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #e2e8f0 !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #94a3b8 !important;
}
section[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(30, 41, 59, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 9px;
    padding: 0.48rem 0.65rem;
    margin-bottom: 0.35rem;
    width: 100%;
}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(51, 65, 85, 0.85);
    border-color: #6366f1;
}

/* Typography */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp label {
    color: #f8fafc !important;
}
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li {
    color: #e2e8f0;
}
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p,
.stApp small {
    color: #94a3b8 !important;
}

/* Inline code only — keep fenced code blocks clean */
.stApp :not(pre) > code {
    color: #c4b5fd !important;
    background: rgba(139, 92, 246, 0.16) !important;
    border-radius: 5px;
    padding: 0.1rem 0.35rem;
    font-size: 0.88em;
}
.stApp pre {
    background: #020617 !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 10px !important;
}
.stApp pre code {
    color: #e2e8f0 !important;
    background: transparent !important;
    padding: 0 !important;
}

/* Alerts */
[data-testid="stAlert"] { border-radius: 10px !important; }
[data-testid="stAlert"] p,
[data-testid="stAlert"] li { color: #f8fafc !important; }

/* Buttons */
.stButton > button:not([kind="primary"]),
[data-testid="stDownloadButton"] > button {
    background: #1e293b !important;
    color: #f1f5f9 !important;
    border: 1px solid rgba(148, 163, 184, 0.3) !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}
.stButton > button:not([kind="primary"]):hover,
[data-testid="stDownloadButton"] > button:hover {
    background: #334155 !important;
    border-color: #818cf8 !important;
    color: #ffffff !important;
}
button[kind="primary"] {
    background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
}
button[kind="primary"]:hover { filter: brightness(1.08); }

/* Inputs */
textarea {
    background: #0f172a !important;
    color: #f8fafc !important;
    border: 1px solid rgba(148, 163, 184, 0.32) !important;
    border-radius: 10px !important;
}
textarea::placeholder { color: #64748b !important; }
[data-testid="stStatusWidget"],
[data-testid="stExpander"],
[data-testid="stExpander"] details {
    background: #0f172a !important;
    border: 1px solid rgba(148, 163, 184, 0.28) !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary:hover {
    background: #111827 !important;
    color: #f8fafc !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg,
[data-testid="stExpander"] [data-testid="stExpanderDetails"],
[data-testid="stExpander"] [data-testid="stExpanderDetails"] p {
    color: #f8fafc !important;
    fill: #f8fafc !important;
}
[data-testid="stStatusWidget"] p,
[data-testid="stStatusWidget"] span,
[data-testid="stStatusWidget"] svg {
    color: #f8fafc !important;
    fill: #f8fafc !important;
}

/* Header */
.pro-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
    background: linear-gradient(120deg, #111827 0%, #1e1b4b 60%, #0f172a 100%);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 14px;
    padding: 0.95rem 1.3rem;
    margin-bottom: 1rem;
}
.brand-wrap {
    display: flex;
    align-items: center;
    gap: 0.8rem;
}
.brand-logo {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.05rem;
    background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 100%);
    color: #ffffff;
    font-weight: 800;
    flex-shrink: 0;
}
.brand-title {
    font-size: 1.35rem;
    font-weight: 800;
    color: #f8fafc;
    line-height: 1.15;
    margin: 0;
}
.brand-sub {
    font-size: 0.8rem;
    color: #94a3b8;
    margin-top: 0.15rem;
}
.status-strip {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}
.status-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.28rem 0.72rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    color: #e2e8f0;
    background: rgba(15, 23, 42, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.25);
    white-space: nowrap;
}
.dot-green {
    width: 7px; height: 7px; border-radius: 50%;
    background: #34d399; display: inline-block;
}
.dot-red {
    width: 7px; height: 7px; border-radius: 50%;
    background: #f87171; display: inline-block;
}

/* Pipeline cards */
.pipe-card {
    background: #0f172a;
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 11px;
    padding: 0.7rem 0.85rem;
    height: 100%;
}
.pipe-step {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #94a3b8;
    margin-bottom: 0.18rem;
}
.pipe-name {
    font-size: 0.96rem;
    font-weight: 700;
    color: #f8fafc;
}
.pipe-desc {
    font-size: 0.78rem;
    color: #cbd5e1;
    margin-top: 0.15rem;
}

/* Metrics */
.metric-card {
    background: #0f172a;
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 11px;
    padding: 0.68rem 0.85rem;
    text-align: center;
}
.metric-label {
    font-size: 0.68rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.metric-value {
    font-size: 1.18rem;
    font-weight: 800;
    color: #f8fafc;
    margin-top: 0.16rem;
    word-break: break-word;
}

/* Message card header */
.agent-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 0 0.5rem 0.7rem;
    margin-bottom: 0.6rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
}
.agent-header-left {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}
.approved-pill {
    display: inline-block;
    padding: 0.14rem 0.6rem;
    border-radius: 999px;
    font-size: 0.68rem;
    font-weight: 700;
    color: #34d399;
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(52, 211, 153, 0.45);
}
.step-pill {
    font-size: 0.7rem;
    color: #94a3b8;
    font-weight: 600;
}
</style>
"""


def get_system_metadata():
    """Read live config, AutoGen version, agents, and max_round with zero API calls."""
    provider = os.getenv("LLM_PROVIDER", "gemini").upper()
    model = os.getenv("LLM_MODEL") or "Unset"
    autogen_version = getattr(autogen, "__version__", "unknown")

    config_ok = False
    config_error = None
    agents_info = []
    max_rounds = None

    try:
        llm_config = get_llm_config()
        researcher, coder, reviewer = create_agent_team(llm_config)
        user_proxy = create_user_proxy()
        manager = create_group_chat(user_proxy, researcher, coder, reviewer, llm_config)

        max_rounds = manager.groupchat.max_round
        for agent in manager.groupchat.agents:
            raw_msg = getattr(agent, "system_message", "") or ""
            first_line = next(
                (line.strip() for line in raw_msg.splitlines() if line.strip()),
                type(agent).__name__,
            )
            agents_info.append({"name": agent.name, "summary": first_line})
        config_ok = True
    except Exception as exc:
        config_error = str(exc)

    return {
        "provider": provider,
        "model": model,
        "autogen_version": autogen_version,
        "config_ok": config_ok,
        "config_error": config_error,
        "agents": agents_info,
        "max_rounds": max_rounds,
    }


def get_saved_sessions():
    if not OUTPUTS_DIR.exists():
        return []
    return sorted(OUTPUTS_DIR.glob("session_*.json"), reverse=True)


def format_session_time(path: Path) -> str:
    stem = path.stem.replace("session_", "")
    try:
        dt = datetime.strptime(stem, "%Y%m%d_%H%M%S")
        return dt.strftime("%b %d, %H:%M")
    except ValueError:
        return path.name


def extract_task_title(path: Path) -> str:
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not data:
            return ""
        first_msg = data[0].get("content", "")
        marker = "Complete the following development task:"
        if marker in first_msg:
            after = first_msg.split(marker, 1)[1].strip()
            line = after.split("\n", 1)[0].strip()
            return (line[:38] + "…") if len(line) > 38 else line
    except Exception:
        return ""
    return ""


def build_prompt(task: str) -> str:
    return f"""
Complete the following development task:

{task}

Follow this workflow:

1. Researcher analyzes the requirement and shares findings.
2. Coder creates the implementation.
3. Reviewer evaluates the implementation.
4. If improvements are required, Coder revises the work.
5. Reviewer checks the revised implementation.
6. Provide a final summary of the work.

The Reviewer should clearly state APPROVED
when the implementation meets the requirements.
"""


def render_header(meta):
    dot_class = "dot-green" if meta["config_ok"] else "dot-red"
    status_label = "Ready" if meta["config_ok"] else "Config Error"

    header_html = (
        '<div class="pro-header">'
        '<div class="brand-wrap">'
        '<div class="brand-logo">AI</div>'
        '<div>'
        '<div class="brand-title">Multi-Agent AI Assistant</div>'
        f'<div class="brand-sub">AutoGen v{meta["autogen_version"]}</div>'
        '</div>'
        '</div>'
        '<div class="status-strip">'
        f'<span class="status-chip"><span class="{dot_class}"></span>{status_label}</span>'
        '</div>'
        '</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)


def render_pipeline(agents_info):
    if not agents_info:
        return
    cols = st.columns(len(agents_info))
    for idx, (col, info) in enumerate(zip(cols, agents_info), start=1):
        icon, color = AGENT_ACCENTS.get(info["name"], DEFAULT_ACCENT)
        desc = info["summary"]
        if len(desc) > 58:
            desc = desc[:55] + "…"
        html = (
            f'<div class="pipe-card" style="border-top: 3px solid {color};">'
            f'<div class="pipe-step">STEP {idx}</div>'
            f'<div class="pipe-name">{icon} {info["name"]}</div>'
            f'<div class="pipe-desc">{desc}</div>'
            f'</div>'
        )
        with col:
            st.markdown(html, unsafe_allow_html=True)


def render_metrics(messages, saved_label: str):
    total = len(messages)
    unique_agents = len({m.get("name", "") for m in messages if m.get("name")})
    approved = any(
        m.get("name") == "Reviewer" and "APPROVED" in m.get("content", "").upper()
        for m in messages
    )
    status_text = "APPROVED" if approved else "COMPLETED"
    status_color = "#34d399" if approved else "#38bdf8"

    cards = [
        ("Turns", str(total), "#f8fafc", "1.18rem"),
        ("Agents", str(unique_agents), "#c4b5fd", "1.18rem"),
        ("Status", status_text, status_color, "1.05rem"),
        ("File", saved_label, "#cbd5e1", "0.8rem"),
    ]
    cols = st.columns(len(cards))
    for col, (label, value, color, size) in zip(cols, cards):
        html = (
            f'<div class="metric-card">'
            f'<div class="metric-label">{label}</div>'
            f'<div class="metric-value" style="color: {color}; font-size: {size};">{value}</div>'
            f'</div>'
        )
        with col:
            st.markdown(html, unsafe_allow_html=True)


def render_chat_history(messages):
    for idx, msg in enumerate(messages, start=1):
        name = msg.get("name", "Agent")
        content = msg.get("content", "")
        icon, color = AGENT_ACCENTS.get(name, DEFAULT_ACCENT)
        is_approved = name == "Reviewer" and "APPROVED" in content.upper()
        approved_html = '<span class="approved-pill">✓ APPROVED</span>' if is_approved else ""

        header_html = (
            f'<div class="agent-header" style="border-left: 4px solid {color};">'
            f'<div class="agent-header-left">'
            f'<span style="font-size: 1.15rem;">{icon}</span>'
            f'<span style="font-weight: 800; font-size: 1rem; color: #f8fafc;">{name}</span>'
            f'{approved_html}'
            f'</div>'
            f'<span class="step-pill">TURN {idx}</span>'
            f'</div>'
        )

        with st.container(border=True):
            st.markdown(header_html, unsafe_allow_html=True)
            st.markdown(content)


def main():
    st.set_page_config(
        page_title="Multi-Agent AI Assistant",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CSS, unsafe_allow_html=True)

    meta = get_system_metadata()
    saved_files = get_saved_sessions()

    # Sidebar: only New Run + real Saved Sessions from outputs/
    with st.sidebar:
        st.markdown("### Saved Sessions")
        st.caption(f"{len(saved_files)} saved in `outputs/`")

        options = ["✨ New Run"]
        label_to_path = {}
        for path in saved_files:
            ts = format_session_time(path)
            task_hint = extract_task_title(path)
            label = f"{task_hint or path.name}  \n{ts}"
            options.append(label)
            label_to_path[label] = path

        selected_label = st.radio(
            "Navigation",
            options,
            label_visibility="collapsed",
        )
        selected_file = label_to_path.get(selected_label)

    # Header + Pipeline
    render_header(meta)

    if not meta["config_ok"]:
        st.error(f"Configuration error in `.env`: {meta['config_error']}")

    render_pipeline(meta["agents"])
    st.write("")

    # Saved session viewer
    if selected_file is not None:
        try:
            with selected_file.open("r", encoding="utf-8") as file:
                history = json.load(file)
            render_metrics(history, selected_file.name)
            st.write("")
            st.download_button(
                label="⬇️ Download JSON",
                data=json.dumps(history, indent=4, ensure_ascii=False, default=str),
                file_name=selected_file.name,
                mime="application/json",
            )
            st.write("")
            render_chat_history(history)
        except Exception as exc:
            st.error(f"Could not read saved session: {exc}")
        return

    # New run input
    with st.container(border=True):
        task = st.text_area(
            "Development Requirement",
            placeholder="Describe what you want to build…",
            height=120,
        )
        run_clicked = st.button(
            "🚀 Run AI Team",
            type="primary",
            disabled=not meta["config_ok"],
        )

    if run_clicked:
        if not task.strip():
            st.warning("Please enter a development requirement.")
            return

        with st.status("Running agents…", expanded=True) as status:
            try:
                llm_config = get_llm_config()
                researcher, coder, reviewer = create_agent_team(llm_config)
                user_proxy = create_user_proxy()
                manager = create_group_chat(
                    user_proxy,
                    researcher,
                    coder,
                    reviewer,
                    llm_config,
                )
                result = user_proxy.initiate_chat(
                    manager,
                    message=build_prompt(task.strip()),
                )
                output_file = save_conversation(result.chat_history)
                status.update(label="Completed", state="complete", expanded=False)
            except Exception as exc:
                status.update(label="Failed", state="error", expanded=True)
                st.error(f"Error while running agents: {exc}")
                return

        st.session_state["last_history"] = result.chat_history
        st.session_state["last_output_file"] = str(output_file)
        st.rerun()

    if "last_history" in st.session_state:
        output_file = Path(st.session_state.get("last_output_file", "session.json"))
        st.divider()
        render_metrics(st.session_state["last_history"], output_file.name)
        st.write("")
        st.download_button(
            label="⬇️ Download JSON",
            data=json.dumps(
                st.session_state["last_history"],
                indent=4,
                ensure_ascii=False,
                default=str,
            ),
            file_name=output_file.name,
            mime="application/json",
        )
        st.write("")
        render_chat_history(st.session_state["last_history"])


if __name__ == "__main__":
    main()
