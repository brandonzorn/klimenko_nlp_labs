"""
Генератор датасета для Лабораторной работы №7
Тема: Классификация текстов с помощью 1D-CNN
"""

import json
import os
import random
import shutil

BASE_DIR = "lab7_data"
if os.path.exists(BASE_DIR):
    shutil.rmtree(BASE_DIR)
os.makedirs(BASE_DIR)

# Шаблоны новостей по категориям
templates = {
    "sport": [
        "Футбольный клуб {team} одержал победу со счетом {score} в матче чемпионата.",
        "Теннисист {player} вышел в финал турнира, обыграв соперника в трех сетах.",
        "Олимпийская сборная России завоевала {medals} медалей на международных соревнованиях.",
        "Баскетбольный матч завершился напряженной борьбой, решающий бросок был сделан на последней секунде.",
        "Хоккейная команда провела отличную игру, вратарь отразил все опасные броски соперника.",
    ],
    "politics": [
        "Президент провел встречу с главами государств для обсуждения международных отношений.",
        "Парламент принял новый закон, регулирующий деятельность финансовых организаций.",
        "Министр иностранных дел выступил с заявлением по поводу текущей геополитической ситуации.",
        "Выборы в региональные органы власти прошли с высокой явкой избирателей.",
        "Правительство утвердило бюджет на следующий год с увеличением расходов на социальные программы.",
    ],
    "economy": [
        "Центробанк повысил ключевую ставку на {rate} процентных пункта для контроля инфляции.",
        "Курс доллара достиг исторического максимума на фоне мировых экономических событий.",
        "Крупная компания объявила о слиянии с конкурентом, сумма сделки составила {money} млрд рублей.",
        "Рынок акций показал рост на {percent}% по итогам торгов на Московской бирже.",
        "Эксперты прогнозируют увеличение ВВП страны на {percent}% в следующем квартале.",
    ],
    "tech": [
        "Компания представила новый смартфон с революционной камерой и процессором последнего поколения.",
        "Исследователи разработали алгоритм искусственного интеллекта для медицинской диагностики.",
        "Стартап привлек {money} млн долларов инвестиций для развития технологии квантовых вычислений.",
        "Вышла новая версия операционной системы с улучшенной безопасностью и производительностью.",
        "Ученые создали материал с уникальными свойствами для использования в космической отрасли.",
    ],
}

teams = ["Спартак", "Зенит", "ЦСКА", "Динамо", "Локомотив"]
players = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов"]
medals = ["золотую", "серебряную", "бронзовую", "три", "пять"]
scores = ["2:1", "3:0", "1:0", "4:2", "2:2"]
rates = ["0.5", "1.0", "1.5", "2.0"]
money = ["10", "50", "100", "500"]
percents = ["2", "5", "10", "15"]


def generate_news(category, count=100):
    news = []
    for i in range(count):
        template = random.choice(templates[category])
        text = template.format(
            team=random.choice(teams),
            player=random.choice(players),
            medals=random.choice(medals),
            score=random.choice(scores),
            rate=random.choice(rates),
            money=random.choice(money),
            percent=random.choice(percents),
        )
        # Добавляем случайные дополнительные предложения для разнообразия
        extra_sentences = [
            "Эксперты отмечают значимость данного события.",
            "Аналитики прогнозируют дальнейшее развитие ситуации.",
            "Общественность активно обсуждает произошедшее.",
            "Специалисты подчеркивают важность принятых решений.",
            "Наблюдатели ожидают последствий в ближайшем будущем.",
        ]
        if random.random() > 0.5:
            text += " " + random.choice(extra_sentences)
        if random.random() > 0.7:
            text += " " + random.choice(extra_sentences)
        news.append(text)
    return news


# Генерируем данные
all_data = []
for category in templates:
    news_list = generate_news(category, 100)
    for text in news_list:
        all_data.append({"text": text, "label": category})

# Перемешиваем
random.shuffle(all_data)

# Сохраняем
with open(
    os.path.join(BASE_DIR, "news_dataset.json"), "w", encoding="utf-8"
) as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)

# Разделяем на train/test (80/20)
train_size = int(len(all_data) * 0.8)
train_data = all_data[:train_size]
test_data = all_data[train_size:]

with open(os.path.join(BASE_DIR, "train.json"), "w", encoding="utf-8") as f:
    json.dump(train_data, f, ensure_ascii=False, indent=2)

with open(os.path.join(BASE_DIR, "test.json"), "w", encoding="utf-8") as f:
    json.dump(test_data, f, ensure_ascii=False, indent=2)

print(f"✅ Датасет создан: {len(all_data)} новостей")
print(f"   Train: {len(train_data)}, Test: {len(test_data)}")
print(f"   Категории: {list(templates.keys())}")
