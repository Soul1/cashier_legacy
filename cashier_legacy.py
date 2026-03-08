import datetime
import os

data_products = []
data_clients = []
data_sales = []
current_client_id = 1
current_product_id = 1
current_sale_id = 1
current_user = "admin"

SEPARATOR_WIDTH = 50
ENABLE_ACTION_LOGGING = os.getenv("ENABLE_ACTION_LOGGING") == "1"


class ActionLogger:
    def log(self, action, details=""):
        raise NotImplementedError


class FileActionLogger(ActionLogger):
    def __init__(self, log_file="cashier.log"):
        self.log_file = log_file

    def log(self, action, details=""):
        timestamp = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {action} | {details}\n")


class NullActionLogger(ActionLogger):
    def log(self, action, details=""):
        pass


logger = NullActionLogger()


def configure_default_logger():
    global logger
    if ENABLE_ACTION_LOGGING:
        logger = FileActionLogger("cashier.log")
    else:
        logger = NullActionLogger()


def configure_logger(new_logger):
    global logger
    logger = new_logger


def find_product_by_id(product_id: int):
    for prod in data_products:
        if prod["id"] == product_id:
            return prod
    return None


def find_client_by_id(client_id: int):
    for client in data_clients:
        if client["id"] == client_id:
            return client
    return None


def show_sales_for_date():
    date = input("Введите дату (ДД.ММ.ГГГГ): ")
    total = 0
    print(f"\nПродажи за {date}:")
    for sale in data_sales:
        if sale["date"] == date:
            product = find_product_by_id(sale["product_id"])
            product_name = product["name"] if product else "Неизвестно"

            client = find_client_by_id(sale["client_id"])
            client_name = client["name"] if client else "Неизвестно"

            print(
                f" {product_name} - {sale['quantity']} шт. - {sale['price']} руб. - Клиент: {client_name}"
            )
            total += sale["quantity"] * sale["price"]

    print(f"\nИтого: {total} руб.")


def add_new_product():
    global current_product_id

    print("\n=== Добавление товара ===")
    name = input("Название товара: ")
    category = input("Категория: ")
    price = input("Цена: ")

    new_product = {
        "id": current_product_id,
        "name": name,
        "category": category,
        "price": float(price),
        "in_stock": 0,
    }

    data_products.append(new_product)
    current_product_id += 1

    print(f"Товар добавлен. ID: {new_product['id']}")
    logger.log("ADD_PRODUCT", f"id={new_product['id']}, name={name}, category={category}")


def process_sale():
    global current_sale_id, current_client_id

    print("\nДоступные товары:")
    for prod in data_products:
        print(
            f"{prod['id']}: {prod['name']} - {prod['price']} руб. (в наличии: {prod['in_stock']})"
        )

    product_id = int(input("\nВыберите ID товара: "))
    selected_product = find_product_by_id(product_id)

    if not selected_product:
        logger.log("PROCESS_SALE_ERROR", f"product_id={product_id} not found")
        print("Товар не найден!")
        return

    quantity = int(input("Количество: "))
    if quantity > selected_product["in_stock"]:
        logger.log(
            "PROCESS_SALE_ERROR",
            f"product_id={product_id}, quantity={quantity}, reason=not_enough_stock",
        )
        print("Недостаточно на складе!")
        return

    print("\nКлиент:")
    print("1 - Постоянный клиент")
    print("2 - Новый клиент")
    print("3 - Без клиента (разовая покупка)")

    client_choice = input("Выберите: ")
    client_id = 0

    if client_choice == "1":
        phone = input("Введите телефон клиента: ")
        found = False
        for client in data_clients:
            if client["phone"] == phone:
                client_id = client["id"]
                found = True
                print(f"Найден клиент: {client['name']}")
                break
        if not found:
            logger.log("PROCESS_SALE_ERROR", f"client_phone={phone} not found")
            print("Клиент не найден")
            return

    elif client_choice == "2":
        name = input("Имя клиента: ")
        phone = input("Телефон: ")
        new_client = {
            "id": current_client_id,
            "name": name,
            "phone": phone,
            "total_purchases": 0,
        }
        data_clients.append(new_client)
        client_id = current_client_id
        current_client_id += 1
        print("Клиент добавлен")
        logger.log("ADD_CLIENT", f"id={client_id}, name={name}, phone={phone}")
    else:
        client_id = 0

    current_date = datetime.datetime.now().strftime("%d.%m.%Y")

    new_sale = {
        "id": current_sale_id,
        "product_id": product_id,
        "client_id": client_id,
        "quantity": quantity,
        "price": selected_product["price"],
        "date": current_date,
        "seller": current_user,
    }

    data_sales.append(new_sale)
    selected_product["in_stock"] -= quantity

    if client_id != 0:
        client = find_client_by_id(client_id)
        if client:
            client["total_purchases"] += quantity * selected_product["price"]

    current_sale_id += 1

    total = quantity * selected_product["price"]
    logger.log(
        "PROCESS_SALE",
        f"sale_id={new_sale['id']}, product_id={product_id}, quantity={quantity}, client_id={client_id}, total={total}",
    )
    print(f"\nПродажа оформлена! Сумма: {total} руб.")


def generate_report():
    print("\n=== Генерация отчета ===")
    print("1 - Отчет по товарам")
    print("2 - Отчет по клиентам")
    print("3 - Отчет по продажам")

    choice = input("Выберите отчет: ")

    if choice == "1":
        print("\n=== Отчет по товарам ===")
        for prod in data_products:
            total_sold = 0
            for sale in data_sales:
                if sale["product_id"] == prod["id"]:
                    total_sold += sale["quantity"]

            print(f"{prod['name']} ({prod['category']}):")
            print(f" Цена: {prod['price']} руб.")
            print(f" Остаток: {prod['in_stock']} шт.")
            print(f" Продано всего: {total_sold} шт.")
            print()
        logger.log("GENERATE_REPORT", "type=products")

    elif choice == "2":
        print("\n=== Отчет по клиентам ===")
        for client in data_clients:
            client_sales = []
            for sale in data_sales:
                if sale["client_id"] == client["id"]:
                    client_sales.append(sale)

            print(f"{client['name']} (тел: {client['phone']}):")
            print(f" Всего покупок на сумму: {client['total_purchases']} руб.")
            print(f" Количество покупок: {len(client_sales)}")
            print()
        logger.log("GENERATE_REPORT", "type=clients")

    elif choice == "3":
        print("\n=== Отчет по продажам ===")
        sales_by_date = {}
        for sale in data_sales:
            if sale["date"] not in sales_by_date:
                sales_by_date[sale["date"]] = 0
            sales_by_date[sale["date"]] += sale["quantity"] * sale["price"]

        for date, total in sales_by_date.items():
            print(f"{date}: {total} руб.")
        logger.log("GENERATE_REPORT", "type=sales")
    else:
        print("Неверный выбор")
        logger.log("GENERATE_REPORT_ERROR", f"invalid_choice={choice}")


def load_test_data():
    global current_product_id, current_client_id, current_sale_id

    test_products = [
        {"id": 1, "name": "Молоко", "category": "Молочные", "price": 80.0, "in_stock": 100},
        {"id": 2, "name": "Хлеб", "category": "Хлебобулочные", "price": 40.0, "in_stock": 50},
        {"id": 3, "name": "Яблоки", "category": "Фрукты", "price": 120.0, "in_stock": 30},
        {"id": 4, "name": "Сахар", "category": "Бакалея", "price": 60.0, "in_stock": 40},
    ]

    test_clients = [
        {"id": 1, "name": "Иванов Иван", "phone": "89161234567", "total_purchases": 0},
        {"id": 2, "name": "Петрова Мария", "phone": "89167654321", "total_purchases": 0},
    ]

    test_sales = [
        {
            "id": 1,
            "product_id": 1,
            "client_id": 1,
            "quantity": 2,
            "price": 80.0,
            "date": "15.03.2024",
            "seller": "admin",
        },
        {
            "id": 2,
            "product_id": 2,
            "client_id": 2,
            "quantity": 1,
            "price": 40.0,
            "date": "15.03.2024",
            "seller": "admin",
        },
    ]

    data_products.clear()
    data_clients.clear()
    data_sales.clear()

    data_products.extend(test_products)
    data_clients.extend(test_clients)
    data_sales.extend(test_sales)

    current_product_id = 5
    current_client_id = 3
    current_sale_id = 3

    print("Тестовые данные загружены!")
    logger.log("LOAD_TEST_DATA", "products=4, clients=2, sales=2")


def backup_data():
    with open("backup.txt", "w", encoding="utf-8") as f:
        f.write("=== ТОВАРЫ ===\n")
        for prod in data_products:
            f.write(
                f"{prod['id']}|{prod['name']}|{prod['category']}|{prod['price']}|{prod['in_stock']}\n"
            )

        f.write("\n=== КЛИЕНТЫ ===\n")
        for client in data_clients:
            f.write(
                f"{client['id']}|{client['name']}|{client['phone']}|{client['total_purchases']}\n"
            )

        f.write("\n=== ПРОДАЖИ ===\n")
        for sale in data_sales:
            f.write(
                f"{sale['id']}|{sale['product_id']}|{sale['client_id']}|{sale['quantity']}|{sale['price']}|{sale['date']}|{sale['seller']}\n"
            )

    print("Резервная копия создана: backup.txt")
    logger.log("BACKUP_DATA", "backup.txt created")


def show_main_menu():
    while True:
        print("\n" + "=" * SEPARATOR_WIDTH)
        print("АРМ КАССИРА - ГЛАВНОЕ МЕНЮ")
        print("=" * SEPARATOR_WIDTH)
        print("1 - Добавить товар")
        print("2 - Оформить продажу")
        print("3 - Показать продажи за дату")
        print("4 - Сгенерировать отчет")
        print("5 - Загрузить тестовые данные")
        print("6 - Создать резервную копию")
        print("7 - Выход")
        print("=" * SEPARATOR_WIDTH)

        choice = input("Выберите действие (1-7): ")

        if choice == "1":
            add_new_product()
        elif choice == "2":
            process_sale()
        elif choice == "3":
            show_sales_for_date()
        elif choice == "4":
            generate_report()
        elif choice == "5":
            load_test_data()
        elif choice == "6":
            backup_data()
        elif choice == "7":
            print("Выход из программы...")
            logger.log("EXIT", "user exited program")
            break
        else:
            print("Неверный выбор! Попробуйте еще раз.")
            logger.log("MENU_ERROR", f"invalid_choice={choice}")


if __name__ == "__main__":
    configure_default_logger()
    print("Загрузка системы учета продаж...")
    print("Версия: 1.0 (2005)")
    print("Автор: Сидоров И.И.")
    print()
    logger.log("START", f"user={current_user}")
    show_main_menu()
