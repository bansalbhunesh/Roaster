"""
🔥 Database Models
SQLAlchemy models for roasts, users, and analytics
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, List, JSON, ForeignKey, Index, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum as python_enum

Base = declarative_base()


class User(Base):
    """User account model"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    
    # Account details
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)
    
    # Subscription
    subscription_tier = Column(String(50), default="free")  # free, pro, enterprise
    subscription_expires = Column(DateTime(timezone=True))
    
    # Profile
    avatar_url = Column(String(500))
    bio = Column(Text)
    
    # Stats
    total_roasts = Column(Integer, default=0)
    total_shares = Column(Integer, default=0)
    
    # API
    api_key = Column(String(100), unique=True)
    api_key_active = Column(Boolean, default=True)
    
    # Relationships
    roasts = relationship("Roast", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_user_email_active', 'email', 'is_active'),
        Index('idx_user_premium', 'is_premium'),
    )


class Roast(Base):
    """Roast record model"""
    __tablename__ = "roasts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Input
    input_text = Column(Text, nullable=False)
    content_type = Column(String(50))  # resume, startup_idea, linkedin, product, auto
    roast_level = Column(String(50))  # light, medium, savage, unhinged
    roast_style = Column(String(100))  # meme, investor, dev, desi, all
    
    # Output
    score = Column(Float, nullable=False)
    roast_lines = Column(JSON)  # List[str]
    reality_check = Column(JSON)  # List[str]
    glow_up_plan = Column(JSON)  # List[str]
    viral_rating = Column(Float)
    
    # Processing
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processing_time = Column(Float)
    model_used = Column(String(100))  # gpt-4, gpt-3.5, claude, etc
    tokens_used = Column(Integer)
    cost = Column(Float)
    
    # Engagement
    views = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    is_public = Column(Boolean, default=False)
    
    # Share card
    share_card_url = Column(String(500))
    share_text = Column(Text)
    
    # Metadata
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    
    # Relationships
    user = relationship("User", back_populates="roasts")
    analytics = relationship("RoastAnalytics", back_populates="roast", uselist=False, cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_roast_user_created', 'user_id', 'created_at'),
        Index('idx_roast_score', 'score'),
        Index('idx_roast_viral', 'viral_rating'),
        Index('idx_roast_public', 'is_public', 'created_at'),
    )


class RoastAnalytics(Base):
    """Analytics for each roast"""
    __tablename__ = "roast_analytics"

    id = Column(Integer, primary_key=True, index=True)
    roast_id = Column(Integer, ForeignKey("roasts.id"), nullable=False)
    
    # Metrics
    sentiment_score = Column(Float)
    humor_score = Column(Float)
    actionability_score = Column(Float)
    originality_score = Column(Float)
    
    # Engagement metrics
    avg_time_on_page = Column(Float)
    bounce_rate = Column(Float)
    
    # Tags
    tags = Column(JSON)  # List[str]
    categories = Column(JSON)  # List[str]
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    roast = relationship("Roast", back_populates="analytics")


class Favorite(Base):
    """User favorites/bookmarks"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    roast_id = Column(Integer, ForeignKey("roasts.id"), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="favorites")
    roast = relationship("Roast")
    
    __table_args__ = (
        Index('idx_favorite_user', 'user_id'),
        Index('idx_favorite_roast', 'roast_id'),
    )


class Leaderboard(Base):
    """Leaderboard standings"""
    __tablename__ = "leaderboard"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Rankings
    rank = Column(Integer)
    total_roasts = Column(Integer, default=0)
    total_viral_points = Column(Integer, default=0)
    total_shares = Column(Integer, default=0)
    avg_roast_score = Column(Float, default=0)
    
    # Period
    period = Column(String(50))  # daily, weekly, monthly, alltime
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_leaderboard_period_rank', 'period', 'rank'),
        Index('idx_leaderboard_user', 'user_id'),
    )


class APIKey(Base):
    """API Keys for programmatic access"""
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    key = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(100))
    description = Column(Text)
    
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime(timezone=True))
    
    # Rate limiting
    rate_limit = Column(Integer, default=100)
    
    # Permissions
    can_roast = Column(Boolean, default=True)
    can_read = Column(Boolean, default=True)
    can_share = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    
    __table_args__ = (
        Index('idx_api_key_user', 'user_id'),
        Index('idx_api_key_active', 'is_active'),
    )


class AuditLog(Base):
    """Audit trail for compliance"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    action = Column(String(100), nullable=False)
    resource = Column(String(100))
    resource_id = Column(Integer)
    changes = Column(JSON)
    
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_audit_user', 'user_id'),
        Index('idx_audit_action', 'action'),
        Index('idx_audit_created', 'created_at'),
    )
