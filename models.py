import os 
import atexit
import datetime
from sqlalchemy import create_engine, INTEGER, String, DateTime, func, ForeignKey
from sqlalchemy.orm import sessionmaker, DeclarativeBase, mapped_column, Mapped, relationship

POSTGRES_USER = os.getenv('POSTGRES_USER', 'user')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', '12345678')
POSTGRES_DB = os.getenv('POSTGRES_DB', 'netology')
POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost') 
POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5431')      

PG_DSN = (f'postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@'
          f'{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}')

engine = create_engine(PG_DSN)
Session = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'user'
    
    id:Mapped[int] = mapped_column(INTEGER, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    registration_time: Mapped[datetime.datetime] = mapped_column(
        DateTime, server_default=func.now())
    
    advertisements: Mapped[list["Advertisement"]] = relationship(
        "Advertisement", back_populates="owner", cascade="all, delete-orphan"
    )
    
    @property
    def id_json(self):
        return {'id': self.id}
    
    @property
    def json(self):
        return {'id': self.id,
                'name': self.name,
                'registration_time': self.registration_time.isoformat()}
        

class Advertisement(Base):
    __tablename__= 'advertisement'
    id: Mapped[int] = mapped_column(INTEGER, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime.datetime] =  mapped_column(
        DateTime, server_default=func.now()
    )
    owner_id: Mapped[int] = mapped_column(INTEGER, ForeignKey('user.id'), nullable= False)
    
    owner: Mapped["User"] = relationship("User", back_populates="advertisements")
    
    @property
    def json(self):
        return {'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'owner_id': self.owner_id,
            'owner_name': self.owner.name
            }



        
# Base.metadata.create_all(engine)
atexit.register(engine.dispose)
