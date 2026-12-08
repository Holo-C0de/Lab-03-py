from media_catalog.catalog import Catalog
from media_catalog.exceptions import CatalogError
from media_catalog.models import MediaItem
from media_catalog.storage import load_into, save_catalog


def print_help():
    """Выводит список доступных команд."""
    print("\nДоступные команды:")
    print("  add    - добавить новый элемент")
    print("  list   - показать все элементы")
    print("  get    - найти элемент по id")
    print("  remove - удалить элемент по id")
    print("  save   - сохранить каталог в JSON-файл")
    print("  load   - загрузить каталог из JSON-файла")
    print("  help   - показать это сообщение")
    print("  exit   - выйти из программы")


def main():
    catalog = Catalog()
    print("=== Каталог Медиатеки ===")
    print("Введите 'help', чтобы увидеть список команд.")

    while True:
        cmd = input("\n> ").strip().lower()

        try:
            if cmd == "help":
                print_help()

            elif cmd == "add":
                item = MediaItem(
                    id=input("id: ").strip(),
                    name=input("name: ").strip(),
                    category=input("category: ").strip(),
                    year=int(input("year: ").strip()),
                    media_type=input("media_type: ").strip(),
                    creator=input("creator: ").strip(),
                )
                catalog.add(item)
                print("Элемент добавлен.")

            elif cmd == "list":
                if len(catalog) == 0:
                    print("Каталог пуст.")
                else:
                    for item in catalog:
                        print(item)

            elif cmd == "get":
                item_id = input("id: ").strip()
                print(catalog.get(item_id))

            elif cmd == "remove":
                item_id = input("id: ").strip()
                catalog.remove(item_id)
                print("Удалено.")

            elif cmd == "save":
                path = input("Имя файла (например, data.json): ").strip()
                save_catalog(catalog, path)
                print("Сохранено.")

            elif cmd == "load":
                path = input("Имя файла: ").strip()
                load_into(catalog, path)
                print("Загружено.")

            elif cmd == "exit":
                print("Выход из программы...")
                break

            else:
                print("Неизвестная команда. Введите 'help' для списка команд.")

        except ValueError:
            print("Ошибка: год должен быть числом.")
        except CatalogError as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
