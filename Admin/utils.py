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

def require_permission(permissions):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            if not request.session.get("user_id"):
                return redirect("admin:dang-nhap")

            user_permission = request.session.get("Permission", "")

            # chuẩn hóa
            user_permission = str(user_permission).strip().lower()

            # đảm bảo permissions là list
            if isinstance(permissions, str):
                permissions_list = [permissions.lower()]
            else:
                permissions_list = [p.strip().lower() for p in permissions]

            # check quyền (OR)
            if user_permission not in permissions_list:
                return redirect("admin:khong-co-quyen")

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator