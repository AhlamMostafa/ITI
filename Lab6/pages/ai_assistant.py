import logging

import streamlit as st

from src.gemini_service import ask_question


logger = logging.getLogger(__name__)


def get_chat_key(user):
    return f"ai_assistant_messages_{user['user_id']}"


def render_message(message):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("tool_type") == "instructor":
            st.caption(
                "✓ Based on authenticated instructor course records"
            )
        elif message.get("tool_used"):
            st.caption("✓ Based on authenticated student records")
        elif message.get("grounding") == "GROUNDING:DOCUMENT":
            st.caption("✓ Based on university documents")
        elif message.get("grounding") == "GROUNDING:PARTIAL":
            st.caption("⚠ Partially available information")
        elif message.get("grounding") == "GROUNDING:NOT_FOUND":
            st.caption("Information not found in university documents")

        sources = message.get("sources", [])

        if sources:
            with st.expander("Sources"):
                for source in sources:
                    st.write(f"• {source}")


def show_ai_assistant(user):

    if not user:
        st.error("Please log in first.")
        return

    chat_key = get_chat_key(user)

    if chat_key not in st.session_state:
        st.session_state[chat_key] = []

    # Page heading
    st.title("University Assistant")

    st.write(
        "Hello! I'm the Dreams University Smart Assistant.\n\n"
        "You can ask me about information documented in the "
        "university knowledge base.\n\n"
        "I will clearly indicate when information is partially "
        "available or not found."
    )

    st.divider()

    # Display conversation
    for message in st.session_state[chat_key]:
        render_message(message)

    # New Chat at the bottom of the conversation
    st.divider()

    if st.button(
        "＋ New Chat",
        key=f"new_chat_{user['user_id']}",
        use_container_width=True
    ):
        st.session_state[chat_key] = []
        st.rerun()

    # Chat input
    question = st.chat_input("Ask a question about Dreams University...")

    if question:

        st.session_state[chat_key].append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching university documents..."):

                try:
                    conversation_history = [
                        {
                            "role": msg["role"],
                            "content": msg["content"]
                        }
                        for msg in st.session_state[chat_key][-11:-1]
                    ]

                    current_student_id = (
                        user["linked_id"]
                        if user["role"] == "student"
                        else None
                    )
                    current_instructor_id = (
                        user["linked_id"]
                        if user["role"] == "instructor"
                        else None
                    )

                    result = ask_question(
                        question,
                        conversation_history=conversation_history,
                        current_student_id=current_student_id,
                        current_role=user["role"],
                        current_instructor_id=current_instructor_id
                    )

                    answer = result["answer"]

                    st.markdown(answer)

                    grounding = result.get("grounding")
                    sources = result.get("sources", [])

                    tool_used = result.get("tool_used", False)
                    tool_type = result.get("tool_type")

                    if tool_type == "instructor":
                        st.caption(
                            "✓ Based on authenticated instructor course records"
                        )
                    elif tool_used:
                        st.caption(
                            "✓ Based on authenticated student records"
                        )
                    elif grounding == "GROUNDING:DOCUMENT":
                        st.caption("✓ Based on university documents")
                    elif grounding == "GROUNDING:PARTIAL":
                        st.caption("⚠ Partially available information")
                    elif grounding == "GROUNDING:NOT_FOUND":
                        st.caption(
                            "Information not found in university documents"
                        )

                    if sources:
                        with st.expander("Sources"):
                            for source in sources:
                                st.write(f"• {source}")

                    st.session_state[chat_key].append({
                        "role": "assistant",
                        "content": answer,
                        "grounding": grounding,
                        "sources": sources,
                        "tool_used": tool_used,
                        "tool_type": tool_type
                    })

                except Exception:
                    logger.exception("AI Assistant error")

                    error_message = (
                        "Sorry, something went wrong while processing "
                        "your question. Please try again."
                    )

                    st.error(error_message)

                    st.session_state[chat_key].append({
                        "role": "assistant",
                        "content": error_message
                    })

        st.rerun()
