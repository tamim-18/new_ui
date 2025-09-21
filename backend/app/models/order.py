from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey, Index, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        Index("ix_orders_user_id", "user_id"),
        Index("ix_orders_branch_id", "branch_id"),
        Index("ix_orders_status", "order_status"),
        Index("ix_orders_payment_status", "payment_status"),
        Index("ix_orders_branch_user", "branch_id", "user_id"),
    )
    
    order_id = Column(String, primary_key=True, unique=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    branch_id = Column(Integer, ForeignKey("branch.id"))
    title = Column(String)
    delivary_lat = Column(Float)
    delivary_long = Column(Float)
    order_status = Column(String(128))
    payment_status = Column(String(128))
    discount_amount = Column(Float)
    voucher_amount = Column(Float)
    order_total_amount = Column(Float)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    users = relationship("User", back_populates="orders")
    branch = relationship("Branch", back_populates="orders")
    menu_orders = relationship("MenuOrder", back_populates="orders")


class MenuOrder(Base):
    __tablename__ = "menu_orders"
    __table_args__ = (
        UniqueConstraint("order_id", "menu_id", name="uq_menu_order_order_menu"),
        Index("ix_menu_order_order_id", "order_id"),
        Index("ix_menu_order_menu_id", "menu_id"),
        Index("ix_menu_order_branch_id", "branch_id"),
        Index("ix_menu_order_user_id", "user_id"),
        Index("ix_menu_order_category_id", "category_id"),
    )
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String, ForeignKey("orders.order_id"))
    menu_id = Column(Integer, ForeignKey("menus.id"))
    branch_id = Column(Integer, ForeignKey("branch.id"))
    user_id = Column(Integer, ForeignKey("users.user_id"))
    category_id = Column(Integer)
    total_price = Column(Float)
    count = Column(Integer)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    orders = relationship("Order", back_populates="menu_orders")
    menus = relationship("Menu", back_populates="menu_orders")
    branch = relationship("Branch")
    user = relationship("User")

