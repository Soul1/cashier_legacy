import importlib
import io
from contextlib import redirect_stdout

import cashier_legacy


def reload_legacy():
    legacy = importlib.reload(cashier_legacy)
    legacy.configure_logger(legacy.NullActionLogger())
    return legacy


def test_load_test_data_populates_expected_counts():
    legacy = reload_legacy()

    legacy.load_test_data()

    assert len(legacy.data_products) == 4
    assert len(legacy.data_clients) == 2
    assert len(legacy.data_sales) == 2
    assert legacy.current_product_id == 5
    assert legacy.current_client_id == 3
    assert legacy.current_sale_id == 3


def test_show_sales_for_date_prints_sales_for_15032024(monkeypatch):
    legacy = reload_legacy()
    legacy.load_test_data()

    monkeypatch.setattr("builtins.input", lambda _: "15.03.2024")

    buf = io.StringIO()
    with redirect_stdout(buf):
        legacy.show_sales_for_date()
    out = buf.getvalue()

    assert "Продажи за 15.03.2024" in out
    assert "Молоко" in out
    assert "Хлеб" in out
    assert "Клиент:" in out
    assert "Итого: 200.0 руб." in out


def test_generate_report_sales_section(monkeypatch):
    legacy = reload_legacy()
    legacy.load_test_data()

    monkeypatch.setattr("builtins.input", lambda _: "3")

    buf = io.StringIO()
    with redirect_stdout(buf):
        legacy.generate_report()
    out = buf.getvalue()

    assert "=== Генерация отчета ===" in out
    assert "=== Отчет по продажам ===" in out
    assert "15.03.2024: 200.0 руб." in out


def test_process_sale_decrements_stock_and_creates_sale(monkeypatch):
    legacy = reload_legacy()
    legacy.load_test_data()

    inputs = iter(["1", "3", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    before_sales = len(legacy.data_sales)
    before_stock = legacy.find_product_by_id(1)["in_stock"]

    buf = io.StringIO()
    with redirect_stdout(buf):
        legacy.process_sale()
    out = buf.getvalue()

    after_sales = len(legacy.data_sales)
    after_stock = legacy.find_product_by_id(1)["in_stock"]

    assert "Продажа оформлена!" in out
    assert after_sales == before_sales + 1
    assert after_stock == before_stock - 3


def test_backup_data_creates_expected_file(tmp_path, monkeypatch):
    legacy = reload_legacy()
    legacy.load_test_data()

    monkeypatch.chdir(tmp_path)

    buf = io.StringIO()
    with redirect_stdout(buf):
        legacy.backup_data()
    out = buf.getvalue()

    assert "Резервная копия создана: backup.txt" in out

    content = (tmp_path / "backup.txt").read_text(encoding="utf-8")
    assert "=== ТОВАРЫ ===" in content
    assert "=== КЛИЕНТЫ ===" in content
    assert "=== ПРОДАЖИ ===" in content


def test_load_test_data_writes_log_when_file_logger_enabled(tmp_path):
    legacy = reload_legacy()
    log_path = tmp_path / "cashier.log"
    legacy.configure_logger(legacy.FileActionLogger(str(log_path)))

    legacy.load_test_data()

    content = log_path.read_text(encoding="utf-8")
    assert "LOAD_TEST_DATA" in content
    assert "products=4, clients=2, sales=2" in content
