from src.rag.pipeline import RAGPipeline

print("Загрузка ассистента...")
rag = RAGPipeline()

print("\n==============================================")
print("Ассистент готов! Задавайте вопросы.")
print("Чтобы выйти, напишите 'exit' или 'выход'.")
print("==============================================\n")

while True:
    question = input("\nВаш вопрос: ")

    if question.lower() in ['exit', 'quit', 'выход']:
        print("До свидания!")
        break

    if not question.strip():
        continue

    print("Ищу ответ в документах...")

    try:
        result = rag.ask(question, top_k=6)

        print("\n--- ОТВЕТ ИИ ---")
        print(result["answer"])

        answer_lower = result["answer"].lower()
        is_refusal = any(p in answer_lower for p in (
            "не знаю", "нет информации", "не могу", "нет ответа"
        ))

        if is_refusal or not result.get("chunks"):
            print("\n(Система не нашла подходящих источников в базе)")
        else:
            # Дедупликация источников: один документ — один раз
            seen = set()
            unique = []
            for chunk in result["chunks"]:
                meta = chunk.get("metadata", {})
                doc_id = meta.get("document_id", "")
                title = meta.get("document_title", "Неизвестно")
                key = doc_id or title
                if key not in seen:
                    seen.add(key)
                    unique.append((title, doc_id))

            print("\n--- ИСТОЧНИКИ ---")
            for i, (title, doc_id) in enumerate(unique, 1):
                if doc_id:
                    print(f"{i}. {title} ({doc_id})")
                else:
                    print(f"{i}. {title}")

        print("\n" + "-" * 50)

    except Exception as e:
        print(f"\n[!] Произошла ошибка: {e}")
