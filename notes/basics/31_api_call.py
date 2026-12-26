import os

# Preatty print per migliorare la formattazione dei log in terminale
from pprint import pprint

import requests
from dotenv import load_dotenv

# Caricare env variable
load_dotenv()

# Recuperare .env variable
API_KEY = os.getenv("API_KEY")
API_KEY = os.environ.get("API_KEY")
API_URL = (
    f"https://api.openweathermap.org/data/2.5/weather?appid={API_KEY}&units=imperial"
)


def get_current_weather():
    city = input("\n Enter a city name:\n")

    request_url = f"{API_URL}&q={city}"

    weather_data = requests.get(request_url).json()
    pprint(weather_data)


if __name__ == "__main__":
    get_current_weather()
