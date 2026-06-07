from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from .base import ScrapingStrategy


class SeleniumStrategy(ScrapingStrategy):
    """Fetches JavaScript-rendered pages using a headless Chrome browser."""

    def __init__(self, wait_seconds: int = 5):
        self._wait_seconds = wait_seconds
        self._options = self._build_options()

    def _build_options(self) -> Options:
        opts = Options()
        opts.add_argument("--headless")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        return opts

    def execute(self, url: str) -> str:
        driver = webdriver.Chrome(options=self._options)
        try:
            driver.get(url)
            WebDriverWait(driver, self._wait_seconds).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            return driver.page_source
        finally:
            driver.quit()
