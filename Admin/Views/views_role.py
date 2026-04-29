import traceback

from django.shortcuts import redirect, render
from Admin.Models.M_role import M_role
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
def danh_sach_role(request):
    m = M_role()
    ds = m.dsRole()
    return render(request, 'QuanTri/role/danh-sach-role.html', {"ds": ds})

@login_required_custom
def them_role(request):
    if request.method == "POST":
        try:
            m = M_role()

            name = request.POST.get("Name", "").strip()

            trangThai = True
            nguoiDung = request.session.get("HoTen", "Hệ thống")

            kq = m.themRole(
                name=name,
                trangThai=trangThai,
                nguoiTao=nguoiDung,
                nguoiCapNhat=nguoiDung
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": f"Thêm role thành công: {name}"
                })

            elif kq == -3:
                return JsonResponse({
                    "success": False,
                    "message": "Role đã tồn tại"
                })

            elif kq == -6:
                return JsonResponse({
                    "success": False,
                    "message": "Role không được để trống"
                })

            return JsonResponse({
                "success": False,
                "message": "Không thể thêm role"
            })

        except Exception as ex:
            tb = traceback.format_exc()
            print("Lỗi:", tb)

            return JsonResponse({
                "success": False,
                "message": "Lỗi hệ thống",
                "error": str(ex)
            }, status=500)

    return render(request, "QuanTri/role/them-role.html")

@login_required_custom
def thong_tin_role(request, id):
    try:
        m = M_role()
        nd = m.thongTinRole(id)

        if not nd:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy role"
            })

        data = {
            "id": nd["Id"],
            "name": nd["Name"],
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
        print("Lỗi khi lấy thông tin role:", str(ex))

        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })
    
@login_required_custom
@csrf_exempt
def xoa_role(request, id):
    if request.method == "POST":
        try:
            m = M_role()
            kq = m.xoaRole(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa role thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa role!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
        
@login_required_custom
@csrf_exempt
def cap_nhat_role(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            name = request.POST.get("Name")
            
            trangThai = request.POST.get("TrangThai") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            m = M_role()
            kq = m.capNhatRole(
                id=id,
                nameMoi=name,
                trangThaiMoi=trangThai,
                nguoiCapNhat=nguoiCapNhat,
           
            )

            if kq > 0:
                return JsonResponse({"success": True, "message": "Cập nhật role thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể cập nhật role!"})

        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

    return JsonResponse({"success": False, "message": "Phương thức không hợp lệ!"})
