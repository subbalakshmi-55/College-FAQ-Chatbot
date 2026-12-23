"""Streamlit interface for the College FAQ Chatbot."""

import streamlit as st

from chatbot import FAQChatbot, FAQDataError, FALLBACK_RESPONSE


st.set_page_config(
    page_title="College FAQ Chatbot",
    page_icon="🎓",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f3f7ff 0%, #ffffff 40%);
    }
    .main .block-container {
        max-width: 850px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .welcome-card {
        padding: 1.25rem 1.5rem;
        border: 1px solid #dce6f7;
        border-radius: 16px;
        background: #ffffff;
        margin-bottom: 1.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎓 College FAQ Chatbot")
st.caption("Ask a question about college life, admissions, facilities, and more.")

try:
    chatbot = FAQChatbot()
except FAQDataError as error:
    st.error(f"Could not load the FAQ dataset: {error}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I can help with common college questions. "
                "Choose a suggestion or type your question below."
            ),
        }
    ]


def ask_question(question: str) -> None:
    """Add a question and its response to the visible chat history."""
    cleaned_question = question.strip()
    if not cleaned_question:
        return

    answer = chatbot.get_answer(cleaned_question)
    st.session_state.messages.extend(
        [
            {"role": "user", "content": cleaned_question},
            {"role": "assistant", "content": answer or FALLBACK_RESPONSE},
        ]
    )


top_left, top_right = st.columns([5, 1])
with top_left:
    st.subheader("How can I help?")
with top_right:
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

with st.container():
    st.markdown(
        '<div class="welcome-card"><strong>Try asking:</strong> '
        "When does admission open? · What courses are offered? · "
        "How much are the fees?</div>",
        unsafe_allow_html=True,
    )

suggestions = [
    "How do I apply for admission?",
    "What courses are offered?",
    "What is the fee structure?",
    "What are the college timings?",
    "What are the attendance rules?",
    "What hostel facilities are available?",
]
suggestion_columns = st.columns(2)
for index, suggestion in enumerate(suggestions):
    with suggestion_columns[index % 2]:
        if st.button(suggestion, key=f"suggestion_{index}", use_container_width=True):
            ask_question(suggestion)

st.divider()
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

with st.form("question_form", clear_on_submit=True):
    question = st.text_input(
        "Your question",
        placeholder="For example: Is there a scholarship for new students?",
        label_visibility="collapsed",
    )
    submitted = st.form_submit_button("Send", type="primary", use_container_width=True)

if submitted:
    if question.strip():
        ask_question(question)
        st.rerun()
    else:
        st.warning("Please type a question before sending.")

st.caption("Answers are based on the sample information in `faqs.json`.")
