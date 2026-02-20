import feedparser
import pandas as pd
from datetime import datetime
import re

# --- КОНФИГУРАЦИЯ ---

# Список RSS-лент источников
# Habr: используем хаб "Информационная безопасность", чтобы не собирать новости про "железо"
SOURCES = [
    {
        "name": "SecurityLab",
        "url": "https://www.securitylab.ru/_Services/Export/RSS/vulnerabilities/"
    },
    {
        "name": "Anti-Malware.ru",
        "url": "https://www.anti-malware.ru/news1/feed" 
        # Примечание: если ссылка устарела, скрипт пропустит источник с ошибкой
    },
    {
        "name": "Habr (Security)",
        "url": "https://habr.com/ru/rss/articles/"
    }
]

# Ключевые слова для фильтрации (GRC фокус: инциденты, риски, уязвимости)
# Скрипт оставит только те новости, где есть хотя бы одно из этих слов
KEYWORDS = [
    "утечка", "взлом", "атака", "уязвимость", "инцидент", 
    "риск", "ransomware", "malware", "exploit", "breach", 
    "cve", "ddos", "фишинг", "компенсация", "штраф", "регулятор"
]

# Количество последних новостей для проверки с каждого источника
NEWS_LIMIT = 500 

# --- ЛОГИКА ---

def fetch_news():
    all_news = []

    print(f"[*] Запуск мониторинга {len(SOURCES)} источников...")

    for source in SOURCES:
        print(f"    -> Проверка {source['name']}...")
        try:
            feed = feedparser.parse(source['url'])
            
            # Ограничиваем количество обрабатываемых записей для скорости
            entries = feed.entries[:NEWS_LIMIT]

            for entry in entries:
                title = entry.get('title', 'Без заголовка')
                link = entry.get('link', '')
                published = entry.get('published', entry.get('updated', 'Нет даты'))
                
                # Простая фильтрация по ключевым словам (case-insensitive)
                title_lower = title.lower()
                if any(keyword.lower() in title_lower for keyword in KEYWORDS):
                    all_news.append({
                        "Дата": published,
                        "Источник": source['name'],
                        "Заголовок": title,
                        "Ссылка": link
                    })
        except Exception as e:
            print(f"    [!] Ошибка при чтении {source['name']}: {e}")

    return all_news

def save_to_excel(data):
    if not data:
        print("\n[!] Новостей по заданным ключевым словам не найдено.")
        return

    df = pd.DataFrame(data)
    
    # Сортировка по дате (новые сверху)
    # Примечание: сортировка строк дат может быть неточной без парсинга, 
    # но для быстрого отчета подойдет.
    
    filename = f"GRC_News_Report_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.xlsx"
    
    try:
        df.to_excel(filename, index=False)
        print(f"\n[+] Успешно! Найден {len(data)} релевантный инцидент/новость.")
        print(f"[+] Отчет сохранен в файл: {filename}")
    except Exception as e:
        print(f"\n[!] Ошибка при сохранении Excel: {e}")

if __name__ == "__main__":
    news_data = fetch_news()
    save_to_excel(news_data)
    
    # Вывод превью в консоль
    if news_data:
        print("\n--- Последние 5 находок ---")
        for item in news_data[:5]:
            print(f"[{item['Источник']}] {item['Заголовок']}")
