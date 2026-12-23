import psycopg2
from psycopg2.extras import RealDictCursor

from .config import DB_CONFIG

class DBManager:

    def __init__(self):
        """Подключение к PostgreSQL."""
        self.conn = psycopg2.connect(**DB_CONFIG)

    def get_countries_and_aeroplanes_count(self):
        """
        Получает список стран и количество самолётов
        в воздушном пространстве каждой страны.
        """

        query = """
            WITH latest_positions AS (
                SELECT DISTINCT ON (aircraft_id)
                    aircraft_id,
                    country_id,
                    on_ground
                FROM aircraft_positions
                ORDER BY aircraft_id, created_at DESC, id DESC
            )
            SELECT
                c.country_name,
                COUNT(lp.aircraft_id) AS aeroplanes_count
            FROM countries c
            LEFT JOIN latest_positions lp
                ON c.id = lp.country_id
                AND lp.on_ground = FALSE
            GROUP BY c.id, c.country_name
            ORDER BY c.country_name;
        """

        with self.conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    def get_all_aeroplanes(self):
        """Получает список всех воздушных судов."""

        query = """
            WITH latest_positions AS (
                SELECT DISTINCT ON (aircraft_id)
                    aircraft_id,
                    latitude,
                    longitude,
                    altitude,
                    velocity,
                    vertical_rate,
                    on_ground,
                    position_time
                FROM aircraft_positions
                ORDER BY aircraft_id, created_at DESC, id DESC
            )
            SELECT
                a.id,
                a.icao24,
                a.callsign,
                a.origin_country,
                lp.latitude,
                lp.longitude,
                lp.altitude,
                lp.velocity,
                lp.vertical_rate,
                lp.on_ground,
                lp.position_time
            FROM aircraft a
            LEFT JOIN latest_positions lp
                ON a.id = lp.aircraft_id
            ORDER BY a.icao24;
        """

        with self.conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    def get_avg_speed(self):
        """Рассчитывает среднюю скорость самолётов."""

        query = """
            WITH latest_positions AS (
                SELECT DISTINCT ON (aircraft_id)
                    aircraft_id,
                    velocity,
                    on_ground
                FROM aircraft_positions
                ORDER BY aircraft_id, created_at DESC, id DESC
            )
            SELECT AVG(velocity) AS average_speed
            FROM latest_positions
            WHERE velocity IS NOT NULL
              AND on_ground = FALSE;
        """

        with self.conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            result = cursor.fetchone()

            return result["average_speed"]

    def get_aeroplanes_with_higher_speed(self):
        """
        Получает самолёты, скорость которых выше средней.
        """

        query = """
            WITH latest_positions AS (
                SELECT DISTINCT ON (aircraft_id)
                    aircraft_id,
                    velocity,
                    latitude,
                    longitude,
                    on_ground
                FROM aircraft_positions
                ORDER BY aircraft_id, created_at DESC, id DESC
            ),
            average_speed AS (
                SELECT AVG(velocity) AS avg_speed
                FROM latest_positions
                WHERE velocity IS NOT NULL
                  AND on_ground = FALSE
            )
            SELECT
                a.icao24,
                a.callsign,
                a.origin_country,
                lp.velocity
            FROM aircraft a
            JOIN latest_positions lp
                ON a.id = lp.aircraft_id
            CROSS JOIN average_speed av
            WHERE lp.velocity > av.avg_speed
              AND lp.on_ground = FALSE
            ORDER BY lp.velocity DESC;
        """

        with self.conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    def get_aeroplanes_with_keyword(self, keyword):
        """
        Ищет самолёты по символам в позывном.
        Например, ACA.
        """

        query = """
            SELECT
                icao24,
                callsign,
                origin_country
            FROM aircraft
            WHERE callsign ILIKE %s
            ORDER BY callsign;
        """

        with self.conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (f"%{keyword}%",))
            return cursor.fetchall()

    def close(self):
        """Закрывает соединение с базой данных."""

        if self.conn and not self.conn.closed:
            self.conn.close()

