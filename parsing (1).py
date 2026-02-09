from bs4 import BeautifulSoup
import time
import requests
import csv

# Таймаут для ожидания ответа от сервера
timeout = 20

# Имитации браузера
HEADER = {"User-Agent": "Mozilla/5.0"}

# Страницы с цитатами, начало с 1 страницы
page = 1
end_page = 10

# Пустой список, в будущем для добавления цитат
quote_list = []

for page in range(1, end_page + 1):

    # Формирование URL страницы, создания HEADER и получение HTML
    url = f"https://quotes.toscrape.com/page/{page}/"
    r = requests.get(url, headers=HEADER, timeout=timeout)
    soup = BeautifulSoup(r.content, "lxml")

    # Основной блок с цитатами
    blocks = soup.find_all("div", class_="quote")

    for block in blocks:

        # Извлечение данных из блока
        quote = block.find("span", class_="text")
        author = block.find("small", class_="author")
        tags = block.find_all("a", class_="tag")

        # Создание словаря с цитатами и добавление в список
        quote_list.append(
            {
                "num": len(quote_list) + 1,
                "quote": quote.get_text(),
                "author": author.get_text(),
                "tags": [tag.get_text() for tag in tags],
            }
        )

        #Задерка между запросами и добавлением цитат
        time.sleep(0.1)
        print(f"Цитата № {len(quote_list)} добавлена")
        
# Запись в CSV файл
    with open("Цитаты.csv", "w", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Номер", "Цитата", "Автор", "Теги"])
        
        for quote in quote_list:
            writer.writerow([quote["num"], quote["quote"], quote["author"], ", ".join(quote["tags"])])
    

