import requests
from bs4 import BeautifulSoup
import csv
import time
from typing import Dict, List, Optional, Any, Tuple





# --- ⚙️ КОНФИГУРАЦИЯ ---
BASE_URL = "https://hd-rezka.pro"
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = 20
PAGES_TO_SCRAPE = 2  # Сколько страниц парсить в выбранной категории
OUTPUT_FILENAME = "films_data.csv" # Имя файла теперь более общее

# --- 📋 ПОЛЯ CSV И ИХ СОПОСТАВЛЕНИЕ ---
CSV_FIELDS = [
    "Название (на русском)", "Оригинальное название","Рейтинг IMDb", "Жанр", "Год", "Страна",
    "Слоган", "Время", "Возраст", "Премьера (мир)", "Премьера (Россия)",
    "Режиссёр", "В ролях", "Перевод", "Качество (напр. WEB-DL)",
     "Описание"
]

KEY_MAPPING = {
    "Оригинальное название": "Оригинальное название",
    "Жанр": "Жанр", "Год": "Год", "Страна": "Страна", "Слоган": "Слоган",
    "Время": "Время", "Возраст": "Возраст", "Премьера Мир": "Премьера (мир)",
    "Премьера Россия": "Премьера (Россия)", "Режиссер": "Режиссёр",
    "В ролях": "В ролях", "Перевод": "Перевод"
}

# --- 🛠️ ФУНКЦИИ ---

def get_soup(url: str) -> Optional[BeautifulSoup]:
    """Отправляет GET-запрос и возвращает объект BeautifulSoup или None в случае ошибки."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        return BeautifulSoup(response.content, "lxml")
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка при запросе к {url}: {e}")
        return None

def fetch_categories(main_url: str) -> Dict[str, Dict[str, str]]:
    """Собирает все категории и подкатегории с главной страницы."""
    print("🔎 Собираю доступные категории...")
    soup = get_soup(main_url)
    if not soup:
        print("Не удалось загрузить главную страницу. Выход.")
        return {}

    categories = {}
    sidebar = soup.find("div", id="side-nav")
    if not sidebar:
        return {}
        
    nav_titles = sidebar.find_all("div", class_="nav-title")
    nav_menus = sidebar.find_all("ul", class_="nav-menu")

    for title, menu in zip(nav_titles, nav_menus):
        category_name = title.get_text(strip=True)
        categories[category_name] = {}
        for link in menu.find_all("a"):
            name = link.get_text(strip=True)
            href = BASE_URL + link["href"]
            categories[category_name][name] = href
            
    return categories

def get_user_selection(categories: Dict[str, Dict[str, str]]) -> Optional[str]:
    """Получает от пользователя выбор категории и подкатегории и возвращает URL."""
    # 1. Выбор основной категории
    print("\n📁 Доступные категории:")
    for category_name in categories:
        print(f"- {category_name}")
    
    while True:
        user_category = input("\n➡️ Введите название категории из списка выше: ").strip()
        if user_category in categories:
            break
        print("❌ Такой категории нет. Попробуйте еще раз.")

    # 2. Выбор подкатегории
    print(f"\n🔎 Доступные подкатегории для '{user_category}':")
    for subcat_name in categories[user_category]:
        print(f" - {subcat_name}")

    while True:
        user_subcategory = input("\n➡️ Введите название подкатегории: ").strip()
        if user_subcategory in categories[user_category]:
            selected_url = categories[user_category][user_subcategory]
            print(f"\n✅ Вы выбрали: {user_subcategory}. Ссылка для парсинга: {selected_url}")
            return selected_url
        print("❌ Такой подкатегории нет. Попробуйте еще раз.")


def scrape_film_details(film_url: str) -> Optional[Dict[str, Any]]:
    """Собирает детальную информацию об одном фильме."""
    soup = get_soup(film_url)
    if not soup:
        return None

    film_data = {field: "-" for field in CSV_FIELDS}

    print("\n==============================")
    print(f"🎬 {film_data.get('Название (на русском)', '-')}")
    print("==============================")

    for key in CSV_FIELDS:
        if key == "Описание":
            continue
        print(f"{key}: {film_data.get(key, '-')}")

    if film_data.get("Описание") and film_data["Описание"] != "-":
        print("\n📝 Описание:")
        print(film_data["Описание"])
    print("==============================\n")

    rus_title_tag = soup.find("h1", itemprop="name")
    if rus_title_tag:
        film_data["Название (на русском)"] = rus_title_tag.get_text(strip=True).replace("смотреть онлайн", "").strip()

    desc_block = soup.find("div", class_="full-text")
    if desc_block:
        film_data["Описание"] = desc_block.get_text(strip=True)

    for tag in soup.find_all("div", class_="m-meta"):
        if "m-qual" in tag.get("class", []):
            film_data["Качество (напр. WEB-DL)"] = tag.get_text(strip=True)
        elif "m-imdb" in tag.get("class", []):
            film_data["Рейтинг IMDb"] = tag.get_text(strip=True)

    info_table = soup.find("div", class_="fcols")
    if info_table:
        for item in info_table.find_all("div", class_="sd-line"):
            span = item.find("span")
            if not span: continue
            key = span.get_text(strip=True).rstrip(":")
            span.extract()
            value = item.get_text(strip=True)
            if key in KEY_MAPPING:
                film_data[KEY_MAPPING[key]] = value

    print(f"🎬 Собраны данные по фильму: '{film_data['Название (на русском)']}'")
    return film_data


def main():
    """Главная функция для запуска парсера."""
    categories = fetch_categories(BASE_URL)
    if not categories:
        return # Завершаем работу, если категории не найдены

    selected_url = get_user_selection(categories)
    if not selected_url:
        return

    all_film_links = []
    for page_num in range(1, PAGES_TO_SCRAPE + 1):
        page_url = f"{selected_url}page/{page_num}/"
        print(f"\n📄 Сканируем страницу {page_num}: {page_url}")
        
        soup = get_soup(page_url)
        if not soup: continue
            
        for block in soup.find_all("div", class_="short-img"):
            link_tag = block.find("div", class_="mask flex-col ps-link")
            if link_tag and link_tag.get("data-href"):
                all_film_links.append(link_tag["data-href"])

    if not all_film_links:
        print("⚠️ На этих страницах не найдено ссылок на фильмы.")
        return
        
    print(f"\n👍 Найдено {len(all_film_links)} ссылок. Начинаем сбор детальной информации...")
    
    all_film_data = []
    for link in all_film_links:
        details = scrape_film_details(link)
        if details:
            all_film_data.append(details)
        time.sleep(1)
    def clean_text(text: str) -> str:
        return text.replace("\n", " ").replace("\r", " ").strip()

    # ...



    def clean_text(text: str) -> str:
        return text.replace("\n", " ").replace("\r", " ").strip()

    if all_film_data:
        try:
            with open(OUTPUT_FILENAME, "w", newline='', encoding="utf-8-sig") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=CSV_FIELDS,
                    quoting=csv.QUOTE_ALL,          # ✅ Экранировать все поля кавычками
                    quotechar='"',                  # ✅ Кавычки вокруг значений
                    delimiter=',',                  # ✅ Разделитель — запятая
                    escapechar='\\'                 # (опционально) экранирование вложенных кавычек
                )
                writer.writeheader()
                cleaned_data = [
                    {key: clean_text(str(film.get(key, "-"))) for key in CSV_FIELDS}
                    for film in all_film_data
                ]
                writer.writerows(cleaned_data)
            print(f"\n✅ Успешно сохранено {len(all_film_data)} фильмов в файл '{OUTPUT_FILENAME}'")
        except IOError as e:
            print(f"❌ Ошибка при записи в файл: {e}")
    else:
        print("⚠️ Данные не собраны, CSV-файл не создан.")


if __name__ == "__main__":
    main()