"""create_order: проверка и списание в одном UPDATE, отказ по rowcount == 0.
Закрывает гонку за balance и stock. Порядок блокировок везде один: товар, затем пользователь.
"""
from sqlalchemy import update
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

def create_order(session, user_id, product_id):
    with session.begin():
        user = session.get(User, user_id)
        if user is None:
            raise LookupError("Пользователь не найден")
        product = session.get(Product, product_id)
        if product is None:
            raise LookupError("Товар не найден")
        price = product.price
        taken = session.execute(
            update(Product)
            .where(Product.id == product_id, Product.stock >= 1)
            .values(stock=Product.stock - 1)
            .execution_options(synchronize_session=False)
        ).rowcount
        if taken == 0:
            raise OutOfStockError("Товара нет в наличии")
        paid = session.execute(
            update(User)
            .where(User.id == user_id, User.balance >= price)
            .values(balance=User.balance - price)
            .execution_options(synchronize_session=False)
        ).rowcount
        if paid == 0:
            raise InsufficientFundsError("Недостаточно средств")
        session.add(Order(user_id=user_id, product_id=product_id, amount=price))
