import traceback

from django.shortcuts import redirect, render
from Admin.Models.M_nguoi_dung import M_nguoi_dung
from Admin.utils import login_required_custom
# Create your views here.
from django.http import JsonResponse
import os
from django.conf import settings
from datetime import datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.csrf import csrf_protect
from Admin.utils import role_required

@login_required_custom
def danh_sach_nguoi_dung(request):
    m = M_nguoi_dung()
    ds = m.dsNguoiDung()

    ds_phan_quyen = m.dsPhanQuyen()
    
    return render(request, 'QuanTri/nguoi-dung/danh-sach-nguoi-dung.html', {"ds": ds, "ds_phan_quyen": ds_phan_quyen})

@login_required_custom
def them_nguoi_dung(request):
    if request.method == "POST":
        try:
            m = M_nguoi_dung()

            hoTen = request.POST.get("HoTen")
            email = request.POST.get("Email")

            # ✅ PASSWORD MẶC ĐỊNH
            password = "123@abc"

            trangThai = True
            nguoiDung = request.session.get("HoTen", "Hệ thống")

            # ===== UPLOAD ẢNH =====
            hinh_anh_file = request.FILES.get("HinhAnh")
            hinh_anh_path = None

            if hinh_anh_file:
                folder = os.path.join(settings.BASE_DIR, "static", "hinhanh", "nguoidung")
                os.makedirs(folder, exist_ok=True)

                ext = os.path.splitext(hinh_anh_file.name)[1]

                safe_name = "".join(
                    c for c in hoTen if c.isalnum() or c in ("-", "_")
                ).strip() or "user"

                file_name = f"{safe_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"

                file_path = os.path.join(folder, file_name)

                with open(file_path, "wb+") as dest:
                    for chunk in hinh_anh_file.chunks():
                        dest.write(chunk)

                hinh_anh_path = f"hinhanh/nguoidung/{file_name}"

            # ===== GỌI MODEL =====
            kq = m.themNguoiDung(
                hoTen=hoTen,
                email=email,
                trangThai=trangThai,
                nguoiTao=nguoiDung,
                nguoiCapNhat=nguoiDung,
                hinhAnh=hinh_anh_path,
                password=password
            )

            # ===== RESPONSE =====
            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": f"Thêm người dùng thành công: {hoTen} (mk mặc định: 123@abc)"
                })

            elif kq == -3:
                return JsonResponse({
                    "success": False,
                    "message": "Email đã tồn tại"
                })

            elif kq == -6:
                return JsonResponse({
                    "success": False,
                    "message": "Họ tên không được để trống"
                })

            return JsonResponse({
                "success": False,
                "message": "Không thể thêm người dùng"
            })

        except Exception as ex:
            tb = traceback.format_exc()
            print("Lỗi:", tb)

            return JsonResponse({
                "success": False,
                "message": "Lỗi hệ thống",
                "error": str(ex)
            }, status=500)

    return render(request, "QuanTri/nguoi-dung/them-nguoi-dung.html")

@login_required_custom
def thong_tin_nguoi_dung(request, id):
    try:
        m = M_nguoi_dung()
        nd = m.thongTinNguoiDung(id)

        if not nd:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy người dùng"
            })

        data = {
            "id": nd["Id"],
            "hoTen": nd["HoTen"],
            "email": nd["Email"],
            "trangThai": nd["TrangThai"] == 1,

            "ngayTao": nd["NgayTao"].strftime("%d/%m/%Y %H:%M") if nd["NgayTao"] else None,
            "nguoiTao": str(nd["NguoiTao"]) if nd["NguoiTao"] else "",

            "ngayCapNhat": nd["NgayCapNhat"].strftime("%d/%m/%Y %H:%M") if nd["NgayCapNhat"] else None,
            "nguoiCapNhat": str(nd["NguoiCapNhat"]) if nd["NguoiCapNhat"] else "",

            "hinhAnh": str(nd["HinhAnh"]) if nd["HinhAnh"] else "",
            "vaiTro": nd["VaiTro"],
        }

        return JsonResponse({
            "success": True,
            "dulieu": data,
        })

    except Exception as ex:
        print("Lỗi khi lấy thông tin người dùng:", str(ex))

        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })
    
@login_required_custom
@csrf_exempt
def xoa_nguoi_dung(request, id):
    if request.method == "POST":
        try:
            m = M_nguoi_dung()
            kq = m.xoaNguoiDung(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa người dùng thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa người dùng!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
        
@login_required_custom
@csrf_exempt
def cap_nhat_nguoi_dung(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            hoTen = request.POST.get("HoTen")
            email = request.POST.get("Email")
            vaiTro = request.POST.get("VaiTro")
            tenQuyen = request.POST.get("TenQuyen")
            trangThai = request.POST.get("TrangThai") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            hinh_anh_file = request.FILES.get("HinhAnh")

            # ===== XỬ LÝ ẢNH =====
            if hinh_anh_file:
                folder = os.path.join(settings.BASE_DIR, "static", "hinhanh", "nguoidung")
                os.makedirs(folder, exist_ok=True)

                ext = os.path.splitext(hinh_anh_file.name)[1]

                safe_name = "".join(
                    c for c in hoTen if c.isalnum() or c in ("-", "_")
                ).strip() or "user"

                file_name = f"{safe_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                file_path = os.path.join(folder, file_name)

                with open(file_path, "wb+") as dest:
                    for chunk in hinh_anh_file.chunks():
                        dest.write(chunk)

                hinh_anh_path = f"hinhanh/nguoidung/{file_name}"
            else:
                # ✅ GIỮ ẢNH CŨ
                hinh_anh_path = request.POST.get("HinhAnhCu")

            # ===== GỌI MODEL =====
            m = M_nguoi_dung()
            kq = m.capNhatNguoiDung(
                id=id,
                hoTenMoi=hoTen,
                emailMoi=email,
                tenQuyenMoi=tenQuyen,
                trangThaiMoi=trangThai,
                nguoiCapNhat=nguoiCapNhat,
                hinhAnh=hinh_anh_path,
                vaiTro=vaiTro,
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": "Cập nhật người dùng thành công!"
                })

            return JsonResponse({
                "success": False,
                "message": "Không thể cập nhật người dùng!"
            })

        except Exception as ex:
            return JsonResponse({
                "success": False,
                "message": str(ex)
            })

    return JsonResponse({
        "success": False,
        "message": "Phương thức không hợp lệ!"
    })

def dang_nhap(request):
    errors = {}
    email = ""

    if request.method == "POST":
        email = request.POST.get("Email", "").strip()
        mat_khau = request.POST.get("Password", "").strip()

        if not email:
            errors["email"] = "Vui lòng nhập email."
        if not mat_khau:
            errors["password"] = "Vui lòng nhập mật khẩu."

        if not errors:
            mnd = M_nguoi_dung()
            result = mnd.dang_nhap(email, mat_khau)

            if result["success"]:
                data = result["data"]

                # ================= USER SESSION =================
                request.session.flush()

                request.session["user_id"] = data.get("Id")
                request.session["HoTen"] = data.get("HoTen")
                request.session["Email"] = data.get("Email")
                request.session["VaiTro"] = data.get("VaiTro")
                request.session["TenQuyen"] = data.get("TenQuyen", "")

                # ================= NHÂN SỰ =================
                nhan_su = mnd.layNhanSuTheoEmail(email)

                if nhan_su:
                    request.session["NhanSuId"] = nhan_su.get("NhanSuId")
                    request.session["MaSoNhanSu"] = nhan_su.get("MaSoNhanSu")
                    request.session["HoTenNhanSu"] = nhan_su.get("HoTenNhanSu")
                    request.session["DienThoai"] = nhan_su.get("DienThoai")
                    request.session["ChucVu"] = nhan_su.get("ChucVu")
                    request.session["MaSoPhongBan"] = nhan_su.get("MaSoPhongBan")
                    request.session["HinhAnhNhanSu"] = nhan_su.get("HinhAnhNhanSu")
                    request.session["VaiTroNhanSu"] = nhan_su.get("VaiTroNhanSu")
                    request.session["is_nhan_su"] = True
                else:
                    request.session["is_nhan_su"] = False

                request.session.modified = True
                request.session.save()

                print("SESSION LOGIN:", dict(request.session))

                # ================= REDIRECT =================
                next_url = request.session.pop("next_url", None)
                if next_url:
                    return redirect(next_url)

                vai_tro = (data.get("VaiTro") or "").strip().lower()

                if vai_tro == "admin":
                    return redirect("admin:index")

                return redirect("trang-chu:trang-chu")

            else:
                if "email" in result["message"].lower():
                    errors["email"] = result["message"]
                else:
                    errors["password"] = result["message"]

    return render(request, "QuanTri/dang-nhap.html", {
        "email": email,
        "errors": errors
    })

@login_required_custom
@csrf_exempt
def khoa_nguoi_dung(request, id):
    if request.method == "POST":
        try:
            m = M_nguoi_dung()
            kq = m.khoaNguoiDung(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Khoá người dùng thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể khoá người dùng!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
        
@login_required_custom
@csrf_exempt
def mo_khoa_nguoi_dung(request, id):
    if request.method == "POST":
        try:
            m = M_nguoi_dung()
            kq = m.moKhoaNguoiDung(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Mở khóa người dùng thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể mở khóa người dùng!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
        
@login_required_custom
# @role_required(["admin"])  # chỉ admin được phân quyền
def phan_quyen(request):

    m = M_nguoi_dung()

    # ===== GET: load danh sách =====
    if request.method == "GET":
        ds = m.dsNguoiDung()

        return render(request, "QuanTri/nguoi-dung/phan-quyen.html", {
            "ds_nguoi_dung": ds
        })

    # ===== POST: cập nhật =====
    if request.method == "POST":
        try:
            email = request.POST.get("Email")
            vai_tro = request.POST.get("VaiTro")

            kq = m.capNhatVaiTro(email, vai_tro)

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": f"Cập nhật vai trò thành công ({vai_tro})"
                })

            elif kq == 0:
                return JsonResponse({
                    "success": False,
                    "message": "Không tìm thấy người dùng"
                })

            elif kq == -2:
                return JsonResponse({
                    "success": False,
                    "message": "Vai trò không hợp lệ"
                })

            return JsonResponse({
                "success": False,
                "message": "Cập nhật thất bại"
            })

        except Exception as ex:
            return JsonResponse({
                "success": False,
                "message": str(ex)
            })

@login_required_custom
def danh_sach_phan_quyen(request):
    m = M_nguoi_dung()
    ds = m.dsPhanQuyen()
    return render(request, 'QuanTri/nguoi-dung/danh-sach-phan-quyen.html', {"ds": ds})

@login_required_custom
def them_phan_quyen(request):
    if request.method == "POST":
        try:
            m = M_nguoi_dung()

            tenQuyen = request.POST.get("TenQuyen", "").strip()

            trangThai = True
            nguoiDung = request.session.get("HoTen", "Hệ thống")

            kq = m.themPhanQuyen(
                tenQuyen=tenQuyen,
                trangThai=trangThai,
                nguoiTao=nguoiDung,
                nguoiCapNhat=nguoiDung
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": f"Thêm phân quyền thành công: {tenQuyen}"
                })

            elif kq == -3:
                return JsonResponse({
                    "success": False,
                    "message": "Tên quyền đã tồn tại"
                })

            elif kq == -6:
                return JsonResponse({
                    "success": False,
                    "message": "Tên quyền không được để trống"
                })

            return JsonResponse({
                "success": False,
                "message": "Không thể thêm phân quyền"
            })

        except Exception as ex:
            tb = traceback.format_exc()
            print("Lỗi:", tb)

            return JsonResponse({
                "success": False,
                "message": "Lỗi hệ thống",
                "error": str(ex)
            }, status=500)

    return render(request, "QuanTri/nguoi-dung/them-phan-quyen.html")

@login_required_custom
def thong_tin_phan_quyen(request, id):
    try:
        m = M_nguoi_dung()
        nd = m.thongTinPhanQuyen(id)

        if not nd:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy phân quyền"
            })

        data = {
            "id": nd["Id"],
            "tenQuyen": nd["TenQuyen"],
            "trangThai": nd["TrangThai"] == 1,

            "ngayTao": nd["NgayTao"].strftime("%d/%m/%Y %H:%M") if nd["NgayTao"] else None,
            "nguoiTao": str(nd["NguoiTao"]) if nd["NguoiTao"] else "",

            "ngayCapNhat": nd["NgayCapNhat"].strftime("%d/%m/%Y %H:%M") if nd["NgayCapNhat"] else None,
            "nguoiCapNhat": str(nd["NguoiCapNhat"]) if nd["NguoiCapNhat"] else "",
        }

        return JsonResponse({
            "success": True,
            "dulieu": data,
        })

    except Exception as ex:
        print("Lỗi khi lấy thông tin phân quyền:", str(ex))

        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })
    
@login_required_custom
@csrf_exempt
def xoa_phan_quyen(request, id):
    if request.method == "POST":
        try:
            m = M_nguoi_dung()
            kq = m.xoaPhanQuyen(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa phân quyền thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa phân quyền!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
        
@login_required_custom
@csrf_exempt
def cap_nhat_phan_quyen(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            tenQuyen = request.POST.get("TenQuyen")
            
            trangThai = request.POST.get("TrangThai") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            m = M_nguoi_dung()
            kq = m.capNhatPhanQuyen(
                id=id,
                tenQuyenMoi=tenQuyen,
                trangThaiMoi=trangThai,
                nguoiCapNhat=nguoiCapNhat,
           
            )

            if kq > 0:
                return JsonResponse({"success": True, "message": "Cập nhật phân quyền thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể cập nhật phân quyền!"})

        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

    return JsonResponse({"success": False, "message": "Phương thức không hợp lệ!"})