from rest_framework import permissions


class IsNhaTuyenDung(permissions.IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.role=="NHATUYENDUNG"

class IsUngVien(permissions.IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.role == "UNGVIEN"

class TinTuyenDungOwner(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, tin_tuyen_dung):
        return super().has_permission(request, view) and request.user.nha_tuyen_dung==tin_tuyen_dung.nha_tuyen_dung

class CongTyOwner(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, cong_ty):
        return super().has_permission(request, view) and request.user.nha_tuyen_dung.cong_ty==cong_ty

class DonUngTuyenOwner(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, don_ung_tuyen):
        return super().has_permission(request, view) and request.user.ung_vien == don_ung_tuyen.ung_vien


class IsOwnerOrRecruiter(permissions.BasePermission):
    """
    Cho phép quyền truy cập cho:
    - Nhà tuyển dụng xem đơn ứng tuyển của mình
    - Ứng viên xem đơn ứng tuyển của chính mình
    """
    def has_object_permission(self, request, view, obj):

        if request.user.role == "NHATUYENDUNG":
            # Kiểm tra nếu nhà tuyển dụng đăng tin tuyển dụng liên quan đến đơn ứng tuyển
            return obj.tin_tuyen_dung.nha_tuyen_dung == request.user.nha_tuyen_dung

        # Ứng viên chỉ có thể xem đơn ứng tuyển của chính mình
        if request.user.role == "UNGVIEN":
            return obj.ung_vien == request.user.ung_vien

        return False

class IsOwnerDongUngTuyenXetDuyet(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        return obj.tin_tuyen_dung.nha_tuyen_dung == request.user.nha_tuyen_dung

class IsSuperUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_superuser
