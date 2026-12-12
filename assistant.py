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
    keywords = [w.lower() for w in re.findall(r'\w+', question) if len(w) > 3]
    all_sentences = []
    
    # Черный список слов, которые встречаются в листах согласования и подписях
    blacklist = ["согласовано", "утверждаю", "подпись", "директор", "заместитель", "председатель", "профком", "фз от", "наименование"]
    
    for c in chunks[:4]:
        text = c.get("text", "")
        text = " ".join(text.split())
        sentences = re.split(r'(?<=[.!?])\s+', text)
        for s in sentences:
            s_lower = s.lower()
            
            # 1. Пропускаем мусор
            if any(b in s_lower for b in blacklist): continue
            if "____" in s or "Приложение" in s or "Форма заявления" in s or len(s) < 30: continue
            # 2. Пропускаем строки, где много дат (например, 30.03.2026)
            if len(re.findall(r'\d{2}\.\d{2}\.\d{4}', s)) > 0: continue
            
            # 3. Ищем совпадения по корням слов
            score = sum(1 for kw in keywords if kw[:4] in s_lower)
            
            if score > 0:
                all_sentences.append((score, s.strip()))
                
    all_sentences.sort(key=lambda x: x[0], reverse=True)
    best = [s[1] for s in all_sentences[:4]]
    
    if best:
        return "\n\n".join([f"• {s}" for s in best])
        
    return None # Если чистого текста нет, возвращаем ничего

def get_answer(question: str, top_k: int = 6) -> dict:
    pipeline = get_pipeline()
    result = pipeline.ask(question, top_k=top_k)
    answer = result.get("answer", "")
    chunks = result.get("chunks", [])

    answer_lower = answer.lower()
    filter_phrases = [
        "не обладает собственным мнением", "чувствительные темы", "временно ограничены",
        "некорректные ответы", "неправильного толкования", "открытом доступе"
    ]
    
    if any(p in answer_lower for p in filter_phrases) and chunks:
        extracted = extract_best_sentences(question, chunks)
        doc_title = chunks[0].get("metadata", {}).get("document_title", "Документ")
        
        if extracted:
            answer = (
                f"ℹ️ *Из-за ограничений ИИ-модели, формирую ответ на основе выдержек.*\n\n"
                f"Согласно документу **«{doc_title}»**:\n\n"
                f"{extracted}"
            )
            no_info = False
        else:
            # Если нашли только подписи и даты, честно отказываем
            answer = "В базе знаний нет четкого ответа на этот вопрос. В найденных документах информация представлена только в виде таблиц или бланков."
            no_info = True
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
