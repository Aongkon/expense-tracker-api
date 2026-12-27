from database import Base
from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Date, DateTime
from datetime import date, datetime


class Users(Base):

    __tablename__ = 'users'

    id = Column(Integer, primary_key = True, index = True)
    username = Column(String)
    email = Column(String)
    hash_password = Column(String)


class Transactions(Base):

    __tablename__ = 'transactions'

    id = Column(Integer, primary_key = True, index = True)
    title = Column(String)
    amount = Column(Float)
    type = Column(String)
    category = Column(String)
    date = Column(DateTime, default = datetime.now)
    owner_id = Column(Integer, ForeignKey("users.user_id"))
