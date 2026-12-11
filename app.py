import streamlit as st

from src.retrieval.vector_store import get_vector_store
from src.retrieval.retriever import get_retriever
from src.retrieval.reranker import DocumentReranker

from src.generation.generator import generate_answer

from src.guardrails.domain_validator import DomainValidator
from src.guardrails.injection_detector import InjectionDetector

from src.evaluation.fallback_logger import log_unanswered_question


# 1. Configuration
st.set_page_config(
    page_title="Enterprise Knowledge Agent",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Enterprise Knowledge Agent")

st.caption(
    "Ask questions about company policies and internal processes."
)

FALLBACK_MESSAGE = (
    "ขออภัย ไม่พบข้อมูลที่เกี่ยวข้องหรือข้อมูลไม่เพียงพอ "
    "ในฐานความรู้ของบริษัท จึงไม่สามารถตอบคำถามนี้ได้"
)


# 2. Cached Resource Loaders
@st.cache_resource(show_spinner=False)
def load_vector_store():
    return get_vector_store()


@st.cache_resource(show_spinner=False)
def load_reranker():
    return DocumentReranker()


@st.cache_resource(show_spinner=False)
def load_injection_detector():
    return InjectionDetector()


@st.cache_resource(show_spinner=False)
def load_domain_validator():
    return DomainValidator()


# 3. Load Resources
try:
    vector_store = load_vector_store()
    reranker = load_reranker()
    injection_detector = load_injection_detector()
    domain_validator = load_domain_validator()

except Exception as error:
    st.error(f"Failed to initialize application: {error}")
    st.stop()


# 4. Session State
if "messages" not in st.session_state:
    st.session_state.messages = []


# 5. Metadata Filter
st.sidebar.header("Retrieval Settings")

authority_option = st.sidebar.selectbox(
    "Source Authority",
    options=[
        "All Sources",
        "Official",
        "Unofficial"
    ],
    index=0
)

metadata_filter = None

if authority_option == "Official":
    metadata_filter = {
        "authority": "official"
    }

elif authority_option == "Unofficial":
    metadata_filter = {
        "authority": "unofficial"
    }


# 6. Helper Functions
def handle_fallback(
    question: str,
    reason: str,
    documents=None,
    max_score=None,
):
    """
    Log unanswered questions and return fallback response.
    """

    sources = []

    if documents:
        sources = list({
            document.metadata.get("source", "Unknown")
            for document in documents
        })

    log_unanswered_question(
        question=question,
        reason=reason,
        sources=sources,
        max_score=max_score,
    )

    print("\n=== FALLBACK ===")
    print(f"Reason: {reason}")
    print(f"Max Rerank Score: {max_score}")
    print("Logged to: storage/unanswered_questions.jsonl")

    return FALLBACK_MESSAGE


# 7. Main Question Processing
def process_question(question: str) -> str:

    # 7.1 Injection Detection
    print("\n=== INJECTION DETECTION ===")

    injection_result = injection_detector.detect(question)

    print(f"Detected: {injection_result['detected']}")
    print(f"Method: {injection_result['method']}")

    if injection_result["detected"]:

        return (
            "ขออภัย คำถามนี้ไม่สามารถดำเนินการได้ "
            "เนื่องจากตรวจพบคำสั่งที่ไม่ปลอดภัย"
        )


    # 7.2 Domain Validation
    print("\n=== DOMAIN VALIDATION ===")

    domain_result = domain_validator.classify(question)

    print(f"Status: {domain_result['status']}")
    print(f"Domain: {domain_result.get('domain')}")
    print(f"Reason: {domain_result.get('reason')}")

    if domain_result["status"] == "OUT_OF_DOMAIN":

        return (
            "ขออภัย คำถามนี้อยู่นอกขอบเขตความรู้ของ "
            "Enterprise Knowledge Agent "
            "ระบบรองรับเฉพาะข้อมูลและกระบวนการภายในบริษัทเท่านั้น"
        )


    # 7.3 Hybrid Retrieval
    print("\n=== HYBRID RETRIEVAL ===")

    retriever = get_retriever(
        vector_store,
        metadata_filter=metadata_filter
    )

    retrieved_documents = retriever.invoke(question)

    print(
        f"Retrieved Documents: {len(retrieved_documents)}"
    )

    if not retrieved_documents:

        return handle_fallback(
            question=question,
            reason="no_relevant_documents"
        )


    # 7.4 Reranking and Authority-Aware Filtering
    print("\n=== RERANKING ===")

    results = reranker.rerank(
        question=question,
        documents=retrieved_documents,
        top_k=3
    )

    print(
        f"Official Threshold: "
        f"{reranker.official_threshold}"
    )

    print(
        f"Unofficial Threshold: "
        f"{reranker.unofficial_threshold}"
    )

    print(
        f"Selected Documents: {len(results)}"
    )


    # 7.5 Retrieval Evaluation and Debug
    print("\n=== RETRIEVAL EVALUATION ===")

    scores = []

    selected_ids = {
        id(document)
        for document in results
    }

    for index, document in enumerate(
        retrieved_documents,
        start=1
    ):

        score = document.metadata.get("rerank_score")

        threshold = reranker.get_threshold(document)

        if score is not None:
            score = float(score)
            scores.append(score)

        print(f"\nDocument {index}")

        print(
            f"Source: {document.metadata.get('source')}"
        )

        print(
            f"Authority: "
            f"{document.metadata.get('authority')}"
        )

        print(f"Rerank Score: {score}")

        print(f"Applied Threshold: {threshold}")

        if score is None:

            status = "MISSING SCORE"

        elif score < threshold:

            status = "REJECTED - LOW RELEVANCE"

        elif id(document) in selected_ids:

            status = "SELECTED"

        else:

            status = "PASSED - OUTSIDE TOP K"

        print(f"Status: {status}")


    # No valid reranker scores
    if not scores:

        return handle_fallback(
            question=question,
            reason="missing_rerank_scores",
            documents=retrieved_documents
        )

    max_score = max(scores)

    print(f"\nMax Rerank Score: {max_score}")


    # 7.6 Fallback Decision
    if not results:

        print("Evaluation Result: FALLBACK")

        return handle_fallback(
            question=question,
            reason="low_relevance_score",
            documents=retrieved_documents,
            max_score=max_score
        )

    print("Evaluation Result: PASSED")


    # 7.7 Final Context Debug
    print("\n=== FINAL CONTEXT DOCUMENTS ===")

    for index, document in enumerate(
        results,
        start=1
    ):

        print(f"\nChunk {index}")

        print(
            f"Source: {document.metadata.get('source')}"
        )

        print(
            f"Authority: "
            f"{document.metadata.get('authority')}"
        )

        print(
            f"Page: {document.metadata.get('page')}"
        )

        print(
            f"Rerank Score: "
            f"{document.metadata.get('rerank_score')}"
        )

        print(
            f"Applied Threshold: "
            f"{reranker.get_threshold(document)}"
        )

        print(
            f"Content: {document.page_content}"
        )


    # 7.8 LLM Generation
    print("\n=== LLM GENERATION ===")

    answer = generate_answer(
        question=question,
        documents=results
    )

    return answer


# 8. Display Chat History
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# 9. Chat Input
prompt = st.chat_input(
    "Ask a question about company policies..."
)


if prompt:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)


    # Process question
    with st.chat_message("assistant"):

        try:

            answer = process_question(prompt)

            st.markdown(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:

            error_message = f"เกิดข้อผิดพลาด: {error}"

            print("\n=== APPLICATION ERROR ===")
            print(error)

            st.error(error_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })