from typing import List, Optional, Generic, TypeVar
from pydantic import BaseModel
from math import ceil

T = TypeVar('T')


class PaginationParams(BaseModel):
    skip: int = 0
    limit: int = 10
    
    def __init__(self, skip: int = 0, limit: int = 10):
        super().__init__(skip=skip, limit=limit)
        if limit > 100:
            self.limit = 100


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    pages: int
    has_next: bool
    has_prev: bool
    
    @classmethod
    def create(cls, items: List[T], total: int, skip: int, limit: int):
        page = (skip // limit) + 1 if limit > 0 else 1
        pages = ceil(total / limit) if limit > 0 else 1
        
        return cls(
            items=items,
            total=total,
            page=page,
            pages=pages,
            has_next=skip + limit < total,
            has_prev=skip > 0
        )

