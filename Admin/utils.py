from django.shortcuts import redirect
from functools import wraps
from django.shortcuts import redirect

def login_required_custom(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("user_id"):
            request.session["next_url"] = request.get_full_path()
            return redirect("admin:dang-nhap")
        return view_func(request, *args, **kwargs)
    return wrapper

def role_required(roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):

            user_id = request.session.get("user_id")
            user_role = request.session.get("VaiTro")

            if not user_id:
                return redirect("dang-nhap")

            if not user_role:
                return redirect("dang-nhap")

            # normalize
            user_role = str(user_role).lower()

            if user_role not in [r.lower() for r in roles]:
                return redirect("trang-chu:trang-chu")

            return view_func(request, *args, **kwargs)

        return wrapper
    return decorator

def require_permission(ten_quyen):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):

            # Chưa đăng nhập
            if not request.session.get("user_id"):
                return redirect("admin:dang-nhap")

            # Lấy quyền từ session
            user_permission = request.session.get("TenQuyen", "")

            print("SESSION TenQuyen:", user_permission)
            print("REQUIRED:", ten_quyen)

            # Chuẩn hóa
            user_permission = str(user_permission).strip().lower()
            ten_quyen_check = str(ten_quyen).strip().lower()

            # Không có quyền
            if user_permission != ten_quyen_check:
                return redirect("admin:khong-co-quyen")

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator