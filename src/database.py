import psycopg2
from .config import DB_CONFIG
from psycopg2.extras import Json



def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def save_country(country):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO countries (
            country_name,
            country_code,
            min_lat,
            max_lat,
            min_lon,
            max_lon,
            boundary
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """, (
        country["name"],
        country["code"],
        country["min_lat"],
        country["max_lat"],
        country["min_lon"],
        country["max_lon"],
        Json(country["boundary"])
    ))

    conn.commit()
    cursor.close()
    conn.close()

def get_countries():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, country_name, boundary
        FROM countries
    """)

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows

def save_aircraft(state, country_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO aircraft (
            icao24,
            callsign,
            origin_country
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (icao24)
        DO UPDATE SET
            callsign = EXCLUDED.callsign,
            origin_country = EXCLUDED.origin_country
        RETURNING id
    """, (
        state[0],
        state[1].strip() if state[1] else None,
        state[2]
    ))

    aircraft_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO aircraft_positions (
            aircraft_id,
            country_id,
            latitude,
            longitude,
            altitude,
            velocity,
            vertical_rate,
            on_ground,
            position_time
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        aircraft_id,
        country_id,
        state[6],
        state[5],
        state[7],
        state[9],
        state[11],
        state[8],
        state[4]
    ))

    conn.commit()

    cursor.close()
    conn.close()

