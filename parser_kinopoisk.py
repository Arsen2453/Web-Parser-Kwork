import requests
from bs4 import BeautifulSoup  as BS 
import csv
import time
from typing import Dict, List, Optional, Any, Tuple

BASE_URL = "https://www.kinopoisk.ru/"
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = 20

soup = None

"Отправляет GET-запрос и возвращает объект BeautifulSoup или None в случае ошибки."""
try:
    response = requests.get(BASE_URL, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    print(response)

    # 2. 🌟 ДОБАВЛЯЕМ ЭТАП ПАРСИНГА
    soup = BS(response.text, 'html.parser')
except requests.exceptions.RequestException as e:
    print(f"❌ Ошибка при запросе к {BASE_URL}: {e}")

if soup:
    print("\nНачинаем извлечение данных...")

    all_li = soup.find_all("li")
    print(all_li)