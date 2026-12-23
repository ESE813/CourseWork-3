from src.countries import load_countries
from src.aircraft import process_aircraft


def main():

    print("AIRCRAFT TRACKING SYSTEM")

    print("\nЭТАП 1. Загрузка стран")

    load_countries()

    print("\nЭТАП 2. Получение самолётов")

    process_aircraft()

    print("\nПроект успешно завершён!")

if __name__ == "__main__":
    main()

