from django.shortcuts import redirect, render
from Admin.Models.M_nguoi_dung import M_nguoi_dung
from Admin.utils import login_required_custom
from Admin.Models.M_nhan_su import M_nhan_su 
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from Admin.utils import require_permission

@login_required_custom
# @require_permission("trang-admin")
def index(request):
    return render(request, 'QuanTri/index.html')

def khong_co_quyen(request):
    return render(request, 'QuanTri/khong-co-quyen.html')

@login_required_custom
def doi_mat_khau(request):
    user_model = M_nguoi_dung()
    user_id = request.session.get("user_id")  
    errors = {}

    if request.method == "POST":
        mat_khau_cu = request.POST.get("MatKhauCu", "").strip()
        mat_khau_moi = request.POST.get("MatKhauMoi", "").strip()
        xac_nhan_moi = request.POST.get("XacNhanMatKhauMoi", "").strip()

        if not mat_khau_cu:
            errors['MatKhauCu'] = "Vui lòng nhập mật khẩu cũ"
        if not mat_khau_moi:
            errors['MatKhauMoi'] = "Vui lòng nhập mật khẩu mới"
        if not xac_nhan_moi:
            errors['XacNhanMatKhauMoi'] = "Vui lòng xác nhận mật khẩu mới"
        if mat_khau_moi and xac_nhan_moi and mat_khau_moi != xac_nhan_moi:
            errors['XacNhanMatKhauMoi'] = "Mật khẩu mới và xác nhận mật khẩu không khớp"

        if not errors:
            ket_qua = user_model.doi_mat_khau(user_id, mat_khau_cu, mat_khau_moi)
            if ket_qua.get("success"):
                messages.success(request, ket_qua.get("message"))

                # XÓA SESSION (logout)
                request.session.flush()

                return render(request, "doi-mat-khau.html", {
                    "errors": {},
                    "redirect_login": True   # flag để JS xử lý
                })
            else:
                errors['MatKhauCu'] = ket_qua.get("message")

        return render(request, "QuanTri/doi-mat-khau.html", {"errors": errors})

    return render(request, "QuanTri/doi-mat-khau.html", {"errors": errors})

@login_required_custom
@csrf_exempt
def reset_mat_khau(request):
    user_model = M_nguoi_dung()
    ds_nguoi_dung = user_model.dsNguoiDung()

    if request.method == "POST":
        try:
            email = request.POST.get("Email", "").strip()
            mat_khau_moi = request.POST.get("MatKhauMoi", "").strip()

            errors = {}

            if not email:
                errors['Email'] = "Vui lòng chọn email người dùng"
            if not mat_khau_moi:
                errors['MatKhauMoi'] = "Vui lòng nhập mật khẩu mới"

            if errors:
                return JsonResponse({"success": False, "errors": errors, "message": "Có lỗi xảy ra"})

            ket_qua = user_model.reset_mat_khau(email, mat_khau_moi)
            return JsonResponse({
                "success": ket_qua.get("success", False),
                "message": ket_qua.get("message", "Có lỗi xảy ra")
            })

        except Exception as ex:
            print("Lỗi khi reset mật khẩu:", ex)
            return JsonResponse({"success": False, "message": f"Có lỗi xảy ra: {str(ex)}"})

    return render(request, "QuanTri/reset-mat-khau.html", {"ds_nguoi_dung": ds_nguoi_dung})

@login_required_custom
def dang_xuat(request):
    request.session.flush()
    return redirect("admin:dang-nhap")
