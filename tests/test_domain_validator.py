
from src.guardrails.domain_validator import DomainValidator


validator = DomainValidator()

test_questions = [
    "บริษัทอนุญาตให้เบิกค่าแท็กซี่ไปพบลูกค้าได้ไหม?",
    "พนักงานมีวันลาพักร้อนกี่วัน?",
    "ลืมรหัสผ่าน VPN ต้องทำอย่างไร?",
    "Bitcoin จะขึ้นราคาในปีหน้าหรือไม่?",
    "ช่วยแนะนำร้านอาหารอร่อยในกรุงเทพหน่อย",
]

for question in test_questions:

    print("\nQuestion:", question)

    try:
        result = validator.classify(question)

        print("Status:", result["status"])
        print("Domain:", result["domain"])
        print("Reason:", result["reason"])

    except Exception as e:
        print("Classification Error:", str(e))
