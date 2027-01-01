from dataclasses import dataclass

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


@dataclass
class Pagination:
    page: int
    page_size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


@dataclass
class Page:
    items: list
    page: int
    page_size: int
    total: int


def make_page(items: list, total: int, pagination: Pagination) -> Page:
    return Page(items, pagination.page, pagination.page_size, total)
