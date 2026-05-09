from flask import Flask, request, jsonify
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time
import requests

app = Flask(__name__)

REGISTRATION = "FA23-BAI-021"
NEWS_SOURCE = "BBC News"


def summarize_text(text, sentences=3):
    text = text.split(".")
    summary = ". ".join(text[:sentences])
    return summary.strip()


def scrape_bbc(keyword):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=chrome_options)

    try:
        # BBC Search
        search_url = f"https://www.bbc.com/search?q={keyword}"

        driver.get(search_url)

        time.sleep(3)

        articles = driver.find_elements(By.TAG_NAME, "a")

        article_url = None

        for article in articles:
            href = article.get_attribute("href")

            if href and "/news/" in href:
                article_url = href
                break

        if not article_url:
            return {
                "error": "No article found"
            }

        # Open article
        driver.get(article_url)

        time.sleep(3)

        soup = BeautifulSoup(driver.page_source, "lxml")

        paragraphs = soup.find_all("p")

        content = " ".join([p.get_text() for p in paragraphs])

        summary = summarize_text(content)

        return {
            "registration": REGISTRATION,
            "newssource": NEWS_SOURCE,
            "keyword": keyword,
            "url": article_url,
            "summary": summary
        }

    finally:
        driver.quit()


@app.route("/get", methods=["GET"])
def get_news():
    keyword = request.args.get("keyword")

    if not keyword:
        return jsonify({
            "error": "Keyword parameter missing"
        }), 400

    result = scrape_bbc(keyword)

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7000)
