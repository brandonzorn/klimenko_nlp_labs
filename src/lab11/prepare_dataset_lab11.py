"""
Генератор датасета для Лабораторной работы №11
"Применение предобученных трансформеров для классификации текстов"

Создает реалистичный корпус из 2000 отзывов на товары с тремя классами тональности:
- Позитивный (positive)
- Негативный (negative)
- Нейтральный (neutral)

Включает сложные случаи: сарказм, смешанные отзывы, опечатки, сленг.

Использование:
    python prepare_dataset_lab11.py

Результат:
    Создает папку lab11_data/ с файлом reviews_sentiment.json

Автор: Преподаватель курса NLP
Версия: 1.0
"""

import json
import os
import random
from datetime import datetime, timedelta

# Фиксируем seed для воспроизводимости
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================
NUM_REVIEWS = 2000
OUTPUT_DIR = "lab11_data"
OUTPUT_FILE = "reviews_sentiment.json"

# Распределение классов (с небольшим дисбалансом для реализма)
CLASS_DISTRIBUTION = {
    "positive": 0.45,  # 45% позитивных
    "negative": 0.35,  # 35% негативных
    "neutral": 0.20,  # 20% нейтральных
}

# Доля сложных случаев
COMPLEX_RATIO = 0.15  # 15% сарказм/смешанные
NOISE_RATIO = 0.10  # 10% с опечатками/шумом

# ============================================================
# ТОВАРЫ И БРЕНДЫ
# ============================================================
PRODUCTS = {
    "electronics": {
        "items": [
            "смартфон",
            "ноутбук",
            "планшет",
            "наушники",
            "умные часы",
            "колонка",
            "камера",
        ],
        "brands": [
            "Samsung",
            "Apple",
            "Xiaomi",
            "Huawei",
            "Sony",
            "LG",
            "Asus",
            "Lenovo",
            "JBL",
            "Bose",
        ],
        "features": [
            "батарея",
            "экран",
            "камера",
            "процессор",
            "память",
            "звук",
            "дизайн",
            "скорость",
        ],
        "positive_adj": [
            "отличный",
            "превосходный",
            "мощный",
            "быстрый",
            "качественный",
            "удобный",
        ],
        "negative_adj": [
            "ужасный",
            "медленный",
            "хрупкий",
            "неудобный",
            "проблемный",
            "разочаровывающий",
        ],
    },
    "home": {
        "items": [
            "пылесос",
            "кофемашина",
            "микроволновка",
            "блендер",
            "утюг",
            "фен",
            "чайник",
        ],
        "brands": [
            "Bosch",
            "Philips",
            "Braun",
            "Dyson",
            "Redmond",
            "Tefal",
            "Kenwood",
        ],
        "features": [
            "мощность",
            "шум",
            "удобство",
            "качество сборки",
            "функциональность",
            "надежность",
        ],
        "positive_adj": [
            "тихий",
            "мощный",
            "удобный",
            "стильный",
            "практичный",
            "эффективный",
        ],
        "negative_adj": [
            "шумный",
            "слабый",
            "неудобный",
            "громоздкий",
            "хлипкий",
            "бесполезный",
        ],
    },
    "clothing": {
        "items": [
            "куртка",
            "кроссовки",
            "джинсы",
            "футболка",
            "платье",
            "пальто",
            "сумка",
        ],
        "brands": [
            "Nike",
            "Adidas",
            "Zara",
            "H&M",
            "Uniqlo",
            "Levi's",
            "Puma",
        ],
        "features": [
            "ткань",
            "пошив",
            "размер",
            "цвет",
            "комфорт",
            "долговечность",
        ],
        "positive_adj": [
            "стильный",
            "удобный",
            "качественный",
            "яркий",
            "теплый",
            "легкий",
        ],
        "negative_adj": [
            "тесный",
            "линяющий",
            "некачественный",
            "неудобный",
            "холодный",
            "тяжелый",
        ],
    },
}

# ============================================================
# ШАБЛОНЫ ОТЗЫВОВ
# ============================================================
TEMPLATES = {
    "positive": {
        "short": [
            "Отличный {item}! Очень доволен покупкой.",
            "{brand} как всегда на высоте. Рекомендую!",
            "Купил {item} неделю назад — просто супер!",
            "Лучшая покупка за последний год. {feature} работает идеально.",
            "Соотношение цена/качество — огонь! {brand} молодец.",
        ],
        "medium": [
            "Заказал {item} от {brand} и не пожалел. {feature} работает отлично, доставили быстро. Упаковка была аккуратной, все как в описании. Пользуюсь уже месяц — никаких нареканий.",
            "Долго выбирал между разными моделями и остановился на этом {item} от {brand}. Не ошибся! {feature} превзошел ожидания, особенно порадовала {feature}. За эту цену — просто находка.",
            "Купил в подарок жене/мужу {item} от {brand}. Она/он в восторге! {feature} работает без нареканий, дизайн стильный. Однозначно стоит своих денег.",
            "Пользуюсь {item} от {brand} уже два месяца. {feature} — просто космос! Раньше пользовался другой моделью, разница колоссальная. Рекомендую всем.",
        ],
        "long": [
            "Хочу поделиться впечатлениями о {item} от {brand}. Купил его после долгих поисков и сравнений с конкурентами. С первого дня использования понял, что не ошибся с выбором. {feature} работает безупречно, все функции, заявленные производителем, работают как надо. Особенно хочу отметить {feature} — это действительно удобно и практично. Сборка качественная, материалы приятные на ощупь. За два месяца активного использования никаких проблем не возникло. Доставка была быстрой, упаковка надежной. Цена немного кусается, но оно того стоит. Однозначно рекомендую к покупке!"
        ],
    },
    "negative": {
        "short": [
            "Ужасный {item}! Деньги на ветер.",
            "{brand} разочаровал. Больше не куплю.",
            "Сломался через неделю. Не рекомендую!",
            "Полное разочарование. {feature} не работает.",
            "Худшая покупка в моей жизни.",
        ],
        "medium": [
            "Купил {item} от {brand} и жалею о каждой потраченной копейке. {feature} работает отвратительно, постоянно глючит. Пытался связаться с поддержкой — бесполезно. Не покупайте!",
            "Разочарован покупкой {item} от {brand}. {feature} не соответствует заявленным характеристикам. Качество сборки оставляет желать лучшего. Через месяц использования начались проблемы. Не советую.",
            "Заказал {item} от {brand} по рекомендации друга. Зря послушал! {feature} работает из рук вон плохо, постоянно зависает. Вернуть нельзя — прошел срок. Выброшенные деньги.",
            "Пользуюсь {item} от {brand} всего неделю, а уже жалею о покупке. {feature} не работает как надо, качество ужасное. Раньше {brand} был лучше, сейчас скатился.",
        ],
        "long": [
            "Крайне негативно хочу отозваться о {item} от {brand}. Это худшая покупка, которую я совершал за последние годы. С самого начала начались проблемы: {feature} работает некорректно, постоянно возникают сбои. Качество сборки отвратительное — уже через неделю появились царапины и потертости. Пытался обратиться в сервисный центр, но там только разводят руками. Поддержка не отвечает на письма. За эти деньги можно было купить что-то гораздо лучшее. Не повторяйте мою ошибку — обходите этот {item} стороной. {brand} окончательно потерял мое доверие."
        ],
    },
    "neutral": {
        "short": [
            "{item} от {brand} — нормально, без восторга.",
            "Сойдет за свои деньги. {feature} средний.",
            "Неплохой {item}, но есть нюансы.",
            "Обычный {item} от {brand}. Ничего особенного.",
        ],
        "medium": [
            "Купил {item} от {brand} месяц назад. В целом доволен, но без восторга. {feature} работает нормально, но не более того. За эту цену ожидал большего, но и не разочарован. Если нужна базовая модель — подойдет.",
            "Пользуюсь {item} от {brand} несколько недель. Есть плюсы и минусы. {feature} хороший, но {feature} мог бы быть лучше. Сборка нормальная, дизайн обычный. Не шедевр, но и не провал. Средний вариант.",
            "Заказал {item} от {brand} по акции. За полную цену не взял бы, но со скидкой — нормально. {feature} работает как надо, но без изысков. Если не придираться — вполне usable.",
            "{item} от {brand} — типичный представитель своего класса. {feature} на среднем уровне, ничего выдающегося. Для повседневного использования пойдет, но чудес не ждите.",
        ],
        "long": [
            "Хочу оставить сбалансированный отзыв о {item} от {brand}. Пользуюсь им уже месяц и могу сказать, что впечатления смешанные. С одной стороны, {feature} работает стабильно, нареканий нет. С другой — {feature} мог бы быть реализован лучше, есть мелкие недочеты. Качество сборки среднее: не премиум, но и не откровенный ширпотреб. Дизайн обычный, ничего примечательного. За свою цену — нормальный вариант, но если есть возможность добавить немного бюджета, лучше посмотреть на модели уровнем выше. В целом, если вам нужен просто рабочий инструмент без претензий на исключительность — берите, не пожалеете. Но если ждете чего-то особенного — разочаруетесь."
        ],
    },
    "sarcastic": {
        "templates": [
            "О, чудо! {item} от {brand} сломался ровно через день после окончания гарантии. Как они угадали? Магия!",
            "Купил {item} от {brand} — теперь у меня есть отличная подставка для бумаг. Ведь пользоваться им невозможно!",
            "{brand} снова удивил! {feature} работает так хорошо, что я даже не замечаю, что его нет.",
            "За эти деньги можно было купить много чего полезного. Но я решил подарить их {brand} — пусть радуются.",
            "Отличный {item}! Если вам нравится постоянно чинить его и ругаться — это ваш выбор.",
        ]
    },
    "mixed": {
        "templates": [
            "Сам {item} от {brand} хороший, но {feature} ужасный. Не знаю, что и думать.",
            "Плюсы: {feature} отличный. Минусы: {feature} отстой. В целом 50/50.",
            "Купил {item} от {brand}. {feature} супер, но {feature} разочаровал. Противоречивые впечатления.",
            "С одной стороны, {feature} работает отлично. С другой — {feature} оставляет желать лучшего. Неоднозначно.",
        ]
    },
}

# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================


def random_date():
    """Генерирует случайную дату за последние 2 года."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    return (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")


def add_noise(text, noise_level=NOISE_RATIO):
    """Добавляет реалистичный шум: опечатки, эмодзи, сленг."""
    if random.random() < noise_level:
        # Добавляем опечатку
        words = text.split()
        if len(words) > 5:
            word_idx = random.randint(0, len(words) - 1)
            word = words[word_idx]
            if len(word) > 4:
                char_idx = random.randint(1, len(word) - 2)
                word_list = list(word)
                # Меняем букву на соседнюю или удаляем
                if random.random() < 0.5:
                    word_list[char_idx] = random.choice(
                        "абвгдежзийклмнопрстуфхцчшщъыьэюя"
                    )
                else:
                    word_list.pop(char_idx)
                words[word_idx] = "".join(word_list)
                text = " ".join(words)

    if random.random() < noise_level:
        # Добавляем эмодзи
        emojis = ["👍", "👎", "😍", "😡", "🤔", "👌", "💯", "🔥", "😐", "🤷"]
        emoji = random.choice(emojis)
        position = random.choice(["start", "end"])
        if position == "start":
            text = emoji + " " + text
        else:
            text = text + " " + emoji

    if random.random() < noise_level:
        # Добавляем сленг/сокращения
        slang_replacements = {
            "хороший": "норм",
            "отличный": "топ",
            "ужасный": "отстой",
            "рекомендую": "советую",
            "покупайте": "берите",
        }
        for old, new in slang_replacements.items():
            if old in text.lower() and random.random() < 0.3:
                text = text.replace(old, new).replace(
                    old.capitalize(), new.capitalize()
                )
                break

    return text


def generate_review(sentiment, product_category="random"):
    """Генерирует отзыв заданной тональности."""
    # Выбираем категорию товара
    if product_category == "random":
        product_category = random.choice(list(PRODUCTS.keys()))

    product_data = PRODUCTS[product_category]
    item = random.choice(product_data["items"])
    brand = random.choice(product_data["brands"])
    feature = random.choice(product_data["features"])

    # Определяем тип отзыва
    is_complex = random.random() < COMPLEX_RATIO

    if is_complex and sentiment != "neutral":
        # Сарказм или смешанный отзыв
        if random.random() < 0.5:
            template = random.choice(TEMPLATES["sarcastic"]["templates"])
            text = template.format(item=item, brand=brand, feature=feature)
            # Сарказм технически негативный, но выглядит как позитивный
            actual_sentiment = "negative"
        else:
            template = random.choice(TEMPLATES["mixed"]["templates"])
            text = template.format(item=item, brand=brand, feature=feature)
            # Смешанный отзыв — нейтральный
            actual_sentiment = "neutral"
    else:
        # Обычный отзыв
        length_type = random.choices(
            ["short", "medium", "long"], weights=[0.3, 0.5, 0.2]
        )[0]
        template = random.choice(TEMPLATES[sentiment][length_type])
        text = template.format(item=item, brand=brand, feature=feature)
        actual_sentiment = sentiment

    # Добавляем шум
    text = add_noise(text)

    return {
        "text": text,
        "sentiment": actual_sentiment,
        "product_category": product_category,
        "item": item,
        "brand": brand,
    }


def generate_dataset():
    """Генерирует полный датасет отзывов."""
    reviews = []

    # Рассчитываем количество отзывов для каждого класса
    class_counts = {
        sentiment: int(NUM_REVIEWS * ratio)
        for sentiment, ratio in CLASS_DISTRIBUTION.items()
    }

    # Корректируем, чтобы сумма была ровно NUM_REVIEWS
    total = sum(class_counts.values())
    if total < NUM_REVIEWS:
        class_counts["positive"] += NUM_REVIEWS - total

    print("📊 Распределение классов:")
    for sentiment, count in class_counts.items():
        print(
            f"   {sentiment}: {count} отзывов ({count / NUM_REVIEWS * 100:.1f}%)"
        )
    print()

    # Генерируем отзывы для каждого класса
    review_id = 1
    for sentiment, count in class_counts.items():
        print(f"Генерация {sentiment} отзывов...")
        for _ in range(count):
            # Случайная категория товара
            product_category = random.choice(list(PRODUCTS.keys()))
            review = generate_review(sentiment, product_category)

            review["id"] = review_id
            review["date"] = random_date()
            review["rating"] = {
                "positive": random.choice([4, 5, 5]),
                "negative": random.choice([1, 2, 2]),
                "neutral": random.choice([3, 3, 4]),
            }[sentiment]

            reviews.append(review)
            review_id += 1

    # Перемешиваем отзывы
    random.shuffle(reviews)

    # Переназначаем ID после перемешивания
    for i, review in enumerate(reviews, 1):
        review["id"] = i

    return reviews


def save_dataset(reviews, output_dir, output_file):
    """Сохраняет датасет в JSON файл."""
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, output_file)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)

    return output_path


if __name__ == "__main__":
    print("🚀 Генерация датасета для ЛР №11...")
    print(f"   Количество отзывов: {NUM_REVIEWS}")
    print(f"   Доля сложных случаев: {COMPLEX_RATIO * 100:.0f}%")
    print(f"   Доля отзывов с шумом: {NOISE_RATIO * 100:.0f}%")
    print()

    # Генерируем датасет
    reviews = generate_dataset()

    # Сохраняем
    output_path = save_dataset(reviews, OUTPUT_DIR, OUTPUT_FILE)

    # Статистика
    sentiment_counts = {}
    for review in reviews:
        sentiment = review["sentiment"]
        sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1

    print()
    print("✅ Датасет успешно создан!")
    print(f"   Файл сохранен: {output_path}")
    print()
    print("📊 Фактическое распределение:")
    for sentiment, count in sorted(sentiment_counts.items()):
        print(
            f"   {sentiment}: {count} отзывов ({count / len(reviews) * 100:.1f}%)"
        )
    print()
    print("💡 Подсказка для студентов:")
    print(
        "   Загрузите файл reviews_sentiment.json и используйте поле 'sentiment'"
    )
    print("   для обучения модели классификации тональности.")
    print()
    print("🎯 Удачи в выполнении лабораторной работы!")
