"""
Генератор датасета для Лабораторной работы №6
Тема: Обучение Word2Vec и визуализация семантического пространства
"""

import os
import shutil

BASE_DIR = "lab6_data"
if os.path.exists(BASE_DIR):
    shutil.rmtree(BASE_DIR)
os.makedirs(BASE_DIR)

# Тематические шаблоны для генерации связного корпуса
it_phrases = [
    "разработчик пишет чистый код на языке программирования",
    "сервер обрабатывает запросы и хранит данные в базе",
    "алгоритм машинного обучения анализирует большие данные",
    "тестировщик ищет баги в программном обеспечении",
    "архитектор проектирует структуру нейронной сети",
]

finance_phrases = [
    "инвестор покупает акции крупной компании на бирже",
    "банк выдает кредит под низкий процент бизнесу",
    "финансовый аналитик прогнозирует рост прибыли",
    "стартап привлекает венчурные инвестиции в проект",
    "трейдер следит за котировками валют на рынке",
]

sport_phrases = [
    "футболист забивает мяч в ворота соперника",
    "тренер разрабатывает тактику для спортивной команды",
    "олимпийский чемпион устанавливает новый мировой рекорд",
    "баскетболист бросает мяч в кольцо на последней секунде",
    "стадион заполнен болельщиками перед важным матчем",
]


def generate_corpus(phrases, category, count=20):
    texts = []
    for i in range(count):
        # Берем 3-4 случайные фразы и склеиваем их в один "документ"
        import random

        random.seed(i + hash(category))  # Для воспроизводимости
        selected = random.sample(phrases, 3)
        text = ". ".join(selected) + "."
        texts.append(text)
    return texts


# Генерируем и сохраняем в один большой файл (Word2Vec любит один большой текст или список предложений)
all_sentences = []
all_sentences.extend(generate_corpus(it_phrases, "IT"))
all_sentences.extend(generate_corpus(finance_phrases, "FIN"))
all_sentences.extend(generate_corpus(sport_phrases, "SPORT"))

with open(os.path.join(BASE_DIR, "corpus.txt"), "w", encoding="utf-8") as f:
    f.writelines(sentence + "\n" for sentence in all_sentences)

print(
    f"✅ Корпус создан: {len(all_sentences)} предложений в {BASE_DIR}/corpus.txt"
)
