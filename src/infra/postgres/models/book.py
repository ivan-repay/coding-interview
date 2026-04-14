from uuid import UUID

from sqlalchemy import UUID as PGUUID, Column, ForeignKey, Table, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.postgres.models.author import Author
from src.infra.postgres.models.base import Base

book_authors = Table(
    "book_authors",
    Base.metadata,
    Column("book_id", PGUUID(as_uuid=True), ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("author_id", PGUUID(as_uuid=True), ForeignKey("authors.id", ondelete="CASCADE"), primary_key=True),
)


class Book(Base):
    __tablename__ = "books"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    title: Mapped[str]
    genre: Mapped[str]
    authors: Mapped[list[Author]] = relationship(secondary=book_authors, lazy="selectin")
