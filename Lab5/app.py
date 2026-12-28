
import streamlit as st
import uuid
from pathlib import Path

from services.rag_service import ask_question


# ==================================
# Page Configuration
# ==================================

st.set_page_config(
    page_title="Assembly Study Assistant",
    page_icon="💻",
    layout="wide"
)


# ==================================
# Load CSS
# ==================================

css_path = Path(__file__).parent / "ui" / "styles.css"

with open(css_path, "r", encoding="utf-8") as file:
    st.markdown(
        f"<style>{file.read()}</style>",
        unsafe_allow_html=True
    )


# ==================================
# Session State
# ==================================

if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


def create_new_chat():
    chat_id = str(uuid.uuid4())

    st.session_state.conversations[chat_id] = {
        "title": "New Chat",
        "messages": []
    }

    st.session_state.active_chat_id = chat_id


if not st.session_state.conversations:
    create_new_chat()

if st.session_state.active_chat_id not in st.session_state.conversations:
    create_new_chat()


# ==================================
# Sidebar
# ==================================

with st.sidebar:

    st.title("💻 Assembly Assistant")

    if st.button("＋ New Chat", use_container_width=True):
        create_new_chat()
        st.rerun()

    st.divider()

    st.subheader("Chat History")

    for chat_id, chat in reversed(
        list(st.session_state.conversations.items())
    ):

        if st.button(
            chat["title"],
            key=f"chat_{chat_id}",
            use_container_width=True,
            type=(
                "primary"
                if chat_id == st.session_state.active_chat_id
                else "secondary"
            )
        ):
            st.session_state.active_chat_id = chat_id
            st.rerun()

    # Manage active conversation

    st.divider()

    with st.expander("Manage Current Chat"):

        active_chat = st.session_state.conversations[
            st.session_state.active_chat_id
        ]

        new_title = st.text_input(
            "Rename conversation",
            value=active_chat["title"],
            key=f"rename_{st.session_state.active_chat_id}"
        )

        if st.button("Save Name", use_container_width=True):
            if new_title.strip():
                active_chat["title"] = new_title.strip()
                st.rerun()

        st.divider()

        confirm_delete = st.checkbox(
            "I want to delete this conversation",
            key=f"confirm_delete_{st.session_state.active_chat_id}"
        )

        if st.button(
            "Delete Chat",
            use_container_width=True,
            disabled=not confirm_delete
        ):
            del st.session_state.conversations[
                st.session_state.active_chat_id
            ]

            st.session_state.active_chat_id = None
            st.rerun()


# ==================================
# Main Chat Area
# ==================================

active_chat = st.session_state.conversations[
    st.session_state.active_chat_id
]


# ==================================
# Welcome Screen
# ==================================

if not active_chat["messages"]:

    st.markdown(
        """
        <div class="welcome-screen">
            <div class="welcome-icon">💻</div>
            <h1>How can I help you today?</h1>
            <p>
                Your personal Assembly study assistant.
                Ask questions, explore concepts,
                and understand your study materials.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Try asking")

    suggestions = [
        "Explain the MUL instruction in 8086.",
        "What is the difference between JMP and conditional jumps?",
        "Explain how arrays work in 8086."
    ]

    columns = st.columns(3)

    for index, suggestion in enumerate(suggestions):

        with columns[index]:

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):
                st.session_state.pending_question = suggestion
                st.rerun()

else:

    st.title(active_chat["title"])

    # Display conversation messages

    for message in active_chat["messages"]:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("📄 Sources"):

                    for source in message["sources"]:
                        st.write(f"• {source}")


# ==================================
# Chat Input
# ==================================

question = st.chat_input(
    "Message Assembly Study Assistant..."
)

if question and question.strip():
    question = question.strip()
    st.session_state.pending_question = question


# ==================================
# Process Question
# ==================================

if st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None

    active_chat = st.session_state.conversations[
        st.session_state.active_chat_id
    ]

    # Save the current question

    conversation_history = active_chat["messages"].copy()

    active_chat["messages"].append({
        "role": "user",
        "content": question
    })

    # Set title from first question

    if active_chat["title"] == "New Chat":
        active_chat["title"] = question[:35]

    with st.spinner("Thinking..."):

        try:

            answer, sources = ask_question(
                question,
                conversation_history
            )

            if answer:

                active_chat["messages"].append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            else:
                active_chat["messages"].append({
                    "role": "assistant",
                    "content": "Sorry, no answer was returned.",
                    "sources": []
                })

        except Exception as error:

            active_chat["messages"].append({
                "role": "assistant",
                "content": f"An error occurred: {error}",
                "sources": []
            })

    st.rerun()
