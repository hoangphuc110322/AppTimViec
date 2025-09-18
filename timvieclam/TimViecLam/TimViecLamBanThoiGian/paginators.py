from rest_framework.pagination import PageNumberPagination


class CongTyPagination(PageNumberPagination):
    page_size = 8

class TinTuyenDungPagination(PageNumberPagination):
    page_size = 8

class DonUngTuyenPagination(PageNumberPagination):
    page_size = 8

class TinDaLuuPagination(PageNumberPagination):
    page_size = 8