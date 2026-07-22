import streamlit as st

from utils.auth import register_user, login_user
from utils.chatbot import ask_ai
from utils.prompts import generate_notes
from utils.quiz_generator import generate_quiz
from utils.pdf_reader import summarize_pdf
from utils.pdf_export import create_pdf


# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="EduAssist AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 EduAssist AI")
st.caption("Student Support System using Groq AI")


# ==========================
# SESSION STATE
# ==========================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================
# LOGIN / REGISTER
# ==========================

if not st.session_state.logged_in:

    menu = st.sidebar.selectbox(
        "Choose Option",
        ["Login", "Register"]
    )

    # ---------------- REGISTER ----------------

    if menu == "Register":

        st.header("📝 Create Account")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Register"):

            if register_user(username, password):

                st.success("Registration Successful ✅")
                st.info("Now Login")

            else:

                st.error("Username already exists")

    # ---------------- LOGIN ----------------

    else:

        st.header("🔐 Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            if login_user(username, password):

                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()

            else:

                st.error("Invalid Username or Password")


# ==========================
# MAIN APP
# ==========================

else:

    st.sidebar.success(
        f"👋 Welcome, {st.session_state.username}"
    )

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.messages = []

        st.rerun()

    if st.sidebar.button("🗑 Clear Chat"):

        st.session_state.messages = []

    option = st.sidebar.radio(

        "Choose Feature",

        [
            "🤖 Ask AI",
            "📝 Generate Notes",
            "❓ Quiz Generator",
            "📄 PDF Summarizer"
        ]
    )
# =====================================
# ASK AI
# =====================================

    if option == "🤖 Ask AI":

        st.header("🤖 EduAssist AI Chatbot")

        # Show previous messages
        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        prompt = st.chat_input("Ask your question...")

        if prompt:

            # User Message
            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": prompt
                }
            )

            with st.chat_message("user"):
                st.markdown(prompt)

            # AI Response
            with st.spinner("Thinking..."):

                answer = ask_ai(prompt)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

            with st.chat_message("assistant"):
                st.markdown(answer)

# =====================================
# GENERATE NOTES
# =====================================

    elif option == "📝 Generate Notes":

        st.header("📝 AI Notes Generator")

        topic = st.text_input("Enter Topic")

        if st.button("Generate Notes"):

            if topic.strip() == "":

                st.warning("Please enter a topic.")

            else:

                with st.spinner("Generating Notes..."):

                    notes = generate_notes(topic)

                st.success("Notes Generated Successfully!")

                st.write(notes)

                try:

                    pdf_file = create_pdf(notes)

                    with open(pdf_file, "rb") as file:

                        st.download_button(
                            label="📄 Download Notes PDF",
                            data=file,
                            file_name="Study_Notes.pdf",
                            mime="application/pdf"
                        )

                except Exception as e:

                    st.warning(f"PDF Export Error: {e}")
# =====================================
# QUIZ GENERATOR
# =====================================

    elif option == "❓ Quiz Generator":

        st.header("🧠 AI Quiz Generator")

        topic = st.text_input("Enter Quiz Topic")

        if st.button("Generate Quiz"):

            if topic.strip() == "":

                st.warning("Please enter a topic.")

            else:

                with st.spinner("Generating Quiz..."):

                    quiz = generate_quiz(topic)

                st.success("Quiz Generated Successfully!")

                st.markdown(quiz)


# =====================================
# PDF SUMMARIZER
# =====================================

    elif option == "📄 PDF Summarizer":

        st.header("📄 AI PDF Summarizer")

        uploaded_file = st.file_uploader(
            "Upload PDF",
            type=["pdf"]
        )

        if uploaded_file is not None:

            if st.button("Summarize PDF"):

                with st.spinner("Reading PDF..."):

                    summary = summarize_pdf(uploaded_file)

                st.success("Summary Generated Successfully!")

                st.markdown(summary)

        else:

            st.info("📄 Please upload a PDF file to summarize.")                            