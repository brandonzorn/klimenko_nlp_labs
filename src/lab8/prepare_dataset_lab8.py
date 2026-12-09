"""
Генератор датасета для Лабораторной работы №8
Тема: End-to-End пайплайн анализа отзывов маркетплейса
"""

import json
import os
import random
import shutil

BASE_DIR = "lab8_data"
if os.path.exists(BASE_DIR):
    shutil.rmtree(BASE_DIR)
os.makedirs(BASE_DIR)

# Шаблоны отзывов с разными тональностями и аспектами
review_templates = {
    "positive": [
        "Отличный {product} от {brand}! {aspect} на высоте, очень доволен покупкой.",
        "Заказывал {product} {brand}, доставили быстро. {aspect} превзошел ожидания!",
        "Прекрасный {product}! {brand} как всегда на уровне. {aspect} — просто супер.",
        "Купил {product} фирмы {brand}. {aspect} отличный, рекомендую всем!",
        "Очень доволен покупкой! {product} {brand} — {aspect} выше всяких похвал.",
    ],
    "negative": [
        "Ужасный {product} от {brand}. {aspect} отвратительный, деньги на ветер.",
        "Не рекомендую {product} {brand}! {aspect} полное разочарование.",
        "Разочарован покупкой. {product} {brand} — {aspect} оставляет желать лучшего.",
        "Больше никогда не куплю {product} от {brand}. {aspect} просто кошмар.",
        "Зря потратил деньги на {product} {brand}. {aspect} не соответствует описанию.",
    ],
    "neutral": [
        "Купил {product} {brand}. {aspect} нормальный, но есть нюансы.",
        "{product} от {brand} — средний вариант. {aspect} ничего особенного.",
        "Заказал {product} {brand}. {aspect} приемлемый за эту цену.",
        "{product} {brand} — не плохо и не хорошо. {aspect} на троечку.",
        "В целом {product} {brand} неплохой. {aspect} мог бы быть лучше.",
    ],
}

products = [
    "телефон",
    "ноутбук",
    "наушники",
    "планшет",
    "смарт-часы",
    "монитор",
]
brands = [
    "Samsung",
    "Apple",
    "Xiaomi",
    "Huawei",
    "Sony",
    "LG",
    "Asus",
    "Lenovo",
]
aspects = [
    "Качество сборки",
    "Батарея",
    "Экран",
    "Камера",
    "Производительность",
    "Дизайн",
    "Звук",
    "Удобство использования",
    "Соотношение цена-качество",
]

# Дополнительные фразы для реалистичности
extra_phrases = [
    "Доставка заняла 3 дня.",
    "Упаковка была целой.",
    "Продавец вежливый.",
    "Инструкция на русском языке.",
    "Гарантия 1 год.",
    "В комплекте чехол.",
    "Работает без нареканий уже месяц.",
    "Брал со скидкой, доволен.",
    "Есть небольшие царапины на корпусе.",
    "Кнопки немного тугие.",
]


def generate_review(sentiment, count=80):
    reviews = []
    for i in range(count):
        template = random.choice(review_templates[sentiment])
        text = template.format(
            product=random.choice(products),
            brand=random.choice(brands),
            aspect=random.choice(aspects),
        )
        # Добавляем случайные дополнительные фразы
        if random.random() > 0.6:
            text += " " + random.choice(extra_phrases)
        if random.random() > 0.8:
            text += " " + random.choice(extra_phrases)

        reviews.append(
            {
                "text": text,
                "sentiment": sentiment,
                "product": text.split()[1]
                if len(text.split()) > 1
                else "unknown",
                "brand": next((b for b in brands if b in text), "unknown"),
            }
        )
    return reviews


# Генерируем данные с дисбалансом (реалистичный сценарий)
all_reviews = []
all_reviews.extend(generate_review("positive", 120))  # 60%
all_reviews.extend(generate_review("neutral", 40))  # 20%
all_reviews.extend(generate_review("negative", 40))  # 20%

# Перемешиваем
random.shuffle(all_reviews)

# Сохраняем
with open(os.path.join(BASE_DIR, "reviews.json"), "w", encoding="utf-8") as f:
    json.dump(all_reviews, f, ensure_ascii=False, indent=2)

print(f"✅ Датасет создан: {len(all_reviews)} отзывов")
print(
    f"   Позитивных: {sum(1 for r in all_reviews if r['sentiment'] == 'positive')}"
)
print(
    f"   Нейтральных: {sum(1 for r in all_reviews if r['sentiment'] == 'neutral')}"
)
print(
    f"   Негативных: {sum(1 for r in all_reviews if r['sentiment'] == 'negative')}"
)
