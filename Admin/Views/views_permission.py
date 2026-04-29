import traceback

from django.shortcuts import redirect, render
from Admin.Models.M_permission import M_permission
from Admin.utils import login_required_custom
# Create your views here.
from django.http import JsonResponse
import os
from django.conf import settings
from datetime import datetime
from django.views.decorators.csrf import csrf_exempt

@login_required_custom
def danh_sach_permission(request):
    m = M_permission()
    ds = m.dsPermission()
    return render(request, 'QuanTri/permission/danh-sach-permission.html', {"ds": ds})

@login_required_custom
def them_permission(request):
    if request.method == "POST":
        try:
            m = M_permission()

            name = request.POST.get("Name", "").strip()

            trangThai = True
            nguoiDung = request.session.get("HoTen", "Hệ thống")

            kq = m.themPermission(
                name=name,
                trangThai=trangThai,
                nguoiTao=nguoiDung,
                nguoiCapNhat=nguoiDung
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": f"Thêm permission thành công: {name}"
                })

            elif kq == -3:
                return JsonResponse({
                    "success": False,
                    "message": "permission đã tồn tại"
                })

            elif kq == -6:
                return JsonResponse({
                    "success": False,
                    "message": "permission không được để trống"
                })

            return JsonResponse({
                "success": False,
                "message": "Không thể thêm permission"
            })

        except Exception as ex:
            tb = traceback.format_exc()
            print("Lỗi:", tb)

            return JsonResponse({
                "success": False,
                "message": "Lỗi hệ thống",
                "error": str(ex)
            }, status=500)

    return render(request, "QuanTri/permission/them-permission.html")

@login_required_custom
def thong_tin_permission(request, id):
    try:
        m = M_permission()
        nd = m.thongTinPermission(id)

        if not nd:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy permission"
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
        print("Lỗi khi lấy thông tin permission:", str(ex))

        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })
    
@login_required_custom
@csrf_exempt
def xoa_permission(request, id):
    if request.method == "POST":
        try:
            m = M_permission()
            kq = m.xoaPermission(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa permission thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa permission!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
        
@login_required_custom
@csrf_exempt
def cap_nhat_permission(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            name = request.POST.get("Name")
            
            trangThai = request.POST.get("TrangThai") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            m = M_permission()
            kq = m.capNhatPermission(
                id=id,
                nameMoi=name,
                trangThaiMoi=trangThai,
                nguoiCapNhat=nguoiCapNhat,
           
            )

            if kq > 0:
                return JsonResponse({"success": True, "message": "Cập nhật permission thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể cập nhật permission!"})

        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

    return JsonResponse({"success": False, "message": "Phương thức không hợp lệ!"})
