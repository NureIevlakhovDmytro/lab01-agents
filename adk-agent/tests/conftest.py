"""Pytest не читає .env сам, тому ключ для інтеграційних тестів завантажуємо тут."""

from dotenv import load_dotenv

load_dotenv()
