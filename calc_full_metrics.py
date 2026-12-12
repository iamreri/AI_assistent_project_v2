import csv
from collections import defaultdict

def analyze(fname):
    with open(fname, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    
    total = len(rows)
    correct = sum(1 for r in rows if r.get("result") == "1")
    
    # 1. Correctness
    correctness = (correct / total) * 100
    
    # 2. Hallucination Rate
    halluc = sum(1 for r in rows if "Hallucination" in r.get("error_type", ""))
    halluc_rate = (halluc / total) * 100
    
    # 3. Abstention (считаем только для категории "Без ответа")
    no_answer_rows = [r for r in rows if r.get("category") == "Без ответа"]
    if no_answer_rows:
        correct_abstentions = sum(1 for r in no_answer_rows if r.get("result") == "1")
        abstention = (correct_abstentions / len(no_answer_rows)) * 100
    else:
        abstention = 0.0

    # 4. Critical Error Rate (Галлюцинации + Ошибки API)
    critical = sum(1 for r in rows if "Hallucination" in r.get("error_type", "") or "API" in r.get("error_type", ""))
    critical_rate = (critical / total) * 100

    # 5. Разбивка по категориям (Correctness)
    cats = defaultdict(lambda: {"total": 0, "correct": 0})
    for r in rows:
        cat = r.get("category", "Unknown")
        cats[cat]["total"] += 1
        if r.get("result") == "1":
            cats[cat]["correct"] += 1

    # 6. Типы ошибок
    errs = defaultdict(int)
    for r in rows:
        if r.get("result") != "1":
            errs[r.get("error_type", "Unknown")] += 1

    return {
        "fname": fname,
        "correctness": correctness,
        "halluc_rate": halluc_rate,
        "abstention": abstention,
        "critical_rate": critical_rate,
        "cats": cats,
        "errs": errs
    }

v1 = analyze("results_v1_graded.csv")
v2 = analyze("results_v2_graded.csv")

print("\n" + "="*60)
print("ИТОГОВЫЕ МЕТРИКИ (V1 vs V2)")
print("="*60)
print(f"{'Метрика':<30} | {'V1':<10} | {'V2':<10}")
print("-" * 60)
print(f"{'Correctness (Accuracy)':<30} | {v1['correctness']:.1f}%     | {v2['correctness']:.1f}%")
print(f"{'Hallucination Rate':<30} | {v1['halluc_rate']:.1f}%      | {v2['halluc_rate']:.1f}%")
print(f"{'Abstention (правильный отказ)':<30} | {v1['abstention']:.1f}%     | {v2['abstention']:.1f}%")
print(f"{'Critical Error Rate':<30} | {v1['critical_rate']:.1f}%      | {v2['critical_rate']:.1f}%")
print("\n" + "="*60)
print("ПО КАТЕГОРИЯМ (Correctness)")
print("="*60)
print(f"{'Категория':<25} | {'V1':<10} | {'V2':<10}")
print("-" * 60)
for cat in v1['cats'].keys():
    acc1 = (v1['cats'][cat]['correct'] / v1['cats'][cat]['total']) * 100
    acc2 = (v2['cats'][cat]['correct'] / v2['cats'][cat]['total']) * 100
    print(f"{cat:<25} | {acc1:.1f}%     | {acc2:.1f}%")
