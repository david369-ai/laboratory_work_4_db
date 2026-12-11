"""Доказательство для задания 5: списываем больше, чем есть, без проверки в коде.
Порядок: python setup.py, alembic stamp base, alembic upgrade head, python proof_constraint.py
"""
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from db import SessionLocal
from models import User, Product

def try_break(label, sql):
    with SessionLocal() as s:
        try:
            s.execute(text(sql))
            s.commit()
        except IntegrityError as e:
            s.rollback()
            print(f"  {label}: база отклонила: {type(e.orig).__name__}: {str(e.orig).splitlines()[0]}")
            return True
    print(f"  {label}: ОШИБКА, база приняла отрицательное значение")
    return False

def main():
    with SessionLocal() as s:
        balance0, stock0 = s.get(User, 1).balance, s.get(Product, 1).stock
    print(f"До:    balance={balance0} stock={stock0}")
    ok_balance = try_break("balance", "UPDATE users SET balance = balance - 999999.00 WHERE id = 1")
    ok_stock = try_break("stock", "UPDATE products SET stock = stock - 999999 WHERE id = 1")
    with SessionLocal() as s:
        balance1, stock1 = s.get(User, 1).balance, s.get(Product, 1).stock
    print(f"После: balance={balance1} stock={stock1}")
    assert balance1 == balance0 and stock1 == stock0, "строки изменились"
    assert ok_balance and ok_stock, "не все ограничения сработали"
    print("ИТОГ: база отклонила оба нарушения, строки не изменились")

if __name__ == "__main__":
    main()
