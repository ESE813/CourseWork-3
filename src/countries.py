import requests
import time
from shapely.geometry import shape
from .config import COUNTRIES
from .database import save_country


URL = "https://nominatim.openstreetmap.org/search"

HEADERS = {
    "User-Agent": "AircraftTrackingProject/1.0"
}

def get_country_data(country_name):

    params = {
        "country": country_name,
        "format": "jsonv2",
        "polygon_geojson": 1,
        "addressdetails": 1,
        "limit": 1
    }

    response = requests.get(
        URL,
        params=params,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    results = response.json()

    if not results:
        print(f"Страна не найдена: {country_name}")
        return None

    result = results[0]

    boundary = result.get("geojson")

    if not boundary:
        print(f"Нет границ: {country_name}")
        return None

    geometry = shape(boundary)

    min_lon, min_lat, max_lon, max_lat = geometry.bounds

    return {
        "name": country_name,
        "code": result.get("address", {}).get("country_code", "").upper(),
        "min_lat": min_lat,
        "max_lat": max_lat,
        "min_lon": min_lon,
        "max_lon": max_lon,
        "boundary": boundary
    }

def load_countries():

    for country_name in COUNTRIES:

        print(f"Получение границ: {country_name}")

        try:
            country = get_country_data(country_name)

            if country:
                save_country(country)
                print(f"Страна сохранена: {country_name}")

        except requests.RequestException as error:
            print(f"Ошибка API: {error}")

        time.sleep(1.1)

