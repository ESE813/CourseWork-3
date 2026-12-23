import requests
from datetime import datetime, timezone
from shapely.geometry import shape, Point
from .config import (
    OPENSKY_CLIENT_ID,
    OPENSKY_CLIENT_SECRET
)
from .database import get_countries, save_aircraft



TOKEN_URL = (
    "https://auth.opensky-network.org/auth/realms/opensky-network/"
    "protocol/openid-connect/token"
)

STATES_URL = "https://opensky-network.org/api/states/all"


def get_token():

    if not OPENSKY_CLIENT_ID or not OPENSKY_CLIENT_SECRET:
        return None

    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": OPENSKY_CLIENT_ID,
            "client_secret": OPENSKY_CLIENT_SECRET
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()["access_token"]

def get_aircraft():

    token = get_token()

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.get(
        STATES_URL,
        headers=headers,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    return data.get("states") or []

def process_aircraft():

    countries = get_countries()

    # Создаём геометрические объекты стран
    country_shapes = []

    for country_id, country_name, boundary in countries:

        country_shapes.append({
            "id": country_id,
            "name": country_name,
            "geometry": shape(boundary)
        })

    print("Получение данных OpenSky...")

    states = get_aircraft()

    print(f"Получено объектов: {len(states)}")

    saved = 0

    for state in states:

        # Проверяем наличие координат
        if state[5] is None or state[6] is None:
            continue

        # Исключаем самолёты на земле
        if state[8] is True:
            continue

        longitude = state[5]
        latitude = state[6]

        point = Point(longitude, latitude)

        # Определяем страну по координатам
        for country in country_shapes:

            if country["geometry"].covers(point):

                # Преобразуем Unix timestamp в datetime
                position_time = (
                    datetime.fromtimestamp(
                        state[4],
                        tz=timezone.utc
                    )
                    if state[4] is not None
                    else None
                )

                # Копируем данные, заменяя timestamp
                aircraft_state = list(state)
                aircraft_state[4] = position_time

                save_aircraft(
                    aircraft_state,
                    country["id"]
                )

                saved += 1

                print(
                    f"Самолёт {state[0]} "
                    f"над страной {country['name']}"
                )

                break

    print(f"Сохранено позиций: {saved}")

