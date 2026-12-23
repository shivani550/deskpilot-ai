"""DeskPilot AI — employee workspace. Run from the project root with Streamlit."""

import re
import tempfile
from pathlib import Path

import streamlit as st

from authentication import authenticate_employee
from agent import graph
from guardrails import redact_pii
from speech_to_text import transcribe_audio
from text_to_speech import synthesize_speech
from icons import brand_lockup, icon, logo, widget_icon


st.set_page_config(
    page_title="DeskPilot AI | Employee Workspace",
    page_icon=":material/arrow_forward:",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
MAX_AUDIO_BYTES = 10 * 1024 * 1024

# Streamlit preserves session_state across widget-triggered reruns.
# The authenticated employee ID is always set by authenticate_employee,
# never by a question or an employee ID supplied by the browser.
DEFAULTS = {
    "employee_id": None,
    "messages": [],
    "history": [],
    "pending_question": None,
    "pending_voice": False,
    "voice_enabled": False,
    "transcript": "",
    "audio_key": 0,
}

# Each shortcut uses the exact same graph as typed and spoken questions.
SHORTCUTS = [
    ("calendar", "Leave balance", "Check your remaining days",
     "How many leaves do I have remaining?"),
    ("book", "HR policies", "Explore company leave rules",
     "What is the company leave policy?"),
    ("laptop", "Assigned equipment", "View your IT assets",
     "What IT equipment has been assigned to me?"),
    ("lock", "Password reset", "Find the reset process",
     "What is the password reset policy?"),
]

ROUTE_LABELS = {
    "rag": "Company policy",
    "mcp": "Employee record",
    "hybrid": "Company policy + employee record",
    "blocked": "Security check",
    "clarify": "Clarification",
    "fallback": "Helpdesk guidance",
    "error": "Request failed",
}


def load_styles():
    """Load the dedicated stylesheet; no HTML from users is injected here."""
    css = (APP_DIR / "styles.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def init_state():
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, list) else value


def reset_voice():
    st.session_state.transcript = ""
    st.session_state.audio_key += 1


def new_chat():
    """Clear the conversation and recording without logging out."""
    st.session_state.messages = []
    st.session_state.history = []
    st.session_state.pending_question = None
    st.session_state.pending_voice = False
    reset_voice()


def sign_out():
    """Remove identity and all chat/voice information from this session."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def queue_question(question, spoken=False):
    question = question.strip()
    if question:
        st.session_state.pending_question = question
        st.session_state.pending_voice = spoken


def show_login():
    # The sidebar is not a navigation surface until the user is authenticated.
    st.markdown('<style>[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display:none!important}</style>',
                unsafe_allow_html=True)

    with st.container(key="login_shell"):
        left, right = st.columns([1.16, 1], gap="large")
        with left:
            st.markdown(
                '<section class="dp-login-hero">'
                f'{brand_lockup()}'
                '<div class="dp-login-art" aria-hidden="true">'
                '<div class="dp-orbit dp-orbit-one"></div>'
                '<div class="dp-orbit dp-orbit-two"></div>'
                '<div class="dp-orbit dp-orbit-three"></div>'
                f'<div class="dp-floating-logo">{logo()}</div></div>'
                '<div class="dp-login-copy">'
                '<h1>Work better.<br>Get help faster.</h1>'
                '<p>Personal employee support and company policies, '
                'in one intelligent workspace.</p>'
                '<div class="dp-login-foot">'
                f'{icon("shield", 19)}<span>Sign in to access your own employee records.</span>'
                '</div></div></section>',
                unsafe_allow_html=True,
            )
        with right:
            with st.container(key="login_panel"):
                st.markdown(
                    '<div class="dp-login-intro"><div class="dp-icon-tile">'
                    f'{icon("lock", 23)}</div>'
                    '<h2>Welcome back.</h2>'
                    '<p>Sign in to your NexaTech Solutions account.</p></div>',
                    unsafe_allow_html=True,
                )
                with st.form("login_form", clear_on_submit=True):
                    email = st.text_input("Work email", placeholder="you@nexatech.example")
                    password = st.text_input("Password", type="password",
                                             placeholder="Enter your password")
                    submitted = st.form_submit_button(
                        "Sign in", type="primary", icon=widget_icon("arrow"),
                        use_container_width=True,
                    )

                if submitted:
                    if not email.strip() or not password:
                        st.error("Enter your work email and password.")
                    else:
                        try:
                            with st.spinner("Signing in…"):
                                employee_id = authenticate_employee(email.strip(), password)
                        except Exception:
                            # Never show database credentials or internal traces in the UI.
                            st.error("Sign-in is temporarily unavailable. Please try again.")
                        else:
                            # Existing application contract: employee ID string on success.
                            if isinstance(employee_id, str) and re.fullmatch(r"E\d+", employee_id):
                                st.session_state.employee_id = employee_id
                                new_chat()
                                st.rerun()
                            else:
                                st.error("Invalid email or password.")

                st.caption("Use the demo account credentials created in your local database.")


def ask_agent(question):
    """Run the existing LangGraph pipeline with the authenticated identity."""
    initial_state = {
        "question": question,
        "route": "",
        "answer": "",
        "employee_id": st.session_state.employee_id,
        "allowed": False,
        "block_reason": "",
        "sanitized_question": "",
        "pii_detected": False,
        "pii_types": [],
        "history": st.session_state.history[-6:],
        "standalone_question": "",
    }
    return graph.invoke(initial_state)


def sanitize_text(text):
    """Reuse the existing PII sanitizer for visible chat and spoken replies."""
    result = redact_pii(text)
    return result["sanitized_question"]


def process_recording(recording):
    """Write a temporary WAV for Faster Whisper; remove it after transcription."""
    with tempfile.TemporaryDirectory() as temp_dir:
        audio_path = Path(temp_dir) / "recording.wav"
        audio_path.write_bytes(recording.getvalue())
        return transcribe_audio(str(audio_path))


def generate_voice_reply(answer):
    """Create Piper WAV bytes from the same sanitized response shown in chat."""
    with tempfile.TemporaryDirectory() as temp_dir:
        output_path = Path(temp_dir) / "reply.wav"
        synthesize_speech(answer, str(output_path))
        return output_path.read_bytes()


def handle_question(question, spoken=False):
    """Single execution path for keyboard, suggested questions and voice."""
    try:
        # Store only the sanitized display text. Keep the original question
        # for graph authorization and employee-ID matching.
        visible_question = sanitize_text(question)
    except Exception:
        st.error("The privacy check failed. Your question was not sent.")
        return

    st.session_state.messages.append({"role": "user", "content": visible_question})

    try:
        with st.spinner("DeskPilot is checking your request…"):
            result = ask_agent(question)
            raw_answer = result.get("answer") or "I couldn't find an answer to that request."
            if not isinstance(raw_answer, str):
                raise TypeError("Expected a text answer.")
            # Defense in depth at the presentation boundary, including TTS.
            answer = sanitize_text(raw_answer)

            # Save only sanitized questions that passed input validation.
            if result.get("allowed", False):
                st.session_state.history.append({
                    "role": "user",
                    "content": result["sanitized_question"],
                })
                st.session_state.history = st.session_state.history[-6:]
    except Exception:
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Something went wrong while processing your request. Please try again.",
            "route": "error",
            "pii_detected": False,
            "audio": None,
        })
        return

    message = {
        "role": "assistant",
        "content": answer,
        "route": result.get("route", ""),
        "pii_detected": bool(result.get("pii_detected")),
        "output_redacted": answer != raw_answer,
        "audio": None,
    }
    if spoken or st.session_state.voice_enabled:
        try:
            with st.spinner("Preparing your spoken reply…"):
                message["audio"] = generate_voice_reply(answer)
        except Exception:
            # Text remains available even if the local speech model fails.
            message["voice_error"] = True

    st.session_state.messages.append(message)


def show_sidebar():
    with st.sidebar:
        st.markdown(brand_lockup(), unsafe_allow_html=True)
        st.button("New conversation", key="new_chat", icon=widget_icon("plus"),
                  type="primary", use_container_width=True, on_click=new_chat)

        st.markdown('<div class="dp-nav-label">Quick access</div>', unsafe_allow_html=True)
        for name, label, _, question in SHORTCUTS:
            st.button(label, key=f"nav_{name}", icon=widget_icon(name),
                      use_container_width=True, on_click=queue_question, args=(question,))

        st.markdown('<div class="dp-sidebar-rule"></div>', unsafe_allow_html=True)
        st.markdown('<div class="dp-nav-label">Voice settings</div>', unsafe_allow_html=True)
        st.toggle("Speak typed replies", key="voice_enabled",
                  help="Also generate spoken replies for typed and suggested questions.")
        st.caption("Record a question in the workspace and review its transcript before sending.")

        st.markdown(
            '<div class="dp-sidebar-rule"></div>'
            '<div class="dp-account"><div class="dp-account-icon">'
            f'{icon("user", 22)}</div><div><strong>Signed in</strong>'
            '<small>Employee account</small></div></div>',
            unsafe_allow_html=True,
        )
        # Do not display unsanitized account identifiers in custom HTML.
        st.button("Sign out", icon=widget_icon("logout"), key="signout",
                  use_container_width=True, on_click=sign_out)


def show_header():
    st.markdown(
        '<div class="dp-header"><div>'
        '<div class="dp-header-kicker">NexaTech Solutions</div>'
        '<h1>Employee helpdesk</h1></div>'
        '<div class="dp-header-status">'
        f'{icon("shield", 17)}<span>Signed-in workspace</span></div></div>',
        unsafe_allow_html=True,
    )


def show_welcome():
    st.markdown(
        '<section class="dp-welcome">'
        '<div class="dp-hero-content"><div class="dp-hero-heading">'
        'What can I help<br class="dp-desktop-break"> you with today?</div>'
        '<p>Ask about company policies, your leave balance or IT equipment.</p></div>'
        '<div class="dp-hero-art" aria-hidden="true">'
        '<div class="dp-orbit dp-orbit-one"></div>'
        '<div class="dp-orbit dp-orbit-two"></div>'
        f'<div class="dp-floating-logo">{logo()}</div></div></section>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="dp-section-title">Start with a question</div>', unsafe_allow_html=True)

    # Real buttons inside cards (keyboard accessible, no simulated controls).
    columns = st.columns(2, gap="small")
    for i, (name, title, subtitle, question) in enumerate(SHORTCUTS):
        with columns[i % 2]:
            with st.container(key=f"suggestion_{i}"):
                st.markdown(
                    f'<div class="dp-card-head"><div class="dp-icon-tile is-{name}">'
                    f'{icon(name, 23)}</div></div>',
                    unsafe_allow_html=True,
                )
                st.button(title, key=f"card_{name}", icon=widget_icon("arrow"),
                          use_container_width=True, on_click=queue_question, args=(question,))
                st.markdown(f'<div class="dp-card-subtitle">{subtitle}</div>',
                            unsafe_allow_html=True)


def show_messages():
    for message in st.session_state.messages:
        is_user = message["role"] == "user"
        avatar = widget_icon("user") if is_user else widget_icon("arrow")
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown("**You**" if is_user else "**DeskPilot AI**")
            # User/model content is rendered by Streamlit with HTML disabled.
            if is_user:
                st.text(message["content"])
            else:
                st.markdown(message["content"], unsafe_allow_html=False)
                route = ROUTE_LABELS.get(message.get("route"))
                if route:
                    st.caption(route)
                if message.get("pii_detected") or message.get("output_redacted"):
                    st.caption("Personal identifiers detected and handled by privacy checks.")
                if message.get("audio"):
                    st.audio(message["audio"], format="audio/wav")
                if message.get("voice_error"):
                    st.caption("Spoken reply unavailable. The text answer is shown above.")


def show_voice_input():
    with st.expander("Ask with your voice", icon=widget_icon("mic"), expanded=False):
        st.caption("Record a short question, transcribe it, then review the text before sending.")
        # Changing audio_key resets both the recorder and its review field.
        audio = st.audio_input("Record your question", key=f"recording_{st.session_state.audio_key}")

        if st.button("Transcribe recording", icon=widget_icon("mic"),
                     key="transcribe", disabled=audio is None, use_container_width=True):
            if audio.size > MAX_AUDIO_BYTES:
                st.warning("Please record a shorter question (10 MB maximum).")
            else:
                try:
                    with st.spinner("Transcribing locally…"):
                        transcript = process_recording(audio)
                    if not isinstance(transcript, str) or not transcript.strip():
                        st.warning("No speech detected. Try recording again.")
                    else:
                        st.session_state.transcript = transcript
                        # The review widget is created below, so it can be updated here.
                        st.session_state[f"review_{st.session_state.audio_key}"] = transcript
                except Exception:
                    st.error("Transcription failed. Please try again.")

        if st.session_state.transcript:
            review_key = f"review_{st.session_state.audio_key}"
            with st.form("voice_review"):
                question = st.text_area("Review transcript", key=review_key)
                if st.form_submit_button("Send question", type="primary",
                                         icon=widget_icon("send"), use_container_width=True):
                    if question.strip():
                        queue_question(question, spoken=True)
                        reset_voice()
                        st.rerun()
                    else:
                        st.warning("Please enter a question.")

        if audio is not None or st.session_state.transcript:
            if st.button("Clear recording", key="clear_voice", icon=widget_icon("refresh")):
                reset_voice()
                st.rerun()


def show_dashboard():
    show_sidebar()
    show_header()

    with st.container(key="conversation"):
        if st.session_state.messages:
            show_messages()
        else:
            show_welcome()

        show_voice_input()
        typed = st.chat_input("Ask a question about HR or IT…", key="chat_prompt")
        if typed:
            queue_question(typed)

        st.markdown(
            '<div class="dp-footer">Company policies with sources · Personal records require authorization</div>',
            unsafe_allow_html=True,
        )

    # Consume each queued question once. No bypass of graph guardrails.
    if st.session_state.pending_question is not None:
        question = st.session_state.pending_question
        spoken = st.session_state.pending_voice
        st.session_state.pending_question = None
        st.session_state.pending_voice = False
        handle_question(question, spoken=spoken)
        st.rerun()


load_styles()
init_state()

if st.session_state.employee_id is None:
    show_login()
else:
    show_dashboard()
