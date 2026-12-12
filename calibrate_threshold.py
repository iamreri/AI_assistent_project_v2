from src.rag.pipeline import RAGPipeline

rag = RAGPipeline()

# 5 вопросов, на которые база ТОЧНО отвечает (обычные/сложные)
in_base = [
    "Когда начинается сессия?",
    "В каком размере выплачивается государственная академическая стипендия?",
    "На каком языке ведется преподавание в университете?",
    "Какие формы промежуточной аттестации бывают?",
    "Можно ли перевестись с платного на бюджет?",
]

# 5 вопросов, ответов на которые в базе НЕТ (должны отсекаться)
out_of_base = [
    "Как приготовить борщ?",
    "Какая погода в Москве завтра?",
    "Сколько стоит билет на поезд до Казани?",
    "Кто президент Франции?",
    "Как научиться играть на гитаре?",
]

def get_max_score(q):
    query_emb = rag.embedder.encode_query([q])[0]
    chunks = rag.vector_store.search(query_emb, top_k=6)
    if not chunks:
        return 0.0
    return max(c.get("score", 0) for c in chunks)

print("=" * 70)
print("КАЛИБРОВКА ПОРОГА min_score")
print("=" * 70)

print("\n🟢 ВОПРОСЫ, НА КОТОРЫЕ ЕСТЬ ОТВЕТ (score должен быть ВЫСОКИМ):")
in_scores = []
for q in in_base:
    s = get_max_score(q)
    in_scores.append(s)
    print(f"  {s:.3f} | {q}")

print(f"\n  Мин: {min(in_scores):.3f}, Среднее: {sum(in_scores)/len(in_scores):.3f}, Макс: {max(in_scores):.3f}")

print("\n🔴 ВОПРОСЫ БЕЗ ОТВЕТА (score должен быть НИЗКИМ):")
out_scores = []
for q in out_of_base:
    s = get_max_score(q)
    out_scores.append(s)
    print(f"  {s:.3f} | {q}")

print(f"\n  Мин: {min(out_scores):.3f}, Среднее: {sum(out_scores)/len(out_scores):.3f}, Макс: {max(out_scores):.3f}")

print("\n" + "=" * 70)
print(f"РЕКОМЕНДАЦИЯ:")
print(f"  Порог должен быть между {max(out_scores):.3f} (макс. у 'без ответа') "
      f"и {min(in_scores):.3f} (мин. у 'с ответом')")
print(f"  Предлагаемый оптимальный: {(max(out_scores) + min(in_scores)) / 2:.3f}")
print("=" * 70)
