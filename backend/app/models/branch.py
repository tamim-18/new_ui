from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import text
from ..database import Base


class Branch(Base):
    __tablename__ = "branch"
    __table_args__ = (
        Index("ix_branch_zone_id", "zone_id"),
        Index("ix_branch_id", "id"),
        Index("ix_branch_primary_cusine_id", "primary_cusine_id"),
    )
    
    id = Column(Integer, primary_key=True)
    zone_id = Column(Integer, default=0)
    title = Column(String, nullable=True)
    primary_cusine_id = Column(Integer, nullable=True)
    lat = Column(Float, nullable=True)
    long = Column(Float, nullable=True)
    rating = Column(Float, nullable=True)
    rating_count = Column(Integer, default=0)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    menus = relationship("Menu", back_populates="branch")
    orders = relationship("Order", back_populates="branch")
    user_branches = relationship("UserBranch", back_populates="branch")
    branch_profile = relationship("BranchProfile", back_populates="branch", uselist=False)


class BranchProfile(Base):
    __tablename__ = "branch_profile"
    
    branch_id = Column(Integer, ForeignKey("branch.id"), primary_key=True)
    total_orders = Column(Integer, default=0)
    unique_customers_count = Column(Integer, default=0)
    average_order_price = Column(Float, default=0.0)
    days_since_last_order = Column(Integer)
    order_frequency = Column(Float)
    preferred_order_hour = Column(Integer)
    preferred_order_day = Column(Integer)
    top_categories = Column(JSONB, default=text("'[]'::jsonb"))
    top_cuisines = Column(JSONB, default=text("'[]'::jsonb"))
    top_menus = Column(JSONB, default=text("'[]'::jsonb"))
    branch_location_hash = Column(String)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    branch = relationship("Branch", back_populates="branch_profile")


class Menu(Base):
    __tablename__ = "menus"
    __table_args__ = (
        Index("ix_menu_id", "id"),
        Index("ix_menu_branch_id", "branch_id"),
        Index("ix_menu_category_id", "category_id"),
    )
    
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    branch_id = Column(Integer, ForeignKey("branch.id"), nullable=False)
    category_id = Column(Integer)
    category_name = Column(String)
    unit_price = Column(Float)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    branch = relationship("Branch", back_populates="menus")
    menu_orders = relationship("MenuOrder", back_populates="menus")
    user_menus = relationship("UserMenu", back_populates="menus")
