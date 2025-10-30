from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class Gift(Base):
    __tablename__ = 'gifts'
    
    id = Column(Integer, primary_key=True)
    gift_code = Column(String(200), unique=True, nullable=False)
    gift_type = Column(String(100))
    source_chat_id = Column(String(100))
    source_chat_name = Column(String(200))
    message_id = Column(Integer)
    message_text = Column(Text)
    discovered_at = Column(DateTime, default=datetime.utcnow)
    claimed = Column(Boolean, default=False)
    claimed_at = Column(DateTime, nullable=True)
    claim_status = Column(String(50), default='unclaimed')
    
    def to_dict(self):
        return {
            'id': self.id,
            'gift_code': self.gift_code,
            'gift_type': self.gift_type,
            'source_chat': self.source_chat_name or self.source_chat_id,
            'discovered_at': self.discovered_at.isoformat() if self.discovered_at else None,
            'claimed': self.claimed,
            'claim_status': self.claim_status
        }

class MonitoredChannel(Base):
    __tablename__ = 'monitored_channels'
    
    id = Column(Integer, primary_key=True)
    chat_id = Column(String(100), unique=True, nullable=False)
    chat_name = Column(String(200))
    chat_username = Column(String(100))
    added_at = Column(DateTime, default=datetime.utcnow)
    active = Column(Boolean, default=True)
    gifts_found = Column(Integer, default=0)
    
    def to_dict(self):
        return {
            'id': self.id,
            'chat_id': self.chat_id,
            'chat_name': self.chat_name,
            'username': self.chat_username,
            'active': self.active,
            'gifts_found': self.gifts_found
        }

def init_db(database_url=None):
    if not database_url:
        # Import here to avoid circular dependencies
        try:
            from vercel_integration import get_database_url
            database_url = get_database_url()
        except ImportError:
            database_url = os.getenv('DATABASE_URL', 'sqlite:///gifts.db')
    
    # Add connection pooling for Postgres
    engine_kwargs = {}
    if database_url.startswith('postgresql'):
        engine_kwargs.update({
            'pool_size': 5,
            'max_overflow': 10,
            'pool_pre_ping': True,
            'pool_recycle': 3600
        })
    
    engine = create_engine(database_url, **engine_kwargs)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session(), engine
