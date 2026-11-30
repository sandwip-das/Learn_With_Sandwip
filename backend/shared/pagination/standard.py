"""Standard server-side pagination for all list endpoints."""
from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Bounded page-number pagination preventing unbounded list responses."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
