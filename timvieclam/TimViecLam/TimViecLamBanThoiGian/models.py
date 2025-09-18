from cloudinary.models import CloudinaryField
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.contrib.auth.models import AbstractUser
from ckeditor.fields import RichTextField
from django.db.models import PositiveIntegerField
from django.contrib.auth.base_user import BaseUserManager
from django.utils.translation import gettext_lazy as _

class CustomUserManager(BaseUserManager):
    """
    Custom user model manager where email is the unique identifiers
    for authentication instead of usernames.
    """
    def create_user(self, email, password, **extra_fields):
        """
        Create and save a user with the given email and password.
        """
        if not email:
            raise ValueError(_("The Email must be set"))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password, **extra_fields):
        """
        Create and save a SuperUser with the given email and password.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(_("Superuser must have is_staff=True."))
        if extra_fields.get("is_superuser") is not True:
            raise ValueError(_("Superuser must have is_superuser=True."))
        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):

    ROLE = [
        ("UNGVIEN", "ung_vien"),
        ("NHATUYENDUNG", "nha_tuyen_dung"),
        ("QUANTRIVIEN", "admin")
    ]
    username = None
    avatar = CloudinaryField()
    email = models.EmailField(unique=True)
    so_dien_thoai = models.CharField(unique=True, max_length=12, blank=True, null=True)
    gioi_tinh = models.BooleanField(blank=True, null=True)
    ngay_sinh = models.DateField(blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    objects = CustomUserManager()

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "User"


class AnhTuyenDung(models.Model):

    anh = CloudinaryField(null=True, blank= True)
    tin_tuyen_dung = models.ForeignKey("TinTuyenDung", on_delete=models.CASCADE, related_name="anh_tuyen_dung")

class QuyMo(models.Model):

    quy_mo = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = "Quy mô"
        verbose_name_plural = "Quy mô"

    def __str__(self):
        return self.quy_mo

class CongTy(models.Model):

    ten_cong_ty =models.CharField(max_length=100)
    ma_so_thue = models.CharField(max_length=20, unique=True)
    website = models.CharField(max_length=200, blank=True, null=True)
    quy_mo = models.ForeignKey("QuyMo", on_delete=models.PROTECT, related_name="cong_ty")
    linh_vuc = models.ForeignKey("LinhVuc", on_delete=models.PROTECT, related_name="cong_ty")
    dia_chi = RichTextField(default=None)
    gioi_thieu = RichTextField()
    anh_logo = CloudinaryField()
    anh_nen = CloudinaryField()
    ngay_tao =  models.DateTimeField(auto_now_add=True)
    ngay_sua = models.DateTimeField(auto_now=True)
    xac_thuc = models.BooleanField(default=False)
    xet_duyet = models.BooleanField(default=False)

    def __str__(self):
        return self.ten_cong_ty

    class Meta:
        verbose_name = "Công ty"
        verbose_name_plural = "Công ty"
        ordering = ["-ngay_tao"]

class CV(models.Model):
    ten = models.CharField(max_length=50)
    cv = CloudinaryField(resource_type="raw")
    ung_vien = models.ForeignKey("UngVien",on_delete= models.CASCADE, related_name="CV")
    ngay_tao = models.DateTimeField(auto_now=True)
    trang_thai = models.BooleanField(default=True)

    class Meta:
        verbose_name = "CV"
        verbose_name_plural = "CV"
        ordering = ["-ngay_tao"]

    def __str__(self):
        return {self.ten}

# class DanhGiaCongTy(models.Model):
#
#     danh_gia = models.TextField(blank=True, null=True)
#     ngay_tao = models.DateTimeField(auto_now_add=True)
#     cong_ty_danh_gia = models.ForeignKey("CongTy", on_delete=models.CASCADE, related_name="danh_gia_cong_ty")
#     nguoi_danh_gia = models.ForeignKey("UngVien", on_delete=models.CASCADE, related_name="danh_gia_cong_ty")
#
# class DanhGiaUngVien(models.Model):
#
#     danh_gia = models.TextField(blank=True, null=True)
#     ngay_tao = models.DateTimeField(auto_now_add=True)
#     tin_tuyen_dung = models.ForeignKey("TinTuyenDung", on_delete=models.PROTECT, related_name="danh_gia_ung_vien")
#     nguoi_danh_gia = models.ForeignKey("NhaTuyenDung", on_delete=models.CASCADE, related_name="danh_gia_ung_vien")
#     ung_vien_duoc_danh_gia = models.ForeignKey("UngVien", on_delete=models.CASCADE, related_name="danh_gia_ung_vien")

class DanhGia(models.Model):
    nguoi_danh_gia = models.ForeignKey("User", on_delete=models.CASCADE, related_name="danh_gia")

    # Đối tượng được đánh giá: có thể là công ty hoặc ứng viên
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, blank=True, null=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey("content_type", "object_id")

    # Bối cảnh của đánh giá: gắn với một tin tuyển dụng cụ thể
    tin_tuyen_dung = models.ForeignKey("TinTuyenDung", on_delete=models.CASCADE, related_name="danh_gia", null=True,blank=True)
    noi_dung = models.TextField(blank=True, null=True)
    ngay_danh_gia = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-ngay_danh_gia"]
        unique_together = (
        "nguoi_danh_gia", "content_type", "object_id", "tin_tuyen_dung")

    def __str__(self):
        return f"{self.nguoi_danh_gia.email} đánh giá {self.doi_tuong_duoc_danh_gia} trong tin {self.tin_tuyen_dung.id}"

class DonUngTuyen(models.Model):
    DANH_GIA_CV = [
        ("CHO_XET_DUYET", "CHO_XET_DUYET"),
        ("PHU_HOP", "PHU_HOP"),
        ("KHONG_PHU_HOP", "KHONG_PHU_HOP")
    ]

    ngay_nop = models.DateTimeField(auto_now_add=True)
    ngay_xem = models.DateTimeField(blank=True, null=True)
    ngay_danh_gia = models.DateTimeField(blank=True, null=True)
    gioi_thieu = models.TextField(null=True, blank=True)
    trang_thai = models.BooleanField(default=False)
    danh_gia = models.CharField(max_length=20, choices=DANH_GIA_CV)
    tin_tuyen_dung = models.ForeignKey("TinTuyenDung",on_delete= models.CASCADE, related_name="don_ung_tuyen")
    ung_vien = models.ForeignKey("UngVien", on_delete=models.CASCADE, related_name="don_ung_tuyen")
    cv = CloudinaryField()
    ten_cv = models.CharField(max_length=50)
    hoan_thanh = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Đơn ứng tuyển"
        verbose_name_plural = "Đơn ứng tuyển"
        ordering = ["-ngay_nop"]

    def __str__(self):
        return self.ten_cv

class KyNangTag(models.Model):

    ten = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.ten

    class Meta:
        verbose_name = "Kỹ năng tag"
        verbose_name_plural = "Kỹ năng tag"

# class LichLamViec(models.Model):
#
#     ca_lam_viec = models.CharField(max_length=10)
#     thoi_gian_bat_dau =models.TimeField()
#     thoi_gian_ket_thuc = models.TimeField()
#     tin_tuyen_dung = models.ForeignKey("TinTuyenDung", on_delete=models.CASCADE, related_name="lich_lam_viec")
#     ngay_bat_dau = models.IntegerField(blank=True, null=True)
#     ngay_ket_thuc = models.IntegerField(blank=True, null=True)

class LinhVuc(models.Model):

    ten = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.ten

    class Meta:
        verbose_name = "lĩnh vưc"
        verbose_name_plural = "Lĩnh vực"
        ordering = ["ten"]

class NganhNgheTag(models.Model):

    nganh_nghe = models.CharField(unique=True, max_length=50)

    def __str__(self):
        return self.nganh_nghe

    class Meta:
        verbose_name = "Ngành nghề"
        verbose_name_plural = "Ngành nghề"
        ordering = ["nganh_nghe"]

class TheoDoi(models.Model):

    ngay_tao = models.DateTimeField(auto_now_add=True)
    ngay_sua = models.DateTimeField(auto_now=True)
    trang_thai = models.BooleanField(default=True)
    cong_ty = models.ForeignKey("CongTy",on_delete= models.CASCADE, related_name="theo_doi")
    ung_vien = models.ForeignKey("UngVien", on_delete= models.CASCADE, related_name="theo_doi")

class ThongBao(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ("tin_tuyen_dung_moi", "Có tin tuyển dụng mới từ công ty"),
        ("tin_nhan_moi", "Tin nhắn mới"),
        ("nha_tuyen_dung_xem_cv", "Nhà tuyển dụng vừa xem CV ứng tuyển của bạn"),
        ("nha_tuyen_dung_danh_gia-cv", "Nhà tuyển dụng vừa đánh giá CV của bạn"),
        ("ung_tuyen_cv_moi", "Có ứng viên vừa ứng tuyển tin tuyển dụng của bạn")
    ]

    user = models.ForeignKey("User", on_delete=models.CASCADE, related_name="thong_bao")

    loai_thong_bao = models.CharField(max_length=50, choices= NOTIFICATION_TYPE_CHOICES, default=True)
    noi_dung = models.TextField()
    ngay_tao = models.DateTimeField(auto_now_add=True)
    trang_thai = models.BooleanField(default=False)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, blank=True,null=True)
    object_id = PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey("content_type", "object_id")
    active = models.BooleanField(default=True)


    class Meta:
        ordering = ["-ngay_tao"]

    def __str__(self):
        return f"Thông báo cho {self.user.email}: {self.noi_dung[:50]}"

class KieuCongViec(models.Model):

    kieu_cong_viec = models.CharField(max_length=50)

    def __str__(self):
        return self.kieu_cong_viec

    class Meta:
        verbose_name = "Kiểu công việc"
        verbose_name_plural = "Kiểu công việc"
        ordering = ["kieu_cong_viec"]

class TinTuyenDung(models.Model):

    mo_ta_cong_viec = RichTextField()
    thoa_thuan = models.BooleanField(default=False)
    kieu_cong_viec = models.ForeignKey("KieuCongViec", on_delete=models.PROTECT, related_name="tin_tuyen_dung")
    ngay_tao = models.DateTimeField(auto_now_add=True)
    ngay_ket_thuc = models.DateTimeField(blank=True, null=True)
    ten_tuyen_dung = models.CharField(max_length=255)
    dia_diem = models.CharField(max_length=255, default=None)
    chi_tiet_dia_diem = RichTextField(default=None)
    yeu_cau_ky_nang = RichTextField()
    trang_thai = models.BooleanField(default=True)
    nha_tuyen_dung = models.ForeignKey("NhaTuyenDung", models.CASCADE)
    luong_toi_da = models.IntegerField(blank=True, null=True)
    luong_toi_thieu = models.IntegerField(blank=True, null=True)
    kinh_nghiem = models.IntegerField(blank=True, null=True)
    ky_nang = models.ManyToManyField("KyNangTag")
    nganh_nghe = models.ManyToManyField("NganhNgheTag")
    quyen_loi = RichTextField(null=True, blank=True)
    thoi_gian_lam_viec = RichTextField()
    vi_tri_tuyen_dung = models.ForeignKey("ViTri", on_delete=models.PROTECT, null=True, blank=True, related_name="tin_tuyen_dung")

    class Meta:
        verbose_name = "Tin tuyển dụng"
        verbose_name_plural = "Tin tuyển dụng"
        ordering = ["-ngay_tao"]

    def __str__(self):
        return self.ten_tuyen_dung

class ViTri(models.Model):

    ten = models.CharField(max_length=100)
    ngay_tao = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Vị trí"
        verbose_name_plural = "Vị trí"
        ordering = ["-ngay_tao"]

    def __str__(self):
        return self.ten

class UngVien(models.Model):

    gioi_thieu = models.TextField()
    xac_thuc = models.BooleanField(default=False)
    user = models.OneToOneField("User", models.CASCADE, related_name="ung_vien")

    class Meta:
        verbose_name = "Ứng viên"
        verbose_name_plural = "Ứng viên"

    def __str__(self):
        return  self.user.first_name + " " + self.user.last_name

class NhaTuyenDung(models.Model):

    xac_thuc = models.BooleanField(default=False)
    cong_ty = models.ForeignKey("CongTy", on_delete=models.PROTECT, related_name="nha_tuyen_dung", null=True,blank=True)
    user = models.OneToOneField("User", on_delete=models.CASCADE, related_name="nha_tuyen_dung")

    class Meta:
        verbose_name = "Nhà tuyển dụng"
        verbose_name_plural = "Nhà tuyển dụng"

    def __str__(self):
        return self.user.first_name +" "+ self.user.last_name

class XacThucCongTy(models.Model):

    url = CloudinaryField()
    cong_ty = models.ForeignKey("CongTy", on_delete=models.CASCADE, blank=True, null=True, related_name="xac_thuc_cong_ty")

    def __str__(self):
        return str(self.url.url)

class XacThucTuyenDung(models.Model):

    url = CloudinaryField()
    nha_tuyen_dung = models.ForeignKey("NhaTuyenDung", on_delete=models.CASCADE, blank=True, null=True, related_name="xac_thuc_tuyen_dung")

    def __str__(self):
        return str(self.url.url)

class TinDaLuu(models.Model):

    ngay_tao = models.DateTimeField(auto_now_add=True)
    ngay_sua = models.DateTimeField(auto_now=True)
    trang_thai = models.BooleanField(default=True)
    tin_tuyen_dung = models.ForeignKey("TinTuyenDung", on_delete=models.CASCADE, related_name="tin_da_luu")
    ung_vien = models.ForeignKey("UngVien", on_delete=models.CASCADE, related_name="tin_da_luu")
