import csv

with open("results_v2_graded.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Берём только правильные ответы (result=1), первые 10
correct_rows = [r for r in rows if r.get("result") == "1"][:10]

print("=" * 70)
print("ОЦЕНКА FAITHFULNESS И ANSWER RELEVANCE (V2)")
print("Прочитай 10 ответов ниже. Для каждого проверь 2 условия.")
print("=" * 70)

for i, r in enumerate(correct_rows, 1):
    print(f"\n[{i}/10] ID: {r.get('id')} | Категория: {r.get('category')}")
    print(f"ВОПРОС: {r.get('question')}")
    print(f"\nОТВЕТ ИИ: {r.get('ai_answer')}")
    print(f"\nИСТОЧНИКИ (ai_sources): {r.get('ai_sources')}")
    print(f"\nОЖИДАЕМОЕ ПОВЕДЕНИЕ: {r.get('expected_behavior')}")
    print("-" * 70)

print("\n" + "=" * 70)
print("КАК ОЦЕНИВАТЬ:")
print("=" * 70)
print("Faithfulness (Достоверность):")
print("  Посмотри на 'ОТВЕТ ИИ' и 'ИСТОЧНИКИ'.")
print("  Если все факты в ответе реально есть в этих документах — Faithful.")
print("  Если хотя бы один факт выдуман (нет в источниках) — НЕ Faithful.")
print()
print("Answer Relevance (Релевантность):")
print("  Посмотри на 'ВОПРОС' и 'ОТВЕТ ИИ'.")
print("  Если ответ прямо отвечает на вопрос — Relevant.")
print("  Если уходит в сторону, отвечает на другое — НЕ Relevant.")
print()
print("Напиши в чат две цифры, например:")
print("  Faithfulness: 9/10")
print("  Answer Relevance: 10/10")
print("=" * 70)
