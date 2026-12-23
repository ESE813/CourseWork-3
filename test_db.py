from src.db_manager import DBManager

def main():

    db = DBManager()

    try:
        print("\n1. Страны и количество самолётов:")

        countries = db.get_countries_and_aeroplanes_count()

        for country in countries:
            print(dict(country))

        print("\n2. Все самолёты:")

        aircraft = db.get_all_aeroplanes()

        for plane in aircraft:
            print(dict(plane))

        print("\n3. Средняя скорость:")

        avg_speed = db.get_avg_speed()
        print(avg_speed)

        print("\n4. Самолёты быстрее средней скорости:")

        faster = db.get_aeroplanes_with_higher_speed()

        for plane in faster:
            print(dict(plane))

        print("\n5. Поиск по позывному ACA:")

        result = db.get_aeroplanes_with_keyword("ACA")

        for plane in result:
            print(dict(plane))

    finally:
        db.close()

if __name__ == "__main__":
    main()

