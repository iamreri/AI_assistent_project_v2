from src.rag.pipeline import RAGPipeline

rag = RAGPipeline()

in_base = [
    "Когда начинается сессия?",
    "В каком размере выплачивается государственная академическая стипендия?",
    "На каком языке ведется преподавание в университете?",
    "Какие формы промежуточной аттестации бывают?",
    "Можно ли перевестись с платного на бюджет?",
]

out_of_base = [
    "Как приготовить борщ?",
    "Какая погода в Москве завтра?",
    "Сколько стоит билет на поезд до Казани?",
    "Кто президент Франции?",
    "Как научиться играть на гитаре?",
]

def get_scores(q):
    query_emb = rag.embedder.encode_query([q])[0]
    candidates = rag.vector_store.search(query_emb, top_k=20)
    if not candidates:
        return []
    ranked = rag.reranker.rerank(q, candidates, top_n=6)
    return [round(c["rerank_score"], 2) for c in ranked]

print("=" * 70)
print("RERANKER SCORES: 6 чанков после переранжирования")
print("=" * 70)

print("\n🟢 ВОПРОСЫ С ОТВЕТОМ:")
in_top = []
for q in in_base:
    s = get_scores(q)
    if s:
        in_top.append(s[0])
    print(f"  top1={s[0] if s else 'N/A':>7} | все: {s} | {q[:50]}")

print("\n🔴 ВОПРОСЫ БЕЗ ОТВЕТА:")
out_top = []
for q in out_of_base:
    s = get_scores(q)
    if s:
        out_top.append(s[0])
    print(f"  top1={s[0] if s else 'N/A':>7} | все: {s} | {q[:50]}")

if in_top and out_top:
    print("\n" + "=" * 70)
    print("РЕКОМЕНДАЦИЯ:")
    print(f"  Мин. top1 у 'с ответом': {min(in_top):.2f}")
    print(f"  Макс. top1 у 'без ответа': {max(out_top):.2f}")
    print(f"  Порог между: {max(out_top):.2f} и {min(in_top):.2f}")
    print(f"  Оптимум: {(max(out_top) + min(in_top)) / 2:.2f}")
    print("=" * 70)
