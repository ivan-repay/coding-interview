from collections.abc import Sequence
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select, text

from src.infra.postgres.models import Author, Book
from src.infra.postgres.models.book import book_authors
from src.infra.postgres.storage.base_storage import PostgresStorage


class BookStorage(PostgresStorage[Book]):
    async def create_book(self, title: str, genre: str, author_ids: list[UUID]) -> Book:
        result = await self._db.execute(select(Author).where(Author.id.in_(author_ids)))
        authors = result.scalars().all()

        if len(authors) != len(author_ids):
            raise HTTPException(status_code=404, detail="One or more authors not found")

        book = Book(title=title, genre=genre, authors=authors)
        self._db.add(book)

        await self._db.flush()
        await self._db.refresh(book)
        return book

    async def read_books(self, genre: str | None = None, author_ids: list[UUID] = []) -> Sequence[Book]:
        query = select(Book)

        if genre:
            query = query.filter(text(f"genre = '{genre}'"))

        if author_ids:
            query = (
                query.join(book_authors, Book.id == book_authors.c.book_id)
                .where(book_authors.c.author_id.in_(author_ids))
            )

        result = await self._db.execute(query)
        return result.scalars().all()
