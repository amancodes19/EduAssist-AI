"""EduAssist AI Streamlit application."""

from __future__ import annotations

import logging
from datetime import date

import streamlit as st

from utils.ai import AIServiceError
from utils.auth import authenticate_user, register_user
from utils.chatbot import ask_ai
from utils.database import (
    DatabaseError,
    clear_chat_history,
    create_database,
    get_chat_exchanges,
    get_chat_messages,
    save_chat_exchange,
)
from utils.pdf_export import create_pdf
from utils.pdf_reader import summarize_pdf
from utils.prompts import generate_notes
from utils.quiz_generator import generate_quiz
from utils.study_planner import generate_study_plan


LOGGER = logging.getLogger(__name__)
st.set_page_config(page_title="EduAssist AI", page_icon="🎓", layout="wide")


def initialise_session_state() -> None:
    defaults = {
        "logged_in": False,
        "username": "",
        "messages": [],
        "history_username": None,
        "notes_result": None,
        "quiz_result": None,
        "pdf_summary": None,
        "planner_result": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def show_operation_error(error: Exception) -> None:
    if isinstance(error, (AIServiceError, DatabaseError, ValueError)):
        st.error(str(error))
        return
    LOGGER.exception("Unexpected application error", exc_info=error)
    st.error("Something unexpected went wrong. Please try again.")


def log_out() -> None:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.messages = []
    st.session_state.history_username = None
    st.rerun()


def render_authentication() -> None:
    st.header("Welcome to EduAssist AI")
    st.caption("Sign in to save your chat history and use the study tools.")
    choice = st.sidebar.radio("Account", ["Login", "Create account"], key="auth_choice")
    if choice == "Create account":
        with st.form("register_form", clear_on_submit=True):
            username = st.text_input("Username", key="register_username")
            password = st.text_input("Password", type="password", key="register_password")
            submitted = st.form_submit_button("Create account")
        if submitted:
            try:
                if register_user(username, password):
                    st.success("Account created. You can now log in.")
                else:
                    st.error("That username is already in use.")
            except Exception as error:
                show_operation_error(error)
        return

    with st.form("login_form", clear_on_submit=True):
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        try:
            authenticated_username = authenticate_user(username, password)
            if authenticated_username:
                st.session_state.logged_in = True
                st.session_state.username = authenticated_username
                st.session_state.messages = []
                st.session_state.history_username = None
                st.rerun()
            st.error("Invalid username or password.")
        except Exception as error:
            show_operation_error(error)


def load_user_history() -> None:
    if st.session_state.history_username == st.session_state.username:
        return
    try:
        st.session_state.messages = get_chat_messages(st.session_state.username)
        st.session_state.history_username = st.session_state.username
    except DatabaseError as error:
        st.session_state.messages = []
        st.session_state.history_username = st.session_state.username
        show_operation_error(error)


def render_ask_ai() -> None:
    st.header("Ask AI")
    st.caption("Ask a study question. Recent saved conversations are included as context.")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    prompt = st.chat_input("Ask a question", key="chat_prompt")
    if not prompt:
        return
    with st.chat_message("user"):
        st.markdown(prompt)
    try:
        with st.spinner("Thinking…"):
            answer = ask_ai(prompt, st.session_state.messages)
        with st.chat_message("assistant"):
            st.markdown(answer)
        st.session_state.messages.extend(
            [{"role": "user", "content": prompt}, {"role": "assistant", "content": answer}]
        )
        try:
            save_chat_exchange(st.session_state.username, prompt, answer)
        except DatabaseError as error:
            st.warning(str(error))
    except Exception as error:
        show_operation_error(error)


def render_notes() -> None:
    st.header("Notes Generator")
    with st.form("notes_form"):
        topic = st.text_input("Topic", key="notes_topic")
        submitted = st.form_submit_button("Generate notes")
    if submitted:
        try:
            with st.spinner("Generating notes…"):
                st.session_state.notes_result = generate_notes(topic)
        except Exception as error:
            show_operation_error(error)
    notes = st.session_state.notes_result
    if notes:
        st.markdown(notes)
        try:
            st.download_button(
                "Download notes as PDF", data=create_pdf(notes), file_name="study_notes.pdf",
                mime="application/pdf", key="download_notes_pdf",
            )
        except Exception as error:
            st.warning("Notes were generated, but the PDF download could not be prepared.")
            LOGGER.exception("PDF export failed", exc_info=error)


def render_quiz() -> None:
    st.header("Quiz Generator")
    with st.form("quiz_form"):
        topic = st.text_input("Quiz topic", key="quiz_topic")
        submitted = st.form_submit_button("Generate quiz")
    if submitted:
        try:
            with st.spinner("Generating quiz…"):
                st.session_state.quiz_result = generate_quiz(topic)
        except Exception as error:
            show_operation_error(error)
    if st.session_state.quiz_result:
        st.markdown(st.session_state.quiz_result)


def render_pdf_summary() -> None:
    st.header("PDF Summarizer")
    uploaded_file = st.file_uploader(
        "Upload a text-based PDF (maximum 10 MB)", type=["pdf"], key="pdf_upload"
    )
    if uploaded_file is None:
        st.info("Upload a PDF to create a student-friendly summary.")
        return
    if st.button("Summarize PDF", key="summarize_pdf"):
        try:
            with st.spinner("Reading and summarizing the PDF…"):
                st.session_state.pdf_summary = summarize_pdf(uploaded_file)
        except Exception as error:
            show_operation_error(error)
    if st.session_state.pdf_summary:
        st.markdown(st.session_state.pdf_summary)


def render_study_planner() -> None:
    st.header("Study Planner")
    with st.form("planner_form"):
        subject = st.text_input("Subject or exam", key="planner_subject")
        goal = st.text_area("Topics or goals to cover", key="planner_goal")
        exam_date = st.date_input("Exam or target date", min_value=date.today(), key="planner_date")
        daily_hours = st.slider("Available study time per day", 0.5, 12.0, 2.0, 0.5, key="planner_hours")
        submitted = st.form_submit_button("Create study plan")
    if submitted:
        try:
            with st.spinner("Creating your study plan…"):
                st.session_state.planner_result = generate_study_plan(
                    subject, goal, (exam_date - date.today()).days, daily_hours
                )
        except Exception as error:
            show_operation_error(error)
    if st.session_state.planner_result:
        st.markdown(st.session_state.planner_result)


def render_chat_history() -> None:
    st.header("Chat History")
    try:
        exchanges = get_chat_exchanges(st.session_state.username)
    except DatabaseError as error:
        show_operation_error(error)
        return
    if not exchanges:
        st.info("No saved chat history yet.")
        return
    for exchange in exchanges:
        with st.expander(exchange["created_at"] or "Saved conversation"):
            st.markdown(f"**You:** {exchange['question']}")
            st.markdown(f"**EduAssist:** {exchange['answer']}")


def render_main_app() -> None:
    load_user_history()
    st.sidebar.success(f"Signed in as {st.session_state.username}")
    if st.sidebar.button("Clear saved chat history", key="clear_history"):
        try:
            clear_chat_history(st.session_state.username)
            st.session_state.messages = []
            st.rerun()
        except DatabaseError as error:
            show_operation_error(error)
    if st.sidebar.button("Log out", key="logout"):
        log_out()
    feature = st.sidebar.radio(
        "Choose a feature",
        ["Ask AI", "Notes Generator", "Quiz Generator", "PDF Summarizer", "Study Planner", "Chat History"],
        key="feature_navigation",
    )
    {
        "Ask AI": render_ask_ai,
        "Notes Generator": render_notes,
        "Quiz Generator": render_quiz,
        "PDF Summarizer": render_pdf_summary,
        "Study Planner": render_study_planner,
        "Chat History": render_chat_history,
    }[feature]()


def main() -> None:
    initialise_session_state()
    try:
        create_database()
    except DatabaseError as error:
        st.error(str(error))
        st.stop()
    st.title("🎓 EduAssist AI")
    st.caption("Student support tools powered by Groq")
    if st.session_state.logged_in:
        render_main_app()
    else:
        render_authentication()


if __name__ == "__main__":
    main()
