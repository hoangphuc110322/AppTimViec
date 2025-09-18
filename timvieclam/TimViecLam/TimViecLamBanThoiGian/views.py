from functools import wraps
import os
from http.client import HTTPResponse

from cloudinary.cache.responsive_breakpoints_cache import instance
from cloudinary.provisioning import users
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import viewsets, generics, status, parsers, permissions
from django.db import transaction

from TimViecLamBanThoiGian import serializers, paginators, perms
from TimViecLamBanThoiGian.models import CongTy, TinTuyenDung, NhaTuyenDung, User, UngVien, KyNangTag, NganhNgheTag, \
    AnhTuyenDung, TheoDoi, DonUngTuyen, CV, TinDaLuu, QuyMo, LinhVuc, ViTri, ThongBao, XacThucCongTy, XacThucTuyenDung, \
    DanhGia, KieuCongViec
from TimViecLamBanThoiGian.perms import IsUngVien
from TimViecLamBanThoiGian.serializers import KyNangTagSerializer, DonUngTuyenSerializer, ViTriSerializer, \
    TinTuyenDungUngTuyenSerializer
from django.core.mail import send_mail
from django.conf import settings
from rest_framework.exceptions import PermissionDenied
from django.contrib.auth.models import AnonymousUser
import cloudinary.uploader
from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone


def cap_nhat_trang_thai_tin_het_han():
    # Cập nhật trạng thái tin hết hạn
    TinTuyenDung.objects.filter(trang_thai=True, ngay_ket_thuc__lt=timezone.now()).update(trang_thai=False)


def cap_nhat_truoc_khi_xu_ly(view_func):
    @wraps(view_func)
    def wrapper(self, request, *args, **kwargs):
        # Gọi hàm cập nhật trạng thái tin hết hạn trước khi thực thi view
        cap_nhat_trang_thai_tin_het_han()
        return view_func(self, request, *args, **kwargs)

    return wrapper


class CongTyViewSet(viewsets.ViewSet, generics.ListAPIView, generics.RetrieveAPIView, generics.CreateAPIView,
                    generics.UpdateAPIView):
    queryset = CongTy.objects.filter(xac_thuc=True)
    serializer_class = serializers.CongTySerializer
    pagination_class = paginators.CongTyPagination

    def get_queryset(self):
        queryset = self.queryset
        query = self.request.query_params.get("q")

        if query:
            queryset = queryset.filter(
                models.Q(ten_cong_ty__icontains=query) | models.Q(linh_vuc__ten__icontains=query)).distinct()

        return queryset

    def get_serializer_class(self):
        if self.action in ['retrieve', "create", "update", "partial_update"]:
            return serializers.CongTyDetailsSerializer
        return serializers.CongTySerializer

    def get_permissions(self):
        if self.action in ['theo_doi'] and self.request.method.__eq__('POST'):
            return [perms.IsUngVien()]
        elif self.action == "create" and self.request.method.__eq__('POST'):
            return [permissions.IsAuthenticated(), perms.IsNhaTuyenDung()]
        elif self.action in ["update", "partial_update"]:
            return [perms.IsNhaTuyenDung(), perms.CongTyOwner()]
        elif self.action == "xac_thuc_cong_ty" and self.request.method == "PATCH":
            return [perms.IsNhaTuyenDung(), perms.CongTyOwner()]
        elif self.action in ["get_cong_ty"] and self.request.method.__eq__("GET"):
            return [perms.IsNhaTuyenDung()]
        return [permissions.AllowAny()]

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        user = request.user
        # if not request.user.is_authenticated:
        #     return Response({"detail": "User is not authenticated."}, status=status.HTTP_401_UNAUTHORIZED)

        nha_tuyen_dung = user.nha_tuyen_dung

        serializer = self.get_serializer(data=data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        cong_ty = serializer.save()
        nha_tuyen_dung.cong_ty = cong_ty
        nha_tuyen_dung.save(update_fields=["cong_ty"])

        return Response(self.get_serializer(cong_ty).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        cong_ty = self.get_object()
        data = request.data.copy()
        serializer = self.get_serializer(cong_ty, data=data, partial=kwargs.get('partial', False),
                                         context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        # cong_ty.xet_duyet = False
        # cong_ty.save(update_fields=["xet_duyet"])
        # Cập nhật ảnh nếu có ảnh mới gửi lên
        # anh_moi = request.FILES.getlist('hinh_anh')
        # if anh_moi:
        #     cong_ty.xac_thuc_cong_ty.all().delete()
        #     # Tạo mới
        #     for anh in anh_moi:
        #         XacThucCongTy.objects.create(cong_ty=cong_ty, hinh_anh=anh)
        return Response(self.get_serializer(cong_ty).data, status=status.HTTP_200_OK)

    @action(methods=["patch"], url_path="xac-thuc-cong-ty", detail=False)
    def xac_thuc_cong_ty(self, request):
        cong_ty = request.user.nha_tuyen_dung.cong_ty
        cong_ty.xet_duyet = False
        cong_ty.save(update_fields=["xet_duyet"])
        anh_moi = request.FILES.getlist('hinh_anh')
        if anh_moi:
            cong_ty.xac_thuc_cong_ty.all().delete()
            # Tạo mới
            for anh in anh_moi:
                XacThucCongTy.objects.create(cong_ty=cong_ty, url=anh)
        return Response(self.get_serializer(cong_ty).data, status=status.HTTP_200_OK)

    @action(methods=['get'], url_path='nha-tuyen-dung', detail=False)
    def get_cong_ty(self, request, pk=None):
        cong_ty = request.user.nha_tuyen_dung.cong_ty
        serializer = serializers.CongTyDetailsSerializer(cong_ty)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=['get'], url_path='tin-tuyen-dung', detail=True)
    def tin_tuyen_dung(self, request, pk):
        TinTuyenDung.objects.filter(trang_thai=True, ngay_ket_thuc__lt=timezone.now()).update(trang_thai=False)
        cong_ty = self.get_object()
        tin_tuyen_dung = TinTuyenDung.objects.filter(nha_tuyen_dung__cong_ty=cong_ty, trang_thai=True)
        serializer = serializers.TinTuyenDungSerializer(tin_tuyen_dung, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=['post'], url_path='theo-doi', detail=True)
    def theo_doi(self, request, pk):

        theo_doi, created = TheoDoi.objects.get_or_create(ung_vien=request.user.ung_vien, cong_ty=self.get_object())

        if not created:
            theo_doi.trang_thai = not theo_doi.trang_thai

        theo_doi.save()

        return Response(serializers.CongTySerializer(self.get_object(), context={'request': request}).data)

    # @action(methods=['get'], detail=True, url_path="chi-tiet-cong-ty")
    # def get_cong_ty_detail(self, request, pk):
    #     cong_ty = self.get_object()
    #     return Response(serializers.CongTyDetailsSerializer(cong_ty).data, status=status.HTTP_200_OK)

    @action(methods=["get"], url_path="danh-gia", detail=True)
    def get_danh_gia_cong_ty(self, request, pk=None):
        try:
            # Lấy content_type cho model CongTy
            cong_ty_ct = ContentType.objects.get_for_model(CongTy)

            # Lấy tất cả đánh giá về công ty có id = pk
            danh_gia = DanhGia.objects.filter(
                content_type=cong_ty_ct,
                object_id=pk
            )

            serializer = serializers.DanhGiaSerializer(danh_gia, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except CongTy.DoesNotExist:
            return Response({"error": "Công ty không tồn tại"}, status=status.HTTP_404_NOT_FOUND)


class TinTuyenDungViewSet(viewsets.ViewSet, generics.ListAPIView, generics.CreateAPIView, generics.RetrieveAPIView,
                          generics.UpdateAPIView):
    queryset = TinTuyenDung.objects.filter(trang_thai=True)
    serializer_class = serializers.TinTuyenDungSerializer
    pagination_class = paginators.TinTuyenDungPagination
    parser_classes = [parsers.JSONParser, parsers.MultiPartParser]

    def get_queryset(self):
        TinTuyenDung.objects.filter(trang_thai=True, ngay_ket_thuc__lt=timezone.now()).update(trang_thai=False)
        queryset = self.queryset
        query = self.request.query_params.get("kw")
        muc_luong = self.request.query_params.get("muc_luong")

        if query:
            dia_diem = queryset.filter(dia_diem__icontains=query)
            nganh_nghe = queryset.filter(nganh_nghe__nganh_nghe__icontains=query)
            queryset = (dia_diem | nganh_nghe).distinct()

        if muc_luong:
            queryset = queryset.filter(
                models.Q(luong_toi_thieu__lte=muc_luong) & models.Q(luong_toi_da__gte=muc_luong))

        return queryset

    def get_serializer_class(self):
        if self.action in ["retrieve", "create", "update", "partial_update"]:
            return serializers.TinTuyenDungDetailsSerializer
        return serializers.TinTuyenDungSerializer

    def get_permissions(self):
        if self.action == "create":
            return [perms.IsNhaTuyenDung()]
        elif self.action in ["partial_update", "update"]:
            return [perms.TinTuyenDungOwner(), perms.IsNhaTuyenDung()]
        elif self.action in ["ung-tuyen", "luu_tin"] and self.request.method.__eq__("POST"):
            return [perms.IsUngVien()]
        elif self.action in ["get_tin_da_dang", "danh_sach_cv"] and self.request.method.__eq__("GET"):
            return [perms.IsNhaTuyenDung()]
        elif self.action in ["get_tin_da_luu"] and self.request.method.__eq__("GET"):
            return [perms.IsUngVien()]
        return [permissions.AllowAny()]

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        nha_tuyen_dung = request.user.nha_tuyen_dung

        # Kiểm tra công ty đã xác thực
        if not nha_tuyen_dung.cong_ty or not nha_tuyen_dung.cong_ty.xac_thuc:
            return Response(
                {
                    "detail": "Công ty của bạn chưa được tạo hoặc xác thực. Vui lòng xác thực hoặc tạo công ty trước khi đăng tin tuyển dụng."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        tin_tuyen_dung = serializer.save(nha_tuyen_dung=nha_tuyen_dung)

        # Xử lý ảnh sau khi đã tạo TinTuyenDung
        anh_list = request.FILES.getlist('anh_tuyen_dung')
        if anh_list:
            for file in anh_list:
                AnhTuyenDung.objects.create(tin_tuyen_dung=tin_tuyen_dung, anh=file)

        danh_sach_ung_vien = TheoDoi.objects.filter(cong_ty=nha_tuyen_dung.cong_ty).select_related("ung_vien")
        link = f"http://127.0.0.1:8000/tin-tuyen-dung/{tin_tuyen_dung.id}/"

        for theo_doi in danh_sach_ung_vien:
            ung_vien = theo_doi.ung_vien
            send_mail(
                subject="Tin tuyển dụng mới từ công ty bạn theo dõi",
                message=f"Công ty {nha_tuyen_dung.cong_ty.ten_cong_ty} vừa đăng tin tuyển dụng: {tin_tuyen_dung.ten_tuyen_dung}\n\n"
                        f"Nhấn vào liên kết sau để xem chi tiết tin tuyển dụng: {link}",
                from_email="hoangphuc982004@gmail.com",
                recipient_list=[ung_vien.user.email],
                fail_silently=False,
                html_message=f"""
                       <p>Công ty <strong>{nha_tuyen_dung.cong_ty.ten_cong_ty}</strong> vừa đăng tin tuyển dụng: <strong>{tin_tuyen_dung.ten_tuyen_dung}</strong></p>
                       <p><a href="{link}">Nhấn tại đây!</a> để xem chi tiết tin tuyển dụng.</p>
                   """
            )

            ThongBao.objects.create(
                user=ung_vien.user,
                noi_dung=f"{self.request.user.nha_tuyen_dung.cong_ty.ten_cong_ty} có một tin tuyển dụng mới !!!",
                loai_thong_bao="tin_tuyen_dung_moi",
                content_type=ContentType.objects.get_for_model(TinTuyenDung),
                object_id=tin_tuyen_dung.id
            )

        serializer_class = self.get_serializer_class()

        return Response(serializer_class(tin_tuyen_dung,context={'request': request}).data, status=status.HTTP_201_CREATED)

    @action(methods=["post"], detail=True, url_path="ung-tuyen")
    def ung_tuyen(self, request, pk):
        ung_vien = request.user.ung_vien
        tin_tuyen_dung = get_object_or_404(TinTuyenDung, pk=pk)
        cv = request.data.get("cv_id")
        gioi_thieu = request.data.get("gioi_thieu")
        if not cv:
            return Response({"error": "Vui lòng chọn CV."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            cv = CV.objects.get(id=cv, ung_vien=ung_vien)
        except CV.DoesNotExist:
            return Response({"error": "CV không hợp lệ hoặc không thuộc về bạn."}, status=status.HTTP_400_BAD_REQUEST)

        # if DonUngTuyen.objects.filter(ung_vien=ung_vien, tin_tuyen_dung=tin_tuyen_dung).exists():
        #     return Response({"error": "Bạn đã ứng tuyển tin này rồi."}, status=status.HTTP_400_BAD_REQUEST)

        don_ung_tuyen = DonUngTuyen.objects.create(
            ung_vien=ung_vien,
            tin_tuyen_dung=tin_tuyen_dung,
            cv=cv.cv,  # copy đường dẫn file
            ten_cv=cv.ten,
            gioi_thieu=gioi_thieu,
            danh_gia="CHO_XET_DUYET"
        )

        ThongBao.objects.create(
            user=tin_tuyen_dung.nha_tuyen_dung.user,
            noi_dung=f"{ung_vien.user.first_name} {ung_vien.user.last_name} vừa ứng tuyển tin tuyển dụng của bạn !!!",
            loai_thong_bao="ung_tuyen_cv_moi",
            content_type=ContentType.objects.get_for_model(DonUngTuyen),
            object_id=don_ung_tuyen.id
        )

        return Response(serializers.DonUngTuyenSerializer(don_ung_tuyen).data, status=status.HTTP_201_CREATED)

    @action(methods=['post'], url_path='luu-tin', detail=True)
    def luu_tin(self, request, pk):
        tin_da_luu, created = TinDaLuu.objects.get_or_create(ung_vien=request.user.ung_vien,
                                                             tin_tuyen_dung=self.get_object())

        if not created:
            tin_da_luu.trang_thai = not tin_da_luu.trang_thai

        tin_da_luu.save()

        return Response(serializers.TinTuyenDungSerializer(self.get_object(), context={'request': request}).data)

    # Xem tin da dang
    @action(methods=["get"], url_path="tin-da-dang", detail=False)
    def get_tin_da_dang(self, request):
        nha_tuyen_dung = request.user.nha_tuyen_dung
        tin_da_dang = TinTuyenDung.objects.filter(nha_tuyen_dung=nha_tuyen_dung)
        return Response(serializers.TinTuyenDungDetailsSerializer(tin_da_dang, many=True).data,
                        status=status.HTTP_200_OK)

    @action(methods=["get"], url_path="tin-da-luu", detail=False)
    def get_tin_da_luu(self, request):
        ung_vien = request.user.ung_vien
        tin_da_luu = ung_vien.tin_da_luu.filter(trang_thai=True)
        tin_tuyen_dung = [tin.tin_tuyen_dung for tin in tin_da_luu]

        paginator = paginators.TinDaLuuPagination()
        page = paginator.paginate_queryset(tin_tuyen_dung, request, view=self)

        if page is not None:
            serializer = serializers.TinTuyenDungSerializer(page, many=True, context={"request": request})
            return paginator.get_paginated_response(serializer.data)

        # Serialize dữ liệu
        serializer = serializers.TinTuyenDungSerializer(tin_tuyen_dung, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=["get"], url_path="tin-da-dang-ung-tuyen", detail=False, permission_classes=[perms.IsNhaTuyenDung])
    def get_don_ung_tuyen_nha_tuyen_dung(self, request):
        nha_tuyen_dung = request.user.nha_tuyen_dung
        tin_da_dang = TinTuyenDung.objects.filter(nha_tuyen_dung=nha_tuyen_dung)
        serializer = TinTuyenDungUngTuyenSerializer(tin_da_dang, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    # Xem 1 cv
    # @action(methods=["get"], detail=True, url_path="xet-duyet-cv")
    # def xet_duyet_cv(self, request, pk=None):
    #
    #     don = request.data.get("don_ung_tuyen_id")
    #     don_ung_tuyen = DonUngTuyen.objects.filter()
    #
    #     if not don_ung_tuyen:
    #         return Response({"error": "CV không hợp lệ hoặc không tồn tại trong danh sách ứng tuyển."},
    #                         status=status.HTTP_400_BAD_REQUEST)
    #
    #     # Cập nhật trạng thái xét duyệt CV
    #     status_xet_duyet = request.data.get("status_xet_duyet")
    #
    #     if status_xet_duyet not in [True, False]:
    #         return Response({"error": "Trạng thái xét duyệt không hợp lệ."}, status=status.HTTP_400_BAD_REQUEST)
    #
    #     # Cập nhật trạng thái của đơn ứng tuyển
    #     don_ung_tuyen.danh_gia = status_xet_duyet
    #     don_ung_tuyen.save()
    #
    #     # Trả về phản hồi thành công
    #     return Response({"message": "Cập nhật trạng thái xét duyệt thành công."}, status=status.HTTP_200_OK)


class DonUngTuyenViewSet(viewsets.ViewSet, generics.RetrieveAPIView):
    queryset = DonUngTuyen.objects.all()
    serializer_class = serializers.DonUngTuyenSerializer
    pagination_class = paginators.DonUngTuyenPagination
    parser_classes = [parsers.MultiPartParser, parsers.JSONParser]
    permission_classes = [permissions.IsAuthenticated, perms.IsOwnerOrRecruiter]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        user = request.user
        # Nếu chưa xem lần nào -> cập nhật ngày xem
        if hasattr(user, "nha_tuyen_dung") and instance.ngay_xem is None:
            instance.ngay_xem = timezone.now()
            instance.trang_thai = True
            instance.save(update_fields=["ngay_xem", "trang_thai"])

            ThongBao.objects.create(
                user=instance.ung_vien.user,
                noi_dung=f"Nhà tuyển dụng {user.nha_tuyen_dung.user.first_name} {user.nha_tuyen_dung.user.last_name} vừa xem đơn ứng tuyển của bạn!!!",
                loai_thong_bao="nha_tuyen_dung_xem_cv",
                content_type=ContentType.objects.get_for_model(DonUngTuyen),
                object_id=instance.id
            )

            link = f"http://127.0.0.1:8000/tin-tuyen-dung/{instance.tin_tuyen_dung.id}/"
            send_mail(
                subject="Nhà tuyển dụng vừa xem đơn ứng tuyển của bạn",
                message=f"Nhà tuyển dụng {user.nha_tuyen_dung.user.first_name} {user.nha_tuyen_dung.user.last_name} vừa xem đơn ứng tuyển của bạn!!!\n\n"
                        f"Nhấn vào liên kết sau để xem chi tiết : {link}",
                from_email="hoangphuc982004@gmail.com",
                recipient_list=[instance.ung_vien.user.email],
                fail_silently=False,
                html_message=f"""
                        <p>Nhà tuyển dụng <strong>{user.nha_tuyen_dung.user.first_name} {user.nha_tuyen_dung.user.last_name}</strong> vừa xem đơn ứng tuyển của bạn</p>
                        <p><a href="{link}">Nhấn tại đây!</a> để xem chi tiết.</p>
                    """
            )

            # Nếu là ứng viên hoặc đơn đã được xem => chỉ trả về kết quả
        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="lich-su-ung-tuyen", permission_classes=[perms.IsUngVien])
    def lich_su_ung_tuyen(self, request):
        don_ung_tuyen = DonUngTuyen.objects.filter(ung_vien=request.user.ung_vien)
        serializer = serializers.DonUngTuyenSerializer(don_ung_tuyen, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    # Xem danh sach cv ung tuyen
    @action(methods=["get"], detail=False, url_path="nha-tuyen-dung", permission_classes=[perms.IsNhaTuyenDung])
    def danh_sach_cv(self, request, pk=None):
        nha_tuyen_dung = request.user.nha_tuyen_dung
        tin_tuyen_dung = TinTuyenDung.objects.filter(nha_tuyen_dung=nha_tuyen_dung)
        don_ung_tuyen_list = DonUngTuyen.objects.filter(tin_tuyen_dung__in=tin_tuyen_dung)
        serializer = DonUngTuyenSerializer(don_ung_tuyen_list, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # Xet duyet CV
    @action(methods=["patch"], detail=True, url_path="xet-duyet-cv",
            permission_classes=[perms.IsNhaTuyenDung, perms.IsOwnerDongUngTuyenXetDuyet])
    def xet_duyet_cv(self, request, pk=None):

        don_ung_tuyen = get_object_or_404(DonUngTuyen, pk=pk)
        xet_duyet = request.data.get("danh_gia")

        if xet_duyet not in ["PHU_HOP", "KHONG_PHU_HOP"]:
            return Response({"detail": "Trạng thái không hợp lệ."}, status=status.HTTP_400_BAD_REQUEST)

        don_ung_tuyen.danh_gia = xet_duyet
        don_ung_tuyen.ngay_danh_gia = timezone.now()
        don_ung_tuyen.save()

        ThongBao.objects.create(
            user=don_ung_tuyen.ung_vien.user,
            noi_dung=f"Nhà tuyển dụng {self.request.user.nha_tuyen_dung.user.first_name} {self.request.user.nha_tuyen_dung.user.last_name} vừa đánh giá đơn ứng tuyển của bạn!!!",
            loai_thong_bao="nha_tuyen_dung_danh_gia-cv",
            content_type=ContentType.objects.get_for_model(DonUngTuyen),
            object_id=don_ung_tuyen.id
        )
        link = f"http://127.0.0.1:8000/don-ung-tuyen/lich-su-ung-tuyen/"
        send_mail(
            subject="Nhà tuyển dụng vừa đánh giá đơn ứng tuyển của bạn",
            message=f"Nhà tuyển dụng {self.request.user.nha_tuyen_dung.user.first_name} {self.request.user.nha_tuyen_dung.user.last_name} vừa đánh giá đơn ứng tuyển của bạn!!!\n\n"
                    f"Nhấn vào liên kết sau để xem chi tiết : {link}",
            from_email="hoangphuc982004@gmail.com",
            recipient_list=[don_ung_tuyen.ung_vien.user.email],
            fail_silently=False,
            html_message=f"""
                                       <p>Nhà tuyển dụng <strong>{self.request.user.nha_tuyen_dung.user.first_name} {self.request.user.nha_tuyen_dung.user.last_name}</strong> vừa đánh giá đơn ứng tuyển của bạn</p>
                                       <p><a href="{link}">Nhấn tại đây!</a> để xem chi tiết.</p>
                                   """
        )

        serializer = DonUngTuyenSerializer(don_ung_tuyen)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'], url_path='hoan-thanh', permission_classes=[perms.IsNhaTuyenDung])
    def danh_dau_hoan_thanh(self, request, pk=None):
        don_ung_tuyen = self.get_object()

        if don_ung_tuyen.tin_tuyen_dung.nha_tuyen_dung.user != request.user:
            return Response({'error': 'Bạn không có quyền đánh dấu đơn này.'}, status=status.HTTP_403_FORBIDDEN)

        don_ung_tuyen.hoan_thanh = True
        don_ung_tuyen.save()
        return Response(DonUngTuyenSerializer(don_ung_tuyen).data, status=status.HTTP_200_OK)
    # @action(methods=['get'], detail=True, url_path="chi-tiet-tin-tuyen-dung")
    # def get_tin_tuyen_dung_detail(self, request, pk):
    #     instance = self.get_object()
    #     serializer = self.get_serializer(instance)
    #     return Response(serializer.data, status=status.HTTP_200_OK)

    # @action(methods=['get'], detail=True, url_path="chi-tiet-tin-tuyen-dung")
    # def get_tin_tuyen_dung_detail(self, request, pk):
    #     tin_tuyen_dung = self.get_object()
    #     return Response(serializers.CongTyDetailsSerializer(tin_tuyen_dung).data, status=status.HTTP_200_OK)


class CVViewSet(viewsets.ViewSet, generics.ListAPIView, generics.RetrieveAPIView):
    serializer_class = serializers.CVSerializer
    permission_classes = [IsUngVien]
    parser_classes = [parsers.MultiPartParser]

    def get_queryset(self):
        ung_vien = self.request.user.ung_vien
        return CV.objects.filter(ung_vien=ung_vien, trang_thai=True)

    def create(self, request, *args, **kwargs):
        ten = request.data.get("ten")
        cv_file = request.FILES.get("cv")

        if not ten or not cv_file:
            return Response({"error": "Tên và CV là bắt buộc!"}, status=status.HTTP_400_BAD_REQUEST)

        ext = os.path.splitext(cv_file.name)[1].lower()
        if ext not in ['.pdf', '.docx']:
            return Response({"error": "Chỉ chấp nhận file .pdf hoặc .docx"}, status=status.HTTP_400_BAD_REQUEST)

        if cv_file.size > 5 * 1024 * 1024:
            return Response({"error": "Dung lượng file phải nhỏ hơn 5MB."}, status=status.HTTP_400_BAD_REQUEST)

        ung_vien = self.request.user.ung_vien  # Lấy đối tượng ứng viên của người dùng hiện tại
        cv = CV.objects.create(ten=ten, cv=cv_file, ung_vien=ung_vien)

        # cv = CV.objects.create(ten=ten, cv=cv_file, ung_vien=ung_vien)

        serializer = serializers.CVSerializer(cv)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        cv = self.get_object()

        cv_file = request.FILES.get("cv")
        if cv_file:
            ext = os.path.splitext(cv_file.name)[1].lower()
            if ext not in ['.pdf', '.docx']:
                return Response({"error": "Chỉ chấp nhận file .pdf hoặc .docx"}, status=status.HTTP_400_BAD_REQUEST)

        updated_data = {
            "ten": request.data.get("ten", cv.ten),
            "cv": cv_file if cv_file else cv.cv,
        }

        serializer = serializers.CVSerializer(cv, data=updated_data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        cv = self.get_object()
        cv.trang_thai = False
        cv.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserViewSet(viewsets.ViewSet, generics.CreateAPIView):
    queryset = User.objects.filter(is_active=True)
    serializer_class = serializers.UserSerializer
    parser_classes = [parsers.MultiPartParser]

    def create(self, request, *args, **kwargs):
        password = request.data.get("password")
        confirm_password = request.data.get("confirm")

        if password != confirm_password:
            return Response(
                {"error": "Mật khẩu xác nhận không khớp."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().create(request, *args, **kwargs)

    @action(methods=["get", "patch"], url_path="current-user", detail=False,
            permission_classes=[permissions.IsAuthenticated])
    def get_current_user(self, request):
        u = request.user
        if request.method.__eq__("PATCH"):
            for k, v in request.data.items():
                if k in ["username", "first_name", "last_name", "avatar", "so_dien_thoai", "ngay_sinh", "gioi_tinh"]:
                    setattr(u, k, v)
                elif k.__eq__('password'):
                    data = request.data
                    old_password = data.get("old_password")
                    new_password = data.get("new_password")
                    confirm_password = data.get("confirm_password")
                    if not old_password or not u.check_password(old_password):
                        return Response(
                            {"message": "Old Password is incorrect."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    if new_password != confirm_password:
                        return Response(
                            {"message": "Passwords do not match."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    if not new_password:
                        return Response(
                            {"message": "Password cannot be empty."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    if len(new_password) < 6:
                        return Response(
                            {"message": "Password must be at least 6 characters long."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    u.set_password(v)
            u.save()
        return Response(serializers.UserSerializer(u).data)

    # action(methods=["get"], url_path="current-user/tin-da-luu", detail=False, parser_classes=[permissions.IsAuthenticated])
    # def get_tin_da_luu(self, request):
    #     tin_da_luu = User.objects.


class KyNangTagViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = KyNangTag.objects.all()
    serializer_class = serializers.KyNangTagSerializer


class NganhNgheTagViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = NganhNgheTag.objects.all()
    serializer_class = serializers.NganhNgheTagSerializer


class QuyMoViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = QuyMo.objects.all()
    serializer_class = serializers.QuyMoSerializer


class LinhVucViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = LinhVuc.objects.all()
    serializer_class = serializers.LinhVucSerializer


class ViTriViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = ViTri.objects.all()
    serializer_class = serializers.ViTriSerializer


class KieuCongViecViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = KieuCongViec.objects.all()
    serializer_class = serializers.KieuCongViecSerializer


class ThongBaoViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(methods=["get"], detail=False, url_path="list")
    def list_notifications(self, request):
        try:
            with transaction.atomic():
                thong_bao = ThongBao.objects.filter(user=request.user, active=True)
                serializer = serializers.ThongBaoSerializer(
                    thong_bao, many=True
                )
                return Response(serializer.data)
        except Exception as e:
            raise

    @action(methods=["post"], detail=True, url_path="da-xem")
    def da_xem(self, request, pk=None):
        try:
            with transaction.atomic():
                thong_bao = get_object_or_404(ThongBao, pk=pk, user=request.user)
                thong_bao.trang_thai = True
                thong_bao.save()
                return Response({"message": "Đã xem thông báo."})
        except Exception as e:
            raise

    @action(methods=["patch"], detail=False, url_path="da-xem-tat-ca")
    def da_xem_tat_ca(self, request):
        thong_bao_chua_doc = ThongBao.objects.filter(user=request.user, trang_thai=False)

        thong_bao_chua_doc.update(trang_thai=True)

        return Response({"message": "Đã đánh dấu tất cả thông báo là đã xem"}, status=status.HTTP_200_OK)

    @action(methods=["delete"], detail=False, url_path="xoa-tat-ca")
    def xoa_tat_ca(self, request):
        danh_sach_thong_bao = ThongBao.objects.filter(user=request.user, active=True)

        danh_sach_thong_bao.update(active=False)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def destroy(self, request, pk=None):

        thong_bao = get_object_or_404(ThongBao, pk=pk, user=request.user)
        thong_bao.active = False
        thong_bao.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class DanhGiaViewSet(viewsets.ViewSet, ):
    queryset = DanhGia.objects.all()
    serializer_class = serializers.DanhGiaSerializer
    parser_classes = [parsers.MultiPartParser, parsers.JSONParser]

    def create(self, request, *args, **kwargs):
        # Lấy dữ liệu từ request
        object_id = request.data.get('object_id')
        content_type_id = request.data.get('content_type')  # hoặc bạn có cách lấy content_type khác

        # Kiểm tra DonUngTuyen có hoan_thanh=True hay không
        # (Bạn có thể kiểm tra dựa trên content_type và object_id)
        from django.contrib.contenttypes.models import ContentType
        don_ung_tuyen_ct = ContentType.objects.get_for_model(DonUngTuyen)
        if int(content_type_id) != don_ung_tuyen_ct.id:
            return Response({"error": "Chỉ được đánh giá đơn ứng tuyển."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            don_ung_tuyen = DonUngTuyen.objects.get(id=object_id)
        except DonUngTuyen.DoesNotExist:
            return Response({"error": "Đơn ứng tuyển không tồn tại."}, status=status.HTTP_404_NOT_FOUND)

        if not don_ung_tuyen.hoan_thanh:
            return Response({"error": "Chỉ được đánh giá khi đơn ứng tuyển đã hoàn thành."},
                            status=status.HTTP_403_FORBIDDEN)

        # Nếu hợp lệ thì tạo đánh giá như bình thường
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='cong-ty', permission_classes=[perms.IsUngVien])
    def danh_gia_cong_ty(self, request):
        user = request.user
        data = request.data.copy()

        try:
            tin_tuyen_dung_id = data.get("tin_tuyen_dung")
            object_id = data.get("object_id")  # ID của công ty được đánh giá

            if not tin_tuyen_dung_id or not object_id:
                return Response({"error": "Thiếu tin_tuyen_dung hoặc object_id"}, status=status.HTTP_400_BAD_REQUEST)

            tin_td = TinTuyenDung.objects.get(id=tin_tuyen_dung_id)

            da_ung_tuyen = DonUngTuyen.objects.filter(
                ung_vien=user.ung_vien,
                tin_tuyen_dung=tin_td,
                hoan_thanh=True
            ).exists()

            if not da_ung_tuyen:
                return Response({"error": "Bạn chỉ có thể đánh giá sau khi đã hoàn thành công việc"},
                                status=status.HTTP_403_FORBIDDEN)

            # Lấy content_type của model CongTy
            content_type = ContentType.objects.get_for_model(CongTy)

            data["content_type"] = content_type.id
            data["nguoi_danh_gia"] = user.id

            serializer = serializers.DanhGiaSerializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save(nguoi_danh_gia=user, content_type=content_type)

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except TinTuyenDung.DoesNotExist:
            return Response({"error": "Tin tuyển dụng không tồn tại"}, status=status.HTTP_404_NOT_FOUND)


class DanhGiaUngVienViewSet(viewsets.ViewSet,generics.ListAPIView, generics.RetrieveAPIView):
    serializer_class = serializers.UngVienSerializer
    parser_classes = [parsers.MultiPartParser, parsers.JSONParser]
    queryset = UngVien.objects.all()

    def get_permissions(self):
        if self.action in ['list']:
            return [perms.IsSuperUser()]
        elif self.action in ["get_danh_gia_ung_vien"] and self.request.method.__eq__("POST"):
            return [perms.IsNhaTuyenDung()]
        return [permissions.AllowAny()]

    @action(methods=["get", "post"], detail=True, url_path="danh-gia")
    def get_danh_gia_ung_vien(self, request, pk=None):
        user = request.user
        if request.method == "GET":
            content_type = ContentType.objects.get_for_model(UngVien)
            danh_gia = DanhGia.objects.filter(object_id=pk, content_type=content_type)
            serializer = serializers.DanhGiaSerializer(danh_gia, many=True)

            return Response(serializer.data, status=status.HTTP_200_OK)

        elif request.method == "POST":

            data = request.data.copy()
            data["object_id"] = pk
            data["content_type"] = ContentType.objects.get_for_model(UngVien).id
            tin_id = data.get("tin_tuyen_dung")

            print(data)

            if not tin_id:
                return Response({"error": "Thiếu id tin tuyển dụng!"}, status=status.HTTP_400_BAD_REQUEST)

            tin = get_object_or_404(TinTuyenDung, id=tin_id)

            if tin.nha_tuyen_dung != user.nha_tuyen_dung:
                return Response({"error": "Bạn không có quyền đánh giá ứng viên này!!!"},
                                status=status.HTTP_403_FORBIDDEN)

            # 3. Kiểm tra đơn ứng tuyển đã hoàn thành
            don = DonUngTuyen.objects.filter(ung_vien=pk, tin_tuyen_dung=tin, hoan_thanh=True).first()
            if not don:
                return Response({"error": "Không thể đánh giá khi chưa hoàn thành!!!"},
                                status=status.HTTP_400_BAD_REQUEST)

            serializer = serializers.DanhGiaSerializer(data=data)

            if serializer.is_valid():
                serializer.save(nguoi_danh_gia=request.user)
                return Response(serializer.data, status=status.HTTP_201_CREATED)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
