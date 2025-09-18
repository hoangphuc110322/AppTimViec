from django.contrib import admin
from django.contrib.gis.measure import D
from django.db.models import Count
from django.template.response import TemplateResponse
from TimViecLamBanThoiGian.models import TinTuyenDung, CongTy, UngVien, NhaTuyenDung, KyNangTag, NganhNgheTag, LinhVuc, \
    QuyMo, User, KieuCongViec, AnhTuyenDung, ViTri, DonUngTuyen, XacThucTuyenDung, XacThucCongTy, TinDaLuu
from django.utils.html import mark_safe
from django import forms
from ckeditor_uploader.widgets import CKEditorUploadingWidget
from django.urls import path
from django.utils.html import format_html
from django.shortcuts import redirect, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from django.db.models.functions import TruncMonth, TruncQuarter, TruncYear, ExtractQuarter, ExtractMonth, ExtractYear
from datetime import date


class MyTimViecLamAdminSite(admin.AdminSite):
    site_header = 'Tim Viec Lam App'

    def get_urls(self):
        return [ path('xet-duyet-cong-ty/', self.xet_duyet_cong_ty_view),
        path('cong-ty-xac-thuc/<int:pk>/duyet/', self.admin_view(self.duyet_cong_ty_view), name='admin_duyet_cong_ty'),
        path('cong-ty-xac-thuc/<int:pk>/tu-choi/', self.admin_view(self.tu_choi_cong_ty_view), name='admin_tu_choi_cong_ty'),
        path('thong-ke/', self.thong_ke_viec_lam_view)
        ] + super().get_urls()

    def xet_duyet_cong_ty_view(self, request):
        danh_sach_cong_ty = CongTy.objects.filter(xet_duyet=False).prefetch_related('xac_thuc_cong_ty')

        return TemplateResponse(request, 'admin/xet_duyet_cong_ty.html', {
            'danh_sach_cong_ty': danh_sach_cong_ty
        })

    def duyet_cong_ty_view(self, request, pk):
        cong_ty = get_object_or_404(CongTy, pk=pk)

        cong_ty.xet_duyet = True
        cong_ty.xac_thuc = True
        cong_ty.save()
        # request.message_user(request, f"✅ Đã duyệt xác thực công ty: {cong_ty.ten_cong_ty}", level="success")
        return redirect('/admin/xet-duyet-cong-ty/')

    def tu_choi_cong_ty_view(self, request, pk):
        cong_ty = get_object_or_404(CongTy, pk=pk)

        send_mail(
            subject="Thông báo từ chối xác thực công ty",
            message="Vui lòng cung cấp lại hình ảnh hoặc thông tin về công ty để xét duyệt!!!",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[ung_vien.user.email for ung_vien in cong_ty.nha_tuyen_dung.all()],  # Giả sử bạn đã có email của nhà tuyển dụng
            fail_silently=False,
        )

        cong_ty.xac_thuc = False
        cong_ty.xet_duyet=True
        cong_ty.save()
        # request.message_user(request, f"❌ Đã từ chối xác thực công ty: {cong_ty.ten_cong_ty}", level='error')
        return redirect('/admin/xet-duyet-cong-ty/')


#Thống kê
    def thong_ke_viec_lam_view(self, request):
        from django.utils.timezone import now
        from datetime import datetime

        nam = range(2020, 2026)
        nam_chon = request.GET.get('nam_chon',2025)
        nam_chon = int(nam_chon)
        nguoi_dung_nam_chon = request.GET.get('nguoi_dung_nam_chon', 2025)
        nguoi_dung_nam_chon = int(nguoi_dung_nam_chon)
        thoi_gian = request.GET.get('thoi_gian', 'thang')
        loai_cong_viec = request.GET.get('loai_cong_viec', 'tat_ca')

        tin = TinTuyenDung.objects.all()

        if loai_cong_viec == 'toan_thoi_gian':
            tin = tin.filter(kieu_cong_viec__kieu_cong_viec='Toàn thời gian')
        elif loai_cong_viec == 'ban_thoi_gian':
            tin = tin.filter(kieu_cong_viec__kieu_cong_viec='Bán thời gian')

        annotated = None
        if thoi_gian == 'quy':
            annotated = TruncQuarter('ngay_tao')
            extra_annotates = {
                'quarter': ExtractQuarter('ngay_tao'),
                'year': ExtractYear('ngay_tao'),
            }

        elif thoi_gian == 'nam':
            annotated = TruncYear('ngay_tao')
            extra_annotates = {
                'year': ExtractYear('ngay_tao'),
            }
        else:
            annotated = TruncMonth('ngay_tao')
            extra_annotates = {
                'month': ExtractMonth('ngay_tao'),
                'year': ExtractYear('ngay_tao'),
            }

        tin = tin.filter(ngay_tao__year=nam_chon)
        qs = tin.annotate(thoi_gian=annotated, **extra_annotates)

        tong_viec_lam = TinTuyenDung.objects.aggregate(tong_viec_lam=Count('id'))
        tong_viec_lam_theo_loai = (qs.values('thoi_gian', 'kieu_cong_viec__kieu_cong_viec',*extra_annotates.keys())
                                   .annotate(tong_viec_lam=Count('id'))).order_by('thoi_gian')
        #Thống kê người dùng
        users = User.objects.all()
        nguoi_dung_thoi_gian = request.GET.get('nguoi_dung_thoi_gian', 'thang')
        users = users.filter(date_joined__year=nguoi_dung_nam_chon)

        annotated = None


        #Toi day roi

        if nguoi_dung_thoi_gian == 'quy':
            annotated = TruncQuarter('date_joined')
            extra_user = {
                'quarter': ExtractQuarter('date_joined'),
                'year': ExtractYear('date_joined'),
            }
        elif nguoi_dung_thoi_gian == 'nam':
            annotated = TruncYear('date_joined')
            extra_user = {
                'year': ExtractYear('date_joined'),
            }
        else:
            annotated = TruncMonth('date_joined')
            extra_user = {
                'month': ExtractMonth('date_joined'),
                'year': ExtractYear('date_joined'),
            }
        qs_user = users.annotate(nguoi_dung_thoi_gian=annotated, **extra_user)
        tong_nguoi_dung = (qs_user.values('role', 'nguoi_dung_thoi_gian', *extra_user.keys()).annotate(tong_nguoi_dung=Count('id'))
                           .order_by('nguoi_dung_thoi_gian'))
        stats = {
            'tong_viec_lam': tong_viec_lam,
            'tong_viec_lam_theo_loai': tong_viec_lam_theo_loai,
            'thoi_gian': thoi_gian,
            'loai_cong_viec': loai_cong_viec,
            'nguoi_dung_thoi_gian': nguoi_dung_thoi_gian,
            'tong_nguoi_dung': tong_nguoi_dung,
            'nam': nam,
            'nam_chon': nam_chon,
            'nguoi_dung_nam_chon': nguoi_dung_nam_chon
        }

        return TemplateResponse(request, 'admin/stats.html', {
            'stats': stats
        })



admin_site = MyTimViecLamAdminSite(name='TimViecLam')

class UserAdmin(admin.ModelAdmin):
    list_display = ["email", "role", "is_active", "display_avatar"]
    readonly_fields = ["display_avatar"]

    def display_avatar(self, obj):
        return mark_safe(
            f'<img src="{obj.avatar.url}" width="100" height="100" style="border-radius: 50%;" />'
        )

    display_avatar.short_description = "Avatar"

class DonUngTuyenAdmin(admin.ModelAdmin):
    list_display = ["tin_tuyen_dung","ung_vien", "ngay_nop", "hoan_thanh","danh_gia" ,"trang_thai"]
    readonly_fields = ["hoan_thanh"]
    list_filter = ("ngay_nop",)

class CongTyAdmin(admin.ModelAdmin):
    list_display = ["ten_cong_ty", "website", "quy_mo","linh_vuc","xac_thuc", "xet_duyet", "display_logo"]
    readonly_fields = ["display_logo"]
    list_filter = ("ngay_tao",)
    def display_logo(self, obj):
        return mark_safe(
            f'<img src="{obj.anh_logo.url}" width="100" height="100" style="border-radius: 50%;" />'
        )

    display_logo.short_description = "Logo công ty"

class TinTuyenDungAdmin(admin.ModelAdmin):
    list_display = [
        "id","ten_tuyen_dung","nha_tuyen_dung","kieu_cong_viec","dia_diem","luong_toi_thieu","luong_toi_da","trang_thai","ngay_tao","ngay_ket_thuc","thoi_gian_lam_viec"
    ]

    list_filter = [
        "trang_thai", "kieu_cong_viec","ngay_tao","ngay_ket_thuc"]
    search_fields = [
        "ten_tuyen_dung","nha_tuyen_dung__user__email","dia_diem"
    ]
    readonly_fields = ["ngay_tao","nha_tuyen_dung"]

class UngVienAdmin(admin.ModelAdmin):
    list_display = ["id", "get_email", "get_so_dien_thoai", "get_gioi_tinh", "get_ngay_sinh", "xac_thuc"]
    list_filter = ["xac_thuc", "user__gioi_tinh", "user__ngay_sinh"]
    search_fields = ["user__email", "user__so_dien_thoai"]
    readonly_fields = ["user"]

    def get_email(self, obj):
        return obj.user.email

    get_email.short_description = "Email"

    def get_so_dien_thoai(self, obj):
        return obj.user.so_dien_thoai

    get_so_dien_thoai.short_description = "SĐT"

    def get_gioi_tinh(self, obj):
        return "Nam" if obj.user.gioi_tinh else "Nữ"

    get_gioi_tinh.short_description = "Giới tính"

    def get_ngay_sinh(self, obj):
        return obj.user.ngay_sinh

    get_ngay_sinh.short_description = "Ngày sinh"


class NhaTuyenDungAdmin(admin.ModelAdmin):
    list_display = [
        "id", "get_email", "get_ho_ten", "get_so_dien_thoai", "get_gioi_tinh", "get_ngay_sinh", "xac_thuc",
        "get_cong_ty"
    ]
    list_filter = ["xac_thuc", "user__gioi_tinh", "cong_ty"]
    search_fields = ["user__email", "user__first_name", "user__last_name", "user__so_dien_thoai"]
    readonly_fields = ["user"]

    def get_email(self, obj):
        return obj.user.email

    get_email.short_description = "Email"

    def get_ho_ten(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"

    get_ho_ten.short_description = "Họ tên"

    def get_so_dien_thoai(self, obj):
        return obj.user.so_dien_thoai

    get_so_dien_thoai.short_description = "SĐT"

    def get_gioi_tinh(self, obj):
        return "Nam" if obj.user.gioi_tinh else "Nữ"

    get_gioi_tinh.short_description = "Giới tính"

    def get_ngay_sinh(self, obj):
        return obj.user.ngay_sinh

    get_ngay_sinh.short_description = "Ngày sinh"

    def get_cong_ty(self, obj):
        return obj.cong_ty.ten_cong_ty if obj.cong_ty else "Chưa liên kết"

    get_cong_ty.short_description = "Công ty"


admin_site.register(NhaTuyenDung,NhaTuyenDungAdmin)
admin_site.register(UngVien,UngVienAdmin)
admin_site.register(TinTuyenDung,TinTuyenDungAdmin)
admin_site.register(CongTy,CongTyAdmin)
admin_site.register(KyNangTag)
admin_site.register(NganhNgheTag)
admin_site.register(LinhVuc)
admin_site.register(QuyMo)
admin_site.register(User,UserAdmin)
admin_site.register(KieuCongViec)
admin_site.register(AnhTuyenDung)
admin_site.register(ViTri)
admin_site.register(DonUngTuyen,DonUngTuyenAdmin)
admin_site.register(TinDaLuu)