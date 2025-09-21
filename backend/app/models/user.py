from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey, Float, text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from ..database import Base


class User(Base):
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, unique=True, index=True)
    username = Column(String, nullable=False)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    orders = relationship("Order", back_populates="users")
    user_branches = relationship("UserBranch", back_populates="users")
    user_menus = relationship("UserMenu", back_populates="users")
    user_profile = relationship("UserProfile", back_populates="user", uselist=False)


class UserProfile(Base):
    __tablename__ = "user_profile"
    
    user_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)
    total_orders = Column(Integer, default=0)
    average_order_price = Column(Float, default=0.0)
    unique_items_ordered_count = Column(Integer, default=0)
    most_ordered_categories = Column(JSONB, default=text("'[]'::jsonb"))
    preferred_branches = Column(JSONB, default=text("'[]'::jsonb"))
    preferred_menu_items = Column(JSONB, default=text("'[]'::jsonb"))
    most_ordered_cuisines = Column(JSONB, default=text("'[]'::jsonb"))
    top_zones = Column(JSONB, default=text("'[]'::jsonb"))
    most_frequent_location = Column(JSONB, default=text("'{}'::jsonb"))
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="user_profile")


class UserBranch(Base):
    __tablename__ = "user_branches"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    branch_id = Column(Integer, ForeignKey("branch.id"))
    cusine_id = Column(Integer)
    zone_id = Column(Integer)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    users = relationship("User", back_populates="user_branches")
    branch = relationship("Branch", back_populates="user_branches")


class UserMenu(Base):
    __tablename__ = "user_menus"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    menu_id = Column(Integer, ForeignKey("menus.id"))
    menu_category_id = Column(Integer)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    users = relationship("User", back_populates="user_menus")
    menus = relationship("Menu", back_populates="user_menus")


class UserRecommendation(Base):
    __tablename__ = "user_recommendations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    zone_id = Column(Integer, nullable=False)
    branch_id = Column(Integer, ForeignKey("branch.id"))
    view_count = Column(Integer)
    score = Column(Float)
    created_timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_timestamp = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    users = relationship("User")
    branch = relationship("Branch")
