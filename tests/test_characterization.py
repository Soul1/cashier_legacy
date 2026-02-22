import io
import importlib
from contextlib import redirect_stdout


def reload_legacy():
    import cashier_legacy
    return importlib.reload(cashier_legacy)


def test_load_test_data_populates_expected_counts():
    legacy = reload_legacy()
    legacy.load_test_data()

    assert len(legacy.data_products) == 4
    assert len(legacy.data_clients) == 2
    assert len(legacy.data_sales) == 2

    assert legacy.current_product_id == 5
    assert legacy.current_client_id == 3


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
    assert "Итого:" in out


def test_generate_report_sales_section(monkeypatch):
    legacy = reload_legacy()
    legacy.load_test_data()

    monkeypatch.setattr("builtins.input", lambda _: "3")

    buf = io.StringIO()
    with redirect_stdout(buf):
        legacy.generate_report()
    out = buf.getvalue()

    assert "Отчет по продажам" in out or "ОТЧЕТ" in out
    assert "15.03.2024" in out
    assert "руб." in out