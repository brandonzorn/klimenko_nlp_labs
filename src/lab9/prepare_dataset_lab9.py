"""
Генератор датасета для Лабораторной работы №9
"Обучение без учителя: Кластеризация новостного корпуса"

Создает реалистичный корпус из 500 новостных статей на русском языке,
принадлежащих к 5 скрытым тематикам: Спорт, Политика, Технологии, Экономика, Культура.

10-15% новостей являются "пограничными" — содержат элементы из 2 тем,
что усложняет задачу кластеризации и делает датасет более реалистичным.

Использование:
    python prepare_dataset_lab9.py

Результат:
    Создает папку lab9_data/ с файлом news_corpus.json

Автор: Преподаватель курса NLP
Версия: 1.0
"""

import json
import os
import random
from datetime import datetime, timedelta

# Фиксируем seed для воспроизводимости результатов
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================
NUM_ARTICLES = 500  # Общее количество новостей
MIXED_RATIO = 0.12  # Доля "смешанных" новостей (12%)
OUTPUT_DIR = "lab9_data"
OUTPUT_FILE = "news_corpus.json"

# ============================================================
# ТЕМЫ И ИХ МАРКЕРЫ
# ============================================================
TOPICS = {
    "sport": {
        "name": "Спорт",
        "sources": ["Спорт-Экспресс", "Чемпионат.com", "Матч ТВ", "Р-Спорт"],
        "keywords": [
            "футбол",
            "хоккей",
            "матч",
            "победа",
            "поражение",
            "тренер",
            "чемпионат",
            "сборная",
            "гол",
            "турнир",
            "спортсмен",
            "игрок",
            "команда",
            "стадион",
            "счет",
            "игра",
            "первенство",
            "лига",
            "нападающий",
            "вратарь",
            "защитник",
            "полузащитник",
            "дерби",
            "трансфер",
            "контракт",
            "отборочный",
            "финал",
            "полуфинал",
        ],
        "templates": [
            "Сборная России одержала уверенную победу в матче отборочного турнира со счетом {score}.",
            "Главный тренер команды заявил, что игроки показали отличный уровень подготовки.",
            "Нападающий забил решающий гол на {minute}-й минуте встречи, принеся победу своей команде.",
            "Чемпионат мира по {sport_type} пройдет в следующем году в нескольких городах страны.",
            "Клуб объявил о подписании контракта с известным спортсменом на сумму {amount} миллионов рублей.",
            "В полуфинальном матче команда продемонстрировала высокую скорость и точность передач.",
            "Вратарь отразил три пенальти и был признан лучшим игроком матча.",
            "Турнир собрал более {number} команд из разных стран мира.",
            "Спортсмен установил новый рекорд в беге на {distance} метров.",
            "Дерби между принципиальными соперниками завершилось вничью со счетом {score}.",
            "Руководство клуба рассматривает возможность смены главного тренера после серии неудач.",
            "Молодежная сборная показала достойный результат на международном первенстве.",
            "Матч посетили более {number} зрителей, что стало рекордом сезона.",
            "Команда готовится к важной игре, проводя интенсивные тренировки на базе.",
            "Известный спортсмен объявил о завершении карьеры после {number} лет в профессиональном спорте.",
        ],
        "sport_types": [
            "футболу",
            "хоккею",
            "баскетболу",
            "волейболу",
            "теннису",
        ],
    },
    "politics": {
        "name": "Политика",
        "sources": ["РИА Новости", "ТАСС", "Коммерсантъ", "Ведомости"],
        "keywords": [
            "президент",
            "закон",
            "правительство",
            "парламент",
            "выборы",
            "министр",
            "депутаты",
            "голосование",
            "государство",
            "политика",
            "партия",
            "совет",
            "указ",
            "инициатива",
            "реформа",
            "санкции",
            "переговоры",
            "визит",
            "встреча",
            "соглашение",
            "комитет",
        ],
        "templates": [
            "Президент подписал закон, направленный на поддержку {target_group}.",
            "Парламент рассмотрит законопроект о реформе {sphere} на ближайшем заседании.",
            "Министр заявил, что правительство планирует увеличить финансирование {sphere} на {percent}%.",
            "Депутаты проголосовали за принятие поправок к федеральному закону.",
            "На встрече обсуждались вопросы сотрудничества в области {sphere}.",
            "Глава государства провел совещание с членами правительства по вопросам {sphere}.",
            "Новая инициатива предполагает создание рабочих мест в {number} регионах страны.",
            "Комитет по {sphere} рекомендовал принять законопроект к рассмотрению.",
            "Международные переговоры завершились подписанием соглашения о сотрудничестве.",
            "Партия выдвинула кандидата на предстоящих выборах в {sphere}.",
            "Правительство утвердило программу развития {sphere} до {year} года.",
            "Министр иностранных дел провел встречу с коллегами из дружественных стран.",
            "Закон вступит в силу с {date}, затрагивая интересы миллионов граждан.",
            "Совет Федерации одобрил законопроект после длительных обсуждений.",
            "Реформа {sphere} направлена на повышение эффективности государственного управления.",
        ],
        "targets": [
            "молодежи",
            "семей",
            "предпринимателей",
            "пенсионеров",
            "ученых",
        ],
        "spheres": [
            "образования",
            "здравоохранения",
            "экономики",
            "обороны",
            "науки",
        ],
    },
    "tech": {
        "name": "Технологии",
        "sources": ["Хабр", "3DNews", "iXBT", "CNews", "Хайтек"],
        "keywords": [
            "смартфон",
            "процессор",
            "разработка",
            "IT",
            "компания",
            "релиз",
            "приложение",
            "алгоритм",
            "нейросеть",
            "технология",
            "инновация",
            "программа",
            "обновление",
            "интерфейс",
            "платформа",
            "сервис",
            "искусственный интеллект",
            "машинное обучение",
            "чип",
            "гаджет",
        ],
        "templates": [
            "Компания представила новый {device} с улучшенными характеристиками и {feature}.",
            "Разработчики выпустили обновление {software}, исправляющее критические ошибки.",
            "Новый процессор обеспечивает прирост производительности на {percent}% по сравнению с предыдущим поколением.",
            "Искусственный интеллект научился {task} с точностью {percent}%.",
            "Приложение для {platform} получило новый интерфейс и дополнительные функции.",
            "Стартап привлек инвестиции в размере {amount} миллионов долларов на развитие {sphere}.",
            "Исследователи создали алгоритм, способный {task} в {number} раз быстрее существующих решений.",
            "Нейросеть демонстрирует впечатляющие результаты в области {sphere}.",
            "Компания анонсировала выход нового {device} в {quarter} квартале следующего года.",
            "Технология {tech} позволяет {benefit} без дополнительных затрат.",
            "Обновление прошивки добавляет поддержку новых функций и улучшает стабильность работы.",
            "Разработчики открыли исходный код {software} для сообщества.",
            "Новый сервис использует машинное обучение для {task}.",
            "Гаджет получил высокую оценку экспертов за {feature} и удобство использования.",
            "Платформа для {sphere} теперь доступна на русском языке.",
        ],
        "devices": ["смартфон", "ноутбук", "планшет", "часы", "наушники"],
        "software": [
            "операционной системы",
            "приложения",
            "браузера",
            "редактора",
        ],
        "tasks": [
            "распознавать объекты на изображениях",
            "анализировать большие объемы данных",
            "автоматизировать рутинные задачи",
            "переводить текст между языками",
            "оптимизировать энергопотребление",
        ],
        "features": [
            "улучшенной камерой",
            "увеличенным временем работы",
            "более мощным процессором",
            "новым дизайном",
            "расширенной функциональностью",
        ],
    },
    "economy": {
        "name": "Экономика",
        "sources": ["РБК", "Форбс", "Финанз.ру", "Ведомости", "Коммерсантъ"],
        "keywords": [
            "рынок",
            "акции",
            "банк",
            "рубль",
            "инфляция",
            "ВВП",
            "инвестиции",
            "курс",
            "компания",
            "бизнес",
            "прибыль",
            "доход",
            "налог",
            "бюджет",
            "экспорт",
            "импорт",
            "цена",
            "спрос",
            "предложение",
            "капитал",
            "дивиденды",
        ],
        "templates": [
            "Курс рубля {action} на {percent}% по отношению к доллару на торгах {date}.",
            "Центральный банк принял решение {decision} ключевую ставку на {percent} процентных пункта.",
            "Инфляция в {month} составила {percent}% в годовом выражении.",
            "Компания сообщила о росте прибыли на {percent}% по итогам квартала.",
            "Объем ВВП вырос на {percent}% по сравнению с аналогичным периодом прошлого года.",
            "Инвесторы вложили {amount} миллиардов рублей в {sphere}.",
            "Цены на {product} {action} на {percent}% за последний месяц.",
            "Экспорт {product} увеличился на {percent}% благодаря росту спроса.",
            "Банк запустил новую программу кредитования для {target}.",
            "Рынок {market} показал положительную динамику по итогам недели.",
            "Дивиденды компании составили {amount} рублей на акцию.",
            "Бюджет {sphere} увеличен на {percent}% в следующем году.",
            "Компания объявила о сокращении {number} рабочих мест в связи с реорганизацией.",
            "Объем инвестиций в {sphere} достиг рекордных {amount} миллиардов рублей.",
            "Аналитики прогнозируют {forecast} рынка в ближайшие месяцы.",
        ],
        "actions": ["вырос", "упал", "стабилизировался", "укрепился", "ослаб"],
        "decisions": ["повысить", "снизить", "сохранить"],
        "products": ["нефть", "газ", "металлы", "зерно", "нефтепродукты"],
        "markets": ["акций", "облигаций", "валюты", "недвижимости", "товаров"],
        "targets": [
            "малого бизнеса",
            "крупных компаний",
            "населения",
            "регионов",
        ],
    },
    "culture": {
        "name": "Культура",
        "sources": ["Культура.ТВ", "Афиша", "Российская газета", "Театрал"],
        "keywords": [
            "фильм",
            "театр",
            "выставка",
            "концерт",
            "режиссер",
            "премьера",
            "музей",
            "артист",
            "фестиваль",
            "спектакль",
            "книга",
            "писатель",
            "художник",
            "галерея",
            "оркестр",
            "балет",
            "опера",
            "кино",
            "музыка",
            "литература",
            "искусство",
        ],
        "templates": [
            "Премьера нового фильма режиссера {director} состоялась на кинофестивале.",
            "Выставка {artist} открылась в главном музее города и продлится до {date}.",
            "Театр представил новую постановку пьесы {play}, получившую восторженные отзывы критиков.",
            "Концерт {musician} собрал аншлаг в концертном зале на {number} мест.",
            "Фестиваль {festival} пройдет в {city} с {date} по {date2}.",
            "Новая книга писателя {writer} стала бестселлером первой недели продаж.",
            "Балет {ballet} в исполнении труппы театра получил высшие оценки зрителей.",
            "Опера {opera} была поставлена в новом прочтении режиссером {director}.",
            "Оркестр под управлением {conductor} исполнил произведения {composer}.",
            "Галерея представила коллекцию работ {artist}, охватывающую {number} лет творчества.",
            "Фильм получил {number} наград на международном кинофестивале.",
            "Артист {actor} исполнил главную роль в новой театральной постановке.",
            "Литературный фестиваль собрал более {number} писателей и поэтов из разных стран.",
            "Музей приобрел уникальную коллекцию {collection} за {amount} миллионов рублей.",
            "Музыкальный альбом {musician} возглавил чарты продаж в первую неделю релиза.",
        ],
        "directors": ["Иванова", "Петрова", "Сидорова", "Козлова", "Новикова"],
        "artists": [
            "известного художника",
            "молодого живописца",
            "мастера авангарда",
        ],
        "musicians": [
            "популярного исполнителя",
            "рок-группы",
            "джазового коллектива",
        ],
        "writers": [
            "известного прозаика",
            "молодого поэта",
            "лауреата премии",
        ],
        "festivals": [
            "кинофестиваль",
            "музыкальный форум",
            "театральный смотр",
            "литературный фестиваль",
        ],
        "ballets": [
            "«Лебединое озеро»",
            "«Щелкунчик»",
            "«Жизель»",
            "«Ромео и Джульетта»",
        ],
        "operas": [
            "«Евгений Онегин»",
            "«Пиковая дама»",
            "«Борис Годунов»",
            "«Князь Игорь»",
        ],
    },
}

# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================


def random_date(start_date="2024-01-01", end_date="2024-12-31"):
    """Генерирует случайную дату в указанном диапазоне."""
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")


def random_score():
    """Генерирует случайный счет матча."""
    return f"{random.randint(0, 5)}:{random.randint(0, 3)}"


def random_amount(min_val=10, max_val=500):
    """Генерирует случайную сумму."""
    return random.randint(min_val, max_val)


def generate_title(topic_data):
    """Генерирует заголовок новости на основе темы."""
    templates = [
        "В {sphere} произошли важные изменения",
        "Эксперты оценили ситуацию в {sphere}",
        "Новые developments в {sphere}: что нужно знать",
        "{sphere}: главные события недели",
        "Как {sphere} повлияет на жизнь граждан",
    ]

    # Выбираем ключевое слово для заголовка
    keyword = random.choice(topic_data["keywords"][:10])

    # Формируем заголовок
    title_templates = [
        f"{keyword.capitalize()}: основные новости и события",
        f"Что происходит в сфере: {keyword}",
        f"Важные изменения: {keyword}",
        f"{keyword} — главное за неделю",
        f"Эксперты о ситуации с {keyword}",
    ]

    return random.choice(title_templates)


def generate_article_body(
    topic_key, topic_data, is_mixed=False, secondary_topic=None
):
    """
    Генерирует тело новости на основе шаблонов темы.
    Если is_mixed=True, добавляет элементы из второй темы.
    """
    # Определяем длину новости (3-8 предложений)
    num_sentences = random.randint(3, 8)

    sentences = []

    # Генерируем предложения из основной темы
    templates = topic_data["templates"]
    for _ in range(num_sentences):
        template = random.choice(templates)
        sentence = fill_template(template, topic_key, topic_data)
        sentences.append(sentence)

    # Если новость "смешанная", добавляем 1-2 предложения из второй темы
    if is_mixed and secondary_topic:
        secondary_data = TOPICS[secondary_topic]
        secondary_templates = secondary_data["templates"]
        num_mixed = random.randint(1, 2)
        for _ in range(num_mixed):
            template = random.choice(secondary_templates)
            sentence = fill_template(template, secondary_topic, secondary_data)
            # Вставляем в случайную позицию
            insert_pos = random.randint(1, len(sentences) - 1)
            sentences.insert(insert_pos, sentence)

    return " ".join(sentences)


def fill_template(template, topic_key, topic_data):
    """Заполняет шаблон случайными значениями из соответствующих полей."""
    result = template

    # Заполняем плейсхолдеры в зависимости от темы
    if "{score}" in result:
        result = result.replace("{score}", random_score())
    if "{minute}" in result:
        result = result.replace("{minute}", str(random.randint(1, 90)))
    if "{amount}" in result:
        result = result.replace("{amount}", str(random_amount()))
    if "{number}" in result:
        result = result.replace("{number}", str(random.randint(10, 1000)))
    if "{percent}" in result:
        result = result.replace("{percent}", str(random.randint(1, 30)))
    if "{year}" in result:
        result = result.replace("{year}", str(random.randint(2025, 2030)))
    if "{date}" in result:
        result = result.replace("{date}", random_date())
    if "{date2}" in result:
        result = result.replace("{date2}", random_date())
    if "{quarter}" in result:
        result = result.replace(
            "{quarter}", random.choice(["I", "II", "III", "IV"])
        )

    # Тематически-специфичные замены
    if topic_key == "sport":
        if "{sport_type}" in result:
            result = result.replace(
                "{sport_type}", random.choice(topic_data["sport_types"])
            )
    elif topic_key == "politics":
        if "{target_group}" in result:
            result = result.replace(
                "{target_group}", random.choice(topic_data["targets"])
            )
        if "{sphere}" in result:
            result = result.replace(
                "{sphere}", random.choice(topic_data["spheres"])
            )
    elif topic_key == "tech":
        if "{device}" in result:
            result = result.replace(
                "{device}", random.choice(topic_data["devices"])
            )
        if "{software}" in result:
            result = result.replace(
                "{software}", random.choice(topic_data["software"])
            )
        if "{task}" in result:
            result = result.replace(
                "{task}", random.choice(topic_data["tasks"])
            )
        if "{feature}" in result:
            result = result.replace(
                "{feature}", random.choice(topic_data["features"])
            )
    elif topic_key == "economy":
        if "{action}" in result:
            result = result.replace(
                "{action}", random.choice(topic_data["actions"])
            )
        if "{decision}" in result:
            result = result.replace(
                "{decision}", random.choice(topic_data["decisions"])
            )
        if "{product}" in result:
            result = result.replace(
                "{product}", random.choice(topic_data["products"])
            )
        if "{market}" in result:
            result = result.replace(
                "{market}", random.choice(topic_data["markets"])
            )
        if "{target}" in result:
            result = result.replace(
                "{target}", random.choice(topic_data["targets"])
            )
        if "{forecast}" in result:
            result = result.replace(
                "{forecast}",
                random.choice(["рост", "стабилизацию", "коррекцию"]),
            )
    elif topic_key == "culture":
        if "{director}" in result:
            result = result.replace(
                "{director}", random.choice(topic_data["directors"])
            )
        if "{artist}" in result:
            result = result.replace(
                "{artist}", random.choice(topic_data["artists"])
            )
        if "{musician}" in result:
            result = result.replace(
                "{musician}", random.choice(topic_data["musicians"])
            )
        if "{writer}" in result:
            result = result.replace(
                "{writer}", random.choice(topic_data["writers"])
            )
        if "{festival}" in result:
            result = result.replace(
                "{festival}", random.choice(topic_data["festivals"])
            )
        if "{ballet}" in result:
            result = result.replace(
                "{ballet}", random.choice(topic_data["ballets"])
            )
        if "{opera}" in result:
            result = result.replace(
                "{opera}", random.choice(topic_data["operas"])
            )

    return result


def add_noise(text, noise_level=0.05):
    """Добавляет реалистичный шум в текст (опечатки, лишние пробелы)."""
    # С вероятностью noise_level добавляем лишний пробел
    if random.random() < noise_level:
        words = text.split()
        if len(words) > 2:
            pos = random.randint(1, len(words) - 1)
            words.insert(pos, "")
            text = " ".join(words)

    # С вероятностью noise_level добавляем опечатку (замена буквы)
    if random.random() < noise_level and len(text) > 10:
        words = text.split()
        word_idx = random.randint(0, len(words) - 1)
        word = words[word_idx]
        if len(word) > 3:
            char_idx = random.randint(1, len(word) - 2)
            # Заменяем на соседнюю букву (упрощенно)
            word_list = list(word)
            word_list[char_idx] = random.choice(
                "абвгдежзийклмнопрстуфхцчшщъыьэюя"
            )
            words[word_idx] = "".join(word_list)
            text = " ".join(words)

    return text


# ============================================================
# ГЛАВНАЯ ФУНКЦИЯ ГЕНЕРАЦИИ
# ============================================================


def generate_dataset():
    """Генерирует полный датасет новостей."""
    articles = []
    topic_keys = list(TOPICS.keys())

    # Определяем количество новостей для каждой темы
    num_per_topic = NUM_ARTICLES // len(topic_keys)
    remainder = NUM_ARTICLES % len(topic_keys)

    # Распределяем новости по темам (примерно поровну)
    topic_counts = {topic: num_per_topic for topic in topic_keys}
    for i in range(remainder):
        topic_counts[topic_keys[i]] += 1

    # Генерируем "чистые" новости (без смешивания)
    num_clean = int(NUM_ARTICLES * (1 - MIXED_RATIO))
    num_mixed = NUM_ARTICLES - num_clean

    article_id = 1

    # Генерируем чистые новости
    for topic_key in topic_keys:
        topic_data = TOPICS[topic_key]
        count = int(topic_counts[topic_key] * (1 - MIXED_RATIO))

        for _ in range(count):
            title = generate_title(topic_data)
            text = generate_article_body(topic_key, topic_data, is_mixed=False)
            text = add_noise(text)

            article = {
                "id": article_id,
                "title": title,
                "text": text,
                "date": random_date(),
                "source": random.choice(topic_data["sources"]),
                "hidden_topic": topic_key,
                "is_mixed": False,
            }
            articles.append(article)
            article_id += 1

    # Генерируем смешанные новости
    for _ in range(num_mixed):
        # Выбираем основную и вторичную темы
        primary_topic = random.choice(topic_keys)
        secondary_topic = random.choice(
            [t for t in topic_keys if t != primary_topic]
        )

        primary_data = TOPICS[primary_topic]
        title = generate_title(primary_data)
        text = generate_article_body(
            primary_topic,
            primary_data,
            is_mixed=True,
            secondary_topic=secondary_topic,
        )
        text = add_noise(text)

        article = {
            "id": article_id,
            "title": title,
            "text": text,
            "date": random_date(),
            "source": random.choice(primary_data["sources"]),
            "hidden_topic": primary_topic,
            "secondary_topic": secondary_topic,
            "is_mixed": True,
        }
        articles.append(article)
        article_id += 1

    # Перемешиваем новости (чтобы темы не шли блоками)
    random.shuffle(articles)

    # Переназначаем ID после перемешивания
    for i, article in enumerate(articles, 1):
        article["id"] = i

    return articles


# ============================================================
# СОХРАНЕНИЕ ДАННЫХ
# ============================================================


def save_dataset(articles, output_dir, output_file):
    """Сохраняет датасет в JSON файл."""
    # Создаем директорию, если её нет
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, output_file)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)

    return output_path


# ============================================================
# ТОЧКА ВХОДА
# ============================================================

if __name__ == "__main__":
    print("🚀 Генерация датасета для ЛР №9...")
    print(f"   Количество новостей: {NUM_ARTICLES}")
    print(f"   Темы: {', '.join([t['name'] for t in TOPICS.values()])}")
    print(f"   Доля смешанных новостей: {MIXED_RATIO * 100:.0f}%")
    print()

    # Генерируем датасет
    articles = generate_dataset()

    # Сохраняем
    output_path = save_dataset(articles, OUTPUT_DIR, OUTPUT_FILE)

    # Статистика
    topic_counts = {}
    mixed_count = 0
    for article in articles:
        topic = article["hidden_topic"]
        topic_counts[topic] = topic_counts.get(topic, 0) + 1
        if article.get("is_mixed", False):
            mixed_count += 1

    print("✅ Датасет успешно создан!")
    print(f"   Файл сохранен: {output_path}")
    print()
    print("📊 Статистика:")
    print(f"   Всего новостей: {len(articles)}")
    print(
        f"   Смешанных новостей: {mixed_count} ({mixed_count / len(articles) * 100:.1f}%)"
    )
    print()
    print("   Распределение по темам:")
    for topic_key, count in sorted(topic_counts.items()):
        topic_name = TOPICS[topic_key]["name"]
        print(f"     - {topic_name}: {count} новостей")
    print()
    print("💡 Подсказка для студентов:")
    print("   Загрузите файл news_corpus.json и изучите структуру данных.")
    print(
        "   Ваша задача — обнаружить скрытые тематические группы без использования поля 'hidden_topic'."
    )
    print()
    print("🎯 Удачи в выполнении лабораторной работы!")
