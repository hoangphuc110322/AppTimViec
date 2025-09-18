from cloudinary.cache.responsive_breakpoints_cache import instance

from TimViecLamBanThoiGian.models import TinTuyenDung, User, UngVien, NhaTuyenDung, CongTy, LinhVuc, NganhNgheTag, \
    KyNangTag, QuyMo, AnhTuyenDung, KieuCongViec, DonUngTuyen, CV, ViTri, TinDaLuu, ThongBao, DanhGia
from rest_framework import serializers
from django.utils import timezone

class KyNangTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = KyNangTag
        fields = ["id", "ten"]

class  NganhNgheTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = NganhNgheTag
        fields = ["id", "nganh_nghe"]

class QuyMoSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuyMo
        fields = ["id", "quy_mo"]

class LinhVucSerializer(serializers.ModelSerializer):
    class Meta:
        model = LinhVuc
        fields = ["id", "ten"]

class KieuCongViecSerializer(serializers.ModelSerializer):

    class Meta:
        model = KieuCongViec
        fields =["id", "kieu_cong_viec"]

class AnhTuyenDungSerializer(serializers.ModelSerializer):

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["anh"] = instance.anh.url if instance.anh else ''
        return data

    class Meta:
        model = AnhTuyenDung
        fields = ["id", "anh"]

class TinTuyenDungSerializer(serializers.ModelSerializer):
    cong_ty = serializers.SerializerMethodField()
    da_ung_tuyen = serializers.SerializerMethodField()
    da_luu = serializers.SerializerMethodField()

    def get_cong_ty(self,tin_tuyen_dung):
        return CongTySerializer(tin_tuyen_dung.nha_tuyen_dung.cong_ty).data

    def get_da_ung_tuyen(self, obj):
        request = self.context.get("request")
        user = request.user if request else None

        if user is None or not user.is_authenticated:
            return "NULL"

        if not hasattr(user, "ung_vien"):
            return "NULL"

        try:
            don_ung_tuyen = DonUngTuyen.objects.filter(ung_vien=user.ung_vien, tin_tuyen_dung=obj).first()
            if don_ung_tuyen:
                return don_ung_tuyen.danh_gia

        except DonUngTuyen.DoesNotExist:
            return "NULL"

    def get_da_luu(self,obj):
        request = self.context.get("request")
        user = request.user if request else None
        if user is None or not user.is_authenticated:
            return False

        if not hasattr(user, "ung_vien"):
            return "NULL"

        return TinDaLuu.objects.filter(ung_vien=user.ung_vien, tin_tuyen_dung=obj, trang_thai=True).exists()

    class Meta:
        model = TinTuyenDung
        fields = ["id", "thoa_thuan", "ten_tuyen_dung", "dia_diem", "ngay_tao",
                  "luong_toi_da", "luong_toi_thieu","cong_ty", "da_ung_tuyen", "ngay_ket_thuc", "da_luu", "thoi_gian_lam_viec"]

class TinTuyenDungDetailsSerializer(TinTuyenDungSerializer):
    # ky_nang = KyNangTagSerializer(many=True)
    # nganh_nghe = NganhNgheTagSerializer(many=True)
    ky_nang = serializers.PrimaryKeyRelatedField(queryset=KyNangTag.objects.all(), many=True, write_only=True)
    nganh_nghe = serializers.PrimaryKeyRelatedField(queryset=NganhNgheTag.objects.all(), many=True, write_only=True)
    anh_tuyen_dung = serializers.SerializerMethodField()

    def get_anh_tuyen_dung(self,tin_tuyen_dung):
        return AnhTuyenDungSerializer(tin_tuyen_dung.anh_tuyen_dung.all(), many=True).data

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['ky_nang'] = KyNangTagSerializer(instance.ky_nang, many=True).data
        data['nganh_nghe'] = NganhNgheTagSerializer(instance.nganh_nghe, many=True).data
        data['vi_tri_tuyen_dung'] = ViTriSerializer(instance.vi_tri_tuyen_dung).data

        request = self.context.get("request")
        if request and request.user.is_authenticated and request.user.role == "UNGVIEN":
            try:
                ung_vien = request.user.ung_vien
                don = DonUngTuyen.objects.filter(
                    ung_vien=ung_vien,
                    tin_tuyen_dung=instance
                ).first()
                data['hoan_thanh'] = don.hoan_thanh if don else None
            except UngVien.DoesNotExist:
                data['hoan_thanh'] = None

        return data

    def validate(self, data):
        luong_toi_thieu = data.get('luong_toi_thieu')
        luong_toi_da = data.get('luong_toi_da')
        thoa_thuan = data.get('thoa_thuan', False)
        ten_tuyen_dung = data.get('ten_tuyen_dung')
        ngay_ket_thuc = data.get('ngay_ket_thuc')

        if (luong_toi_thieu is not None and luong_toi_thieu < 0)or (luong_toi_da is not None and luong_toi_da < 0):
            raise serializers.ValidationError("Lương không được nhỏ hơn 0.")

        if luong_toi_thieu is not None and luong_toi_da is not None:
            if luong_toi_thieu > luong_toi_da:
                raise serializers.ValidationError("Lương tối thiểu không được lớn hơn lương tối đa.")

        if luong_toi_thieu is None and luong_toi_da is None and not thoa_thuan:
            raise serializers.ValidationError("Nếu không nhập lương thì cần đánh dấu là thoả thuận!")

        if not ten_tuyen_dung or not ten_tuyen_dung.strip():
            raise serializers.ValidationError("Tên tuyển dụng không được để trống hoặc chỉ chứa khoảng trắng.")

        if ngay_ket_thuc is not None and ngay_ket_thuc < timezone.now():
            raise serializers.ValidationError("Ngày kết thúc không được nhỏ hơn ngày hiện tại.")

        return data

    class Meta:
        model = TinTuyenDungSerializer.Meta.model
        fields = TinTuyenDungSerializer.Meta.fields + ["anh_tuyen_dung", "mo_ta_cong_viec", "yeu_cau_ky_nang", "chi_tiet_dia_diem", "quyen_loi","ky_nang", "nganh_nghe", "kieu_cong_viec", "anh_tuyen_dung", "kinh_nghiem", "vi_tri_tuyen_dung"]



class CongTySerializer(serializers.ModelSerializer):

    linh_vuc = serializers.PrimaryKeyRelatedField(queryset=LinhVuc.objects.all(), write_only=True)
    so_viec_lam = serializers.SerializerMethodField()
    theo_doi = serializers.SerializerMethodField()

    def get_so_viec_lam(self, instance):
        return TinTuyenDung.objects.filter(nha_tuyen_dung__cong_ty=instance, trang_thai=True).count()

    def get_theo_doi(self, CongTy):
        request = self.context.get('request')
        if request and request.user.is_authenticated and request.user.role == "UNGVIEN":
            return CongTy.theo_doi.filter(ung_vien=request.user.ung_vien, trang_thai=True).exists()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["anh_logo"] = instance.anh_logo.url if instance.anh_logo else ''
        data["anh_nen"] = instance.anh_nen.url if instance.anh_nen else ''
        data["linh_vuc"] = LinhVucSerializer(instance.linh_vuc).data
        return data

    class Meta:
        model = CongTy
        fields = ['id', 'ten_cong_ty', "linh_vuc", "anh_logo", "anh_nen", "so_viec_lam", "theo_doi", "xet_duyet"]
        extra_kwargs = {
            'xet_duyet': {
                'read_only': True
            }
        }

class CongTyDetailsSerializer(CongTySerializer):
    quy_mo = serializers.PrimaryKeyRelatedField(queryset=QuyMo.objects.all(), write_only=True)

    def get_tin_tuyen_dung(self,cong_ty):
        queryset = TinTuyenDung.objects.filter(nha_tuyen_dung__cong_ty=cong_ty)
        # if not queryset.exists():
        #     return []
        return TinTuyenDungSerializer(queryset,many=True).data

    def validate_ten_cong_ty(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên công ty không được chỉ chứa khoảng trắng.")
        return value

    # def validate(self, attrs):
    #     request = self.context.get('request')
    #     if request and request.method == 'POST':
    #         anh_list = request.FILES.getlist('hinh_anh')
    #         if len(anh_list) < 3:
    #             raise serializers.ValidationError("Bạn phải cung cấp ít nhất 3 hình ảnh xác thực công ty.")
    #     return super().validate(attrs)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["quy_mo"] = QuyMoSerializer(instance.quy_mo).data
        return data

    class Meta:
        model = CongTySerializer.Meta.model
        fields = CongTySerializer.Meta.fields + ["ma_so_thue", "website", "quy_mo", "dia_chi", "gioi_thieu"]

class UserSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField()

    def to_representation(self, instance):
        data = super().to_representation(instance)

        data['avatar'] = instance.avatar.url if instance.avatar else ""
        data['cong_ty_id'] = None
        data['xac_thuc_cong_ty'] = None


        if instance.role == "NHATUYENDUNG":
            ntd = getattr(instance, 'nha_tuyen_dung', None)
            if ntd and ntd.cong_ty:
                data['cong_ty_id'] = ntd.cong_ty.id
                data['xac_thuc_cong_ty'] = ntd.cong_ty.xac_thuc

        return data

    def validate_role(self, value):
        if value not in ["UNGVIEN", "NHATUYENDUNG"] :
            raise serializers.ValidationError("Không có quyền!")
        return value

    def create(self, validated_data):
        data = validated_data.copy()
        role = data.get("role")
        u = User(**data)
        u.set_password(u.password)
        u.save()

        if role == "UNGVIEN":
            UngVien.objects.create(user=u)
        elif role == "NHATUYENDUNG":
            NhaTuyenDung.objects.create(user=u)

        return u

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password', 'avatar', 'role', 'gioi_tinh', 'ngay_sinh', 'so_dien_thoai']
        extra_kwargs = {
            'password': {
                'write_only': True
            }
        }

class CVSerializer(serializers.ModelSerializer):

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["cv"] = instance.cv.url if instance.cv  else ""

        return  data

    class Meta:
        model = CV
        fields = ["id", "ten", "cv", "ngay_tao"]

class DonUngTuyenSerializer(serializers.ModelSerializer):
    ung_vien = serializers.PrimaryKeyRelatedField(queryset=UngVien.objects.all())

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["cv"] = instance.cv.url if instance.cv  else ""
        data["tin_tuyen_dung"] = TinTuyenDungSerializer(instance.tin_tuyen_dung, context=self.context).data
        data["ung_vien"] = UngVienSerializer(instance.ung_vien).data

        return data

    def validate(self, data):
        ung_vien = data["ung_vien"]
        tin_tuyen_dung = data["tin_tuyen_dung"]
        danh_gia = data["danh_gia"]

        if danh_gia not in ["CHO_XET_DUYET", "PHU_HOP", "KHONG_PHU_HOP"]:
            raise serializers.ValidationError("Giá trị đánh giá không hợp lệ.")

        if DonUngTuyen.objects.filter(ung_vien=ung_vien, tin_tuyen_dung=tin_tuyen_dung).exists():
            raise serializers.ValidationError("Bạn đã ứng tuyển tin tuyển dụng này.")

        return data

    class Meta:
        model = DonUngTuyen
        fields = ["id", "ung_vien", "ten_cv","ngay_nop", "gioi_thieu", "danh_gia", "ngay_xem", "ngay_danh_gia", "tin_tuyen_dung", "cv", "trang_thai", "hoan_thanh"]

class DonUngTuyenNTDSerializer(serializers.ModelSerializer):

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["cv"] = instance.cv.url if instance.cv else ""
        data["tin_tuyen_dung"] = TinTuyenDungSerializer(instance.tin_tuyen_dung).data

        return data

    class Meta:
        model = DonUngTuyen
        fields = ["id", "ten_cv", "ung_vien", "cv", "ngay_nop", "trang_thai", "danh_gia", "gioi_thieu", "tin_tuyen_dung", "ngay_danh_gia"]


class ViTriSerializer(serializers.ModelSerializer):

    class Meta:
        model = ViTri
        fields = ["id", "ten"]

class ThongBaoSerializer(serializers.ModelSerializer):
    doi_tuong = serializers.SerializerMethodField()

    class Meta:
        model = ThongBao
        fields = ["id", "loai_thong_bao","noi_dung","content_type","trang_thai","ngay_tao","doi_tuong","object_id", "active"
        ]
        read_only_fields = ["id", "ngay_tao"]

    def get_doi_tuong(self, obj):
        if isinstance(obj.content_object, DonUngTuyen):
            return "don_ung_tuyen"
        elif isinstance(obj.content_object, TinTuyenDung):
            return "tin_tuyen_dung"
        return None


class DanhGiaSerializer(serializers.ModelSerializer):
    doi_tuong = serializers.SerializerMethodField()

    class Meta:
        model = DanhGia
        fields = ["id", "nguoi_danh_gia", "noi_dung", "content_type", "ngay_danh_gia", "object_id", "tin_tuyen_dung", "doi_tuong"]
        read_only_fields = ["nguoi_danh_gia", "ngay_danh_gia", "ten_nguoi_danh_gia"]


    def get_doi_tuong(self, obj):

        if isinstance(obj.content_object, CongTy):
            return "cong_ty"
        elif isinstance(obj.content_object, UngVien):
            return "ung_vien"
        return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["ten_nguoi_danh_gia"] = instance.nguoi_danh_gia.first_name + " " +  instance.nguoi_danh_gia.last_name

        return data

class UngVienSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), write_only=True)


    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["user"] = UserSerializer(instance.user).data
        data["CV"] = CVSerializer(instance.CV.all(), many=True).data

        return data

    class Meta:
        model = UngVien
        fields = ["id", "user", "gioi_thieu", "CV"]

class TinTuyenDungUngTuyenSerializer(TinTuyenDungSerializer):

    def to_representation(self, instance):
        data = super().to_representation(instance)
        don_ung_tuyen = DonUngTuyen.objects.filter(tin_tuyen_dung=instance)
        data["don_ung_tuyen"] = DonUngTuyenSerializer(don_ung_tuyen, many=True, context=self.context).data

        return data

    class Meta:
        model = TinTuyenDungSerializer.Meta.model
        fields = TinTuyenDungSerializer.Meta.fields + ["don_ung_tuyen"]
