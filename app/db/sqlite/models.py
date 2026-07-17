from sqlalchemy import Column, Integer, String, Text, ForeignKey, Index, DateTime, Float
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    versions = relationship("Version", back_populates="document", cascade="all, delete-orphan")

class Version(Base):
    __tablename__ = "versions"
    
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    file_path = Column(String(512))
    total_sections = Column(Integer, default=0)
    
    document = relationship("Document", back_populates="versions")
    sections = relationship("Section", back_populates="version", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_version_doc", "document_id", "version_number", unique=True),
    )

class Section(Base):
    __tablename__ = "sections"
    
    id = Column(Integer, primary_key=True)
    version_id = Column(Integer, ForeignKey("versions.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("sections.id"), nullable=True)
    heading = Column(String(512), nullable=False)
    level = Column(Integer, nullable=False)
    body_text = Column(Text, default="")
    content_hash = Column(String(64), nullable=False)
    
    page = Column(Integer)
    font_size = Column(Float)
    y_position = Column(Float)
    order_index = Column(Integer, default=0)
    
    version = relationship("Version", back_populates="sections")
    parent = relationship("Section", remote_side=[id], backref="children")
    
    __table_args__ = (
        Index("idx_version_parent_order", "version_id", "parent_id", "order_index"),
        Index("idx_version_hash", "version_id", "content_hash"),
    )
# Add to models.py
class Selection(Base):
    __tablename__ = "selections"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    version_id = Column(Integer, ForeignKey("versions.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    document = relationship("Document")
    version = relationship("Version")
    section_links = relationship("SelectionSection", back_populates="selection", cascade="all, delete-orphan")

class SelectionSection(Base):
    __tablename__ = "selection_sections"
    
    id = Column(Integer, primary_key=True)
    selection_id = Column(Integer, ForeignKey("selections.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    
    selection = relationship("Selection", back_populates="section_links")
    section = relationship("Section")