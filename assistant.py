import re
from src.rag.pipeline import RAGPipeline

_pipeline = None

def get_pipeline():
    global _pipeline
    if _pipeline is None:
        print("Загрузка ассистента...")
        _pipeline = RAGPipeline()
    return _pipeline

def extract_best_sentences(question: str, chunks: list) -> str:
    """Умный поиск предложений по ключевым словам (если GigaChat заблокирован)"""
    # Ключевые слова из вопроса
    keywords = [w.lower() for w in re.findall(r'\w+', question) if len(w) > 3]
    if not keywords:
        keywords = ["перевод", "бюджет", "условия"]
        
    all_sentences = []
    for c in chunks[:4]: # Берем первые 4 чанка
        text = c.get("text", "")
        # Убираем пустые строки и склеиваем
        text = " ".join(text.split())
        # Разбиваем на предложения
        sentences = re.split(r'(?<=[.!?])\s+', text)
        for s in sentences:
            s_lower = s.lower()
            # Пропускаем бланки и мусор
            if "____" in s or "Приложение" in s or "Форма заявления" in s or len(s) < 30:
                continue
            # Считаем совпадения
            score = sum(1 for kw in keywords if kw in s_lower)
            if score > 0:
                all_sentences.append((score, s.strip()))
                
    # Сортируем по релевантности
    all_sentences.sort(key=lambda x: x[0], reverse=True)
    
    # Берем топ-5 предложений
    best = [s[1] for s in all_sentences[:5]]
    
    if not best:
        return "В документе есть информация по этому вопросу, но она оформлена в виде таблицы или бланка."
        
    return "\n\n".join([f"• {s}" for s in best])

def get_answer(question: str, top_k: int = 6) -> dict:
    pipeline = get_pipeline()
    result = pipeline.ask(question, top_k=top_k)
    answer = result.get("answer", "")
    chunks = result.get("chunks", [])

    answer_lower = answer.lower()
    
    filter_phrases = [
        "не обладает собственным мнением",
        "чувствительные темы",
        "временно ограничены",
        "некорректные ответы",
        "неправильного толкования",
        "открытом доступе"
    ]
    
    if any(p in answer_lower for p in filter_phrases) and chunks:
        # GigaChat сработал по фильтру. Запускаем умный экстрактор.
        extracted = extract_best_sentences(question, chunks)
        doc_title = chunks[0].get("metadata", {}).get("document_title", "Документ")
        
        answer = (
            f"ℹ️ *Из-за ограничений ИИ-модели (GigaChat), формирую ответ на основе выдержек.*\n\n"
            f"Согласно документу **«{doc_title}»**:\n\n"
            f"{extracted}"
        )
        no_info = False
    else:
        no_info = any(p in answer_lower for p in ("нет ответа", "нет информации", "не знаю", "не могу"))

    sources = []
    if chunks and not no_info:
        for c in chunks:
            meta = c.get("metadata", {})
            sources.append({
                "title": meta.get("document_title", "Документ"),
                "doc_id": meta.get("document_id", ""),
                "text": c.get("text", "")
            })

    return {"answer": answer, "sources": sources, "no_info": no_info}
