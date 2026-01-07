from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Ranking(Base):
    __tablename__ = "ranking"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(50))
    pontuacao = Column(Integer)
