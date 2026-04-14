import asyncio
from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException

from src.infra.postgres.uow import PostgresUnitOfWorkDep
from src.modules.base.controller import BaseController
from src.modules.books.schemas import BookCreateRequest, BookResponse


class BookController(BaseController):
    async def read_books(self, genre: str | None = None, author_ids: list[UUID] = []) -> list[BookResponse]:
        books = await self.uow.book.read_books(genre=genre, author_ids=author_ids)

        author_lists = await asyncio.gather(*[self.get_authors(book.id) for book in books])

        return [
            BookResponse(id=book.id, title=book.title, genre=book.genre, authors=authors)
            for book, authors in zip(books, author_lists, strict=False)
        ]

    async def create_book(self, body: BookCreateRequest) -> BookResponse:
        try:
            book = await self.uow.book.create_book(body.title, body.genre, body.authors)
        except Exception as exc:
            raise HTTPException(status_code=500, detail="Failed to create book") from exc

        authors = [author.id for author in book.authors]
        return BookResponse(id=book.id, title=book.title, genre=book.genre, authors=authors)

    async def get_authors(self, book_id) -> list[UUID]:
        return [author.id for author in await self.uow.author.get_authors_for_book(book_id)]


async def get_controller(uow: PostgresUnitOfWorkDep) -> AsyncIterator[BookController]:
    yield BookController(uow=uow)


BookControllerDep = Annotated[BookController, Depends(get_controller)]
