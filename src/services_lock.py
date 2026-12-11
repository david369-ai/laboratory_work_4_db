"""create_order со SELECT ... FOR UPDATE: строки блокируются до проверки.
Порядок блокировок один: товар, затем пользователь.
"""
from sqlalchemy import select
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

def create_order(session, user_id, product_id):
    with session.begin():
        product = session.scalar(
            select(Product).where(Product.id == product_id)
            .with_for_update().execution_options(populate_existing=True))
        if product is None:
            raise LookupError("Товар не найден")
        user = session.scalar(
            select(User).where(User.id == user_id)
            .with_for_update().execution_options(populate_existing=True))
        if user is None:
            raise LookupError("Пользователь не найден")
        price = product.price
        if product.stock <= 0:
            raise OutOfStockError("Товара нет в наличии")
        if user.balance < price:
            raise InsufficientFundsError("Недостаточно средств")
        user.balance -= price
        product.stock -= 1
        session.add(Order(user_id=user_id, product_id=product_id, amount=price))
