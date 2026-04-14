from uuid import UUID

from fastapi import APIRouter, Query

from src.modules.books.controller import BookControllerDep
from src.modules.books.schemas import BookCreateRequest, BookResponse

router = APIRouter(prefix="/books")


@router.get("/")
async def get(
    controller: BookControllerDep,
    genre: str | None = Query(None),
    author_ids: list[UUID] | None = Query(None),
) -> list[BookResponse]:
    return await controller.read_books(genre=genre, author_ids=author_ids)


@router.post("/")
async def post(body: BookCreateRequest, controller: BookControllerDep) -> BookResponse:
    return await controller.create_book(body)
