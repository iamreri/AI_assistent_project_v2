import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# --- ИСХОДНЫЕ ДАННЫЕ ---
# Факт: точность 88% (из тестирования), 5000 студентов в МГТУ.
# Оценка: 10% студентов пользуются (500 чел), 2 запроса в месяц = 1000 запросов.
# Допущение: ЗП сотрудника 40 000 руб/мес (250 руб/час).
# Допущение: Время поиска вручную 15 мин, с ИИ 2 мин (экономия 13 мин).

dev_rate = 1000 # руб/час (студент-разработчик)
dev_data = {
    "Вид работ": ["Анализ и проектирование", "Подготовка данных (OCR)", "Разработка RAG и поиска", "Настройка ИИ и промптов", "Тестирование (бенчмарк)", "Документирование", "Развертывание"],
    "Трудозатраты, ч": [15, 25, 40, 20, 15, 10, 5],
    "Стоимость 1 ч, руб.": [dev_rate]*7
}
df_dev = pd.DataFrame(dev_data)
df_dev["Стоимость, руб."] = df_dev["Трудозатраты, ч"] * df_dev["Стоимость 1 ч, руб."]
total_dev_cost = df_dev["Стоимость, руб."].sum()

ops_data = {
    "Статья расходов": ["Сервер (VPS)", "API GigaChat", "Обновление базы (трудозатраты)", "Прочее"],
    "Стоимость, руб/мес": [1500, 0, 1000, 500] # GigaChat бесплатный/студенческий
}
df_ops = pd.DataFrame(ops_data)
total_ops_cost = df_ops["Стоимость, руб/мес"].sum()

queries_per_month = 1000
time_saved_min = 13
hourly_rate = 250
econ_effect = (queries_per_month * time_saved_min / 60) * hourly_rate
net_effect = econ_effect - total_ops_cost
payback = total_dev_cost / net_effect
roi = ((net_effect * 12) - total_dev_cost) / total_dev_cost * 100

# --- СОЗДАНИЕ EXCEL ---
with pd.ExcelWriter('economics.xlsx', engine='openpyxl') as writer:
    pd.DataFrame({"Параметр": ["Стоимость разработки", "Эксплуатация/мес", "Экономия/мес", "Чистый эффект/мес", "Окупаемость (мес)", "ROI за год (%)"],
                  "Значение": [total_dev_cost, total_ops_cost, econ_effect, net_effect, round(payback, 1), round(roi, 1)]}).to_excel(writer, sheet_name='Исходные данные', index=False)
    df_dev.to_excel(writer, sheet_name='Затраты на разработку', index=False)
    df_ops.to_excel(writer, sheet_name='Эксплуатационные затраты', index=False)
    
    # Сценарии
    scenarios = pd.DataFrame({
        "Показатель": ["Пользователи", "Запросы в месяц", "Экономия/мес", "Затраты/мес", "Чистый эффект/мес", "Окупаемость", "ROI за год"],
        "Пессимистический": [250, 500, econ_effect/2, total_ops_cost, net_effect/2 - total_ops_cost/2, total_dev_cost / (net_effect/2), ((net_effect/2*12)-total_dev_cost)/total_dev_cost*100],
        "Базовый": [500, 1000, econ_effect, total_ops_cost, net_effect, payback, roi],
        "Оптимистический": [1000, 2000, econ_effect*2, total_ops_cost*1.5, net_effect*2, total_dev_cost / (net_effect*2), ((net_effect*2*12)-total_dev_cost)/total_dev_cost*100]
    })
    scenarios.to_excel(writer, sheet_name='Сценарии', index=False)
print("Excel-файл economics.xlsx успешно создан!")

# --- ГРАФИКИ ---
plt.figure(figsize=(10, 5))
plt.pie(df_dev["Стоимость, руб."], labels=df_dev["Вид работ"], autopct='%1.1f%%', colors=plt.cm.Set3.colors)
plt.title('Структура затрат на разработку')
plt.savefig('docs/chart_costs.png')
plt.close()

plt.figure(figsize=(10, 5))
months = np.arange(1, 13)
cumulative_effect = [net_effect * m - total_dev_cost for m in months]
plt.plot(months, cumulative_effect, marker='o', color='#003399', linewidth=2)
plt.axhline(0, color='red', linestyle='--')
plt.title('Динамика накопленного экономического эффекта (мес)')
plt.xlabel('Месяцы')
plt.ylabel('Прибыль (руб)')
plt.grid(True)
plt.savefig('docs/chart_payback.png')
plt.close()

plt.figure(figsize=(10, 5))
x = np.arange(len(scenarios["Показатель"]))
width = 0.25
plt.bar(x - width, scenarios["Пессимистический"], width, label='Пессим.', color='#CC0000')
plt.bar(x, scenarios["Базовый"], width, label='Базовый', color='#003399')
plt.bar(x + width, scenarios["Оптимистический"], width, label='Оптим.', color='#D4AF37')
plt.xticks(x, scenarios["Показатель"], rotation=45, ha="right")
plt.title('Сравнение сценариев')
plt.legend()
plt.tight_layout()
plt.savefig('docs/chart_scenarios.png')
plt.close()

print("Графики (chart_costs.png, chart_payback.png, chart_scenarios.png) сохранены в папку docs/!")
