"""
BusiMap Rwanda - Custom Pagination
Professional pagination for API responses
"""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from collections import OrderedDict


class StandardPagination(PageNumberPagination):
    """
    Standard pagination for BusiMap Rwanda API
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    page_query_param = 'page'
    
    def get_paginated_response(self, data):
        """
        Return a paginated style Response with comprehensive metadata
        """
        return Response(OrderedDict([
            ('pagination', OrderedDict([
                ('current_page', self.page.number),
                ('page_size', self.get_page_size(self.request)),
                ('total_pages', self.page.paginator.num_pages),
                ('total_count', self.page.paginator.count),
                ('has_next', self.page.has_next()),
                ('has_previous', self.page.has_previous()),
                ('next_page', self.page.next_page_number() if self.page.has_next() else None),
                ('previous_page', self.page.previous_page_number() if self.page.has_previous() else None),
                ('start_index', self.page.start_index()),
                ('end_index', self.page.end_index()),
            ])),
            ('results', data)
        ]))


class SearchPagination(PageNumberPagination):
    """
    Pagination specifically designed for search results
    """
    page_size = 15
    page_size_query_param = 'page_size'
    max_page_size = 50
    page_query_param = 'page'
    
    def get_paginated_response(self, data):
        """
        Return search results with enhanced pagination metadata
        """
        return Response(OrderedDict([
            ('search_info', OrderedDict([
                ('total_results', self.page.paginator.count),
                ('current_page', self.page.number),
                ('results_per_page', self.get_page_size(self.request)),
                ('total_pages', self.page.paginator.num_pages),
                ('showing_results', f"{self.page.start_index()}-{self.page.end_index()} of {self.page.paginator.count}"),
            ])),
            ('navigation', OrderedDict([
                ('has_next', self.page.has_next()),
                ('has_previous', self.page.has_previous()),
                ('next_url', self.get_next_link()),
                ('previous_url', self.get_previous_link()),
            ])),
            ('results', data)
        ]))


class BusinessPagination(PageNumberPagination):
    """
    Pagination for business listings with location-aware features
    """
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 48
    page_query_param = 'page'
    
    def get_paginated_response(self, data):
        """
        Return business listings with location and pagination metadata
        """
        # Extract location info from request if available
        request = self.request
        user_location = None
        if hasattr(request, 'user') and request.user.is_authenticated:
            # Get user's location preferences or last known location
            user_location = getattr(request.user, 'location_data', None)
        
        return Response(OrderedDict([
            ('listing_info', OrderedDict([
                ('total_businesses', self.page.paginator.count),
                ('current_page', self.page.number),
                ('businesses_per_page', self.get_page_size(self.request)),
                ('total_pages', self.page.paginator.num_pages),
                ('user_location', user_location),
            ])),
            ('pagination', OrderedDict([
                ('has_next', self.page.has_next()),
                ('has_previous', self.page.has_previous()),
                ('next_url', self.get_next_link()),
                ('previous_url', self.get_previous_link()),
                ('page_links', self.get_page_links()),
            ])),
            ('businesses', data)
        ]))
    
    def get_page_links(self):
        """Generate page links for better navigation"""
        current_page = self.page.number
        total_pages = self.page.paginator.num_pages
        
        # Show up to 5 page links around current page
        start_page = max(1, current_page - 2)
        end_page = min(total_pages, current_page + 2)
        
        page_links = []
        for page_num in range(start_page, end_page + 1):
            page_links.append({
                'page': page_num,
                'url': self.get_page_url(page_num),
                'is_current': page_num == current_page
            })
        
        return page_links
    
    def get_page_url(self, page_number):
        """Get URL for specific page number"""
        if not self.request:
            return None
        
        url = self.request.build_absolute_uri()
        
        # Parse existing query parameters
        from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)
        
        # Update page parameter
        query_params[self.page_query_param] = [str(page_number)]
        
        # Reconstruct URL
        new_query = urlencode(query_params, doseq=True)
        new_url = urlunparse((
            parsed_url.scheme,
            parsed_url.netloc,
            parsed_url.path,
            parsed_url.params,
            new_query,
            parsed_url.fragment
        ))
        
        return new_url


class ReviewPagination(PageNumberPagination):
    """
    Pagination for reviews with rating statistics
    """
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50
    page_query_param = 'page'
    
    def get_paginated_response(self, data):
        """
        Return reviews with rating statistics and pagination
        """
        return Response(OrderedDict([
            ('review_stats', OrderedDict([
                ('total_reviews', self.page.paginator.count),
                ('current_page', self.page.number),
                ('reviews_per_page', self.get_page_size(self.request)),
                ('total_pages', self.page.paginator.num_pages),
            ])),
            ('pagination', OrderedDict([
                ('has_next', self.page.has_next()),
                ('has_previous', self.page.has_previous()),
                ('next_url', self.get_next_link()),
                ('previous_url', self.get_previous_link()),
            ])),
            ('reviews', data)
        ]))
