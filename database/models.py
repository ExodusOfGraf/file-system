from datetime import datetime
from sqlalchemy import Column, Integer, String, BigInteger, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """Модель пользователя"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False, unique=True)
    password_hash = Column(Text, nullable=False)
    
    # Relationships
    files = relationship('File', back_populates='owner')
    operations = relationship('Operation', back_populates='user')
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"


class File(Base):
    """Модель метаданных файла"""
    __tablename__ = 'files'
    
    id = Column(Integer, primary_key=True)
    filename = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    size = Column(BigInteger)
    location = Column(Text)
    owner_id = Column(Integer, ForeignKey('users.id'))
    
    # Relationships
    owner = relationship('User', back_populates='files')
    operations = relationship('Operation', back_populates='file')
    
    def __repr__(self):
        return f"<File(id={self.id}, filename='{self.filename}')>"


class Operation(Base):
    """Модель операции (журнал аудита)"""
    __tablename__ = 'operations'
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    operation_type = Column(String(50))
    file_id = Column(Integer, ForeignKey('files.id'), nullable=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    
    # Relationships
    file = relationship('File', back_populates='operations')
    user = relationship('User', back_populates='operations')
    
    def __repr__(self):
        return f"<Operation(id={self.id}, type='{self.operation_type}')>"
