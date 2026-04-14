from uuid import UUID

from sqlalchemy import select

from src.infra.postgres.models import Author
from src.infra.postgres.models.book import book_authors
from src.infra.postgres.storage.base_storage import PostgresStorage


class AuthorStorage(PostgresStorage[Author]):
    async def get_authors_for_book(self, book_id: UUID) -> list[Author]:
        result = await self._db.execute(
            select(Author)
            .join(book_authors, Author.id == book_authors.c.author_id)
            .where(
                book_authors.c.book_id == book_id,
            ),
        )
        return list(result.scalars().all())
