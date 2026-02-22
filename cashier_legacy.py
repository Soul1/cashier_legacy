import datetime

data_products = []
data_clients = []
data_sales = []
current_client_id = 1
current_product_id = 1
current_sale_id = 1
current_user = "admin"


def show_sales_for_date():
    date = input("Введите дату (ДД.ММ.ГГГГ): ")
    total = 0
    print(f"\nПродажи за {date}:")
    for sale in data_sales:
        if sale["date"] == date:
            product_name = "Неизвестно"
            for prod in data_products:
                if prod["id"] == sale["product_id"]:
                    product_name = prod["name"]
                    break

            client_name = "Неизвестно"
            for cl in data_clients:
                if cl["id"] == sale["client_id"]:
                    client_name = cl["name"]
                    break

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


def process_sale():
    global current_sale_id

    print("\nДоступные товары:")
    for prod in data_products:
        print(
            f"{prod['id']}: {prod['name']} - {prod['price']} руб. (в наличии: {prod['in_stock']})"
        )

    product_id = int(input("\nВыберите ID товара: "))

    selected_product = None
    for prod in data_products:
        if prod["id"] == product_id:
            selected_product = prod
            break

    if not selected_product:
        print("Товар не найден!")
        return

    quantity = int(input("Количество: "))
    if quantity > selected_product["in_stock"]:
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
            print("Клиент не найден")
            return
    elif client_choice == "2":
        global current_client_id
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
    else:
        client_id = 0

    from datetime import datetime

    current_date = datetime.now().strftime("%d.%m.%Y")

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

    for prod in data_products:
        if prod["id"] == product_id:
            prod["in_stock"] -= quantity
            break

    if client_id != 0:
        for client in data_clients:
            if client["id"] == client_id:
                client["total_purchases"] += quantity * selected_product["price"]
                break

    current_sale_id += 1

    total = quantity * selected_product["price"]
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

    elif choice == "3":
        print("\n=== Отчет по продажам ===")
        sales_by_date = {}
        for sale in data_sales:
            if sale["date"] not in sales_by_date:
                sales_by_date[sale["date"]] = 0
            sales_by_date[sale["date"]] += sale["quantity"] * sale["price"]

        for date, total in sales_by_date.items():
            print(f"{date}: {total} руб.")
    else:
        print("Неверный выбор")


def load_test_data():
    global current_product_id, current_client_id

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

    data_products.extend(test_products)
    data_clients.extend(test_clients)
    data_sales.extend(test_sales)

    current_product_id = 5
    current_client_id = 3
    print("Тестовые данные загружены!")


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

SEPARATOR_WIDTH = 50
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
            break
        else:
            print("Неверный выбор! Попробуйте еще раз.")

if __name__ == "__main__":
    print("Загрузка системы учета продаж...")
    print("Версия: 1.0 (2005)")
    print("Автор: Сидоров И.И.")
    print()
    show_main_menu()