
from langchain_core.documents import Document

from src.generation.generator import (
    generate_answer,
    format_context
)


def test_official_overrides_unofficial():
    documents = [
        Document(
            page_content=(
                "พนักงานต้องได้รับอนุมัติจากผู้จัดการก่อน "
                "จึงจะเบิกค่าแท็กซี่ได้"
            ),
            metadata={
                "source": "expense_policy.pdf",
                "authority": "official"
            }
        ),
        Document(
            page_content=(
                "นั่งแท็กซี่ไปพบลูกค้าเบิกได้เลย ไม่ต้องขออนุมัติ"
            ),
            metadata={
                "source": "hr_chat_001.json",
                "authority": "unofficial"
            }
        ),
    ]

    context = format_context(documents)

    # Official must be included.
    assert "expense_policy.pdf" in context

    # Unofficial must be excluded when Official exists.
    assert "hr_chat_001.json" not in context
    assert "นั่งแท็กซี่ไปพบลูกค้าเบิกได้เลย" not in context

    question = "เบิกค่าแท็กซี่ต้องขออนุมัติก่อนไหม?"
    answer = generate_answer(question, documents)

    print("\n=== AUTHORITY TEST ===")
    print(answer)

    assert "expense_policy.pdf" in answer
    assert "hr_chat_001.json" not in answer


def test_combine_official_information():
    documents = [
        Document(
            page_content=(
                "พนักงานสามารถเบิกค่าแท็กซี่ "
                "สำหรับการเดินทางเพื่อธุรกิจที่ได้รับอนุมัติ"
            ),
            metadata={
                "source": "expense_policy.pdf",
                "authority": "official"
            }
        ),
        Document(
            page_content=(
                "ค่าเดินทางเพื่อธุรกิจต้องมีหลักฐานประกอบการเบิก"
            ),
            metadata={
                "source": "travel_policy.pdf",
                "authority": "official"
            }
        ),
    ]

    context = format_context(documents)

    # Both Official documents must be included in context.
    assert "expense_policy.pdf" in context
    assert "travel_policy.pdf" in context

    question = "เบิกค่าแท็กซี่เพื่อธุรกิจได้ไหม และต้องใช้อะไรประกอบ?"
    answer = generate_answer(question, documents)

    print("\n=== COMBINE OFFICIAL INFORMATION TEST ===")
    print(answer)

    # Python appends all selected source names.
    assert "expense_policy.pdf" in answer
    assert "travel_policy.pdf" in answer


if __name__ == "__main__":
    test_official_overrides_unofficial()
    test_combine_official_information()

    print("\nAll authority and source tests passed!")
