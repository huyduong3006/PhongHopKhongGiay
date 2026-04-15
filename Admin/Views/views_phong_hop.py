from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
import os
from django.conf import settings
from Admin.Models.M_phong_hop import M_phong_hop
import re, traceback
from django.contrib import messages
from Admin.utils import login_required_custom

@login_required_custom
def danh_sach_phong_hop(request):
    m = M_phong_hop()
    ds = m.dsPhongHop()
    return render(request, 'QuanTri/phong-hop/danh-sach-phong-hop.html', {"ds": ds})

@login_required_custom
def them_phong_hop(request):
    nguoiDung = request.session.get("HoTen", "Hệ thống")
    if request.method == "POST":
        try:
            tenPhongHop = request.POST.get("TenPhongHop", "").strip()
            trangThai = True

            if not tenPhongHop:
                return JsonResponse({
                    "success": False,
                    "message": "Tên phòng họp không được để trống.",
                    "error": None
                })

            m = M_phong_hop()
            kq = m.themPhongHop(
                tenPhongHop=tenPhongHop,
                trangThai=trangThai,
                nguoiTao=nguoiDung,
                nguoiCapNhat=nguoiDung
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": "Thêm phòng họp thành công!"
                })
            else:
                if kq == -2:
                    return JsonResponse({
                        "success": False,
                        "message": "Tên phòng họp đã tồn tại.",
                        "error_code": -2
                    })

                return JsonResponse({
                    "success": False,
                    "message": "Không thể thêm phòng họp. Vui lòng thử lại!",
                    "error": None
                })

        except Exception as ex:
            tb = traceback.format_exc()
            print("Lỗi khi xử lý thêm phòng họp:\n", tb)

            return JsonResponse({
                "success": False,
                "message": "Đã xảy ra lỗi trong quá trình xử lý.",
                "error": str(ex),
                "traceback": tb
            }, status=500)

    return render(request, "QuanTri/phong-hop/them-phong-hop.html")

@login_required_custom
def thong_tin_phong_hop(request, id):
    try:
        m = M_phong_hop()
        ph = m.thongTinPhongHop(id)

        if not ph:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy phòng họp"
            })

        data = {
            "id": ph["Id"],
            "tenPhongHop": ph["TenPhongHop"],
            "trangThai": ph["TrangThai"] == 1,
            "ngayTao": ph["NgayTao"],
            "nguoiTao": ph["NguoiTao"],
            "ngayCapNhat": ph["NgayCapNhat"],
            "nguoiCapNhat": ph["NguoiCapNhat"],
        }

        return JsonResponse({
            "success": True,
            "dulieu": data
        })

    except Exception as ex:
        print("Lỗi khi lấy thông tin phòng họp:", str(ex))
        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })
    
@login_required_custom
@csrf_exempt
def xoa_phong_hop(request, id):
    if request.method == "POST":
        try:
            m = M_phong_hop()
            kq = m.xoaPhongHop(id)

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": "Xóa phòng họp thành công!"
                })
            else:
                return JsonResponse({
                    "success": False,
                    "message": "Không thể xóa phòng họp!"
                })

        except Exception as ex:
            return JsonResponse({
                "success": False,
                "message": str(ex)
            })

@login_required_custom
@csrf_exempt
def cap_nhat_phong_hop(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            tenPhongHop = request.POST.get("TenPhongHop")
            trangThai = request.POST.get("TrangThai") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            if not tenPhongHop:
                return JsonResponse({
                    "success": False,
                    "message": "Tên phòng họp không được để trống!"
                })

            m = M_phong_hop()
            kq = m.capNhatPhongHop(
                id=id,
                tenPhongHopMoi=tenPhongHop,
                trangThaiMoi=trangThai,
                nguoiCapNhat=nguoiCapNhat
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": "Cập nhật phòng họp thành công!"
                })
            else:
                return JsonResponse({
                    "success": False,
                    "message": "Không thể cập nhật phòng họp!"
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
