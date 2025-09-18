from django.urls import path,include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("cong-ty", views.CongTyViewSet, basename="cong_ty")
router.register("tin-tuyen-dung", views.TinTuyenDungViewSet, basename="tin_tuyen_dung")
router.register("users", views.UserViewSet, basename="user")
router.register("ky-nang-tag", views.KyNangTagViewSet, basename="ky_nang_tag")
router.register("nganh-nghe-tag", views.NganhNgheTagViewSet, basename="nganh_nghe_tag")
router.register("don-ung-tuyen", views.DonUngTuyenViewSet, basename="don_ung_tuyen")
router.register("cv", views.CVViewSet, basename="CV")
router.register("quy-mo", views.QuyMoViewSet, basename="quy_mo")
router.register("linh_vuc", views.LinhVucViewSet, basename="linh_vuc")
router.register("vi-tri", views.ViTriViewSet, basename="vi_tri")
router.register("thong-bao", views.ThongBaoViewSet, basename="thong_bao")
router.register("kieu-cong-viec", views.KieuCongViecViewSet, basename="kieu_cong_viec")
router.register("danh-gia", views.DanhGiaViewSet, basename="danh_gia")
router.register("ung-vien", views.DanhGiaUngVienViewSet, basename="ung_vien")

urlpatterns = [
    path('', include(router.urls)),
]

