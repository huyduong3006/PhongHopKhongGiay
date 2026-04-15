from xml.parsers.expat import model

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
import os
from django.conf import settings
from Admin.Models.M_nhan_su import M_nhan_su 
from Admin.Models.M_phong_ban import M_phong_ban
import unicodedata
import re, traceback
from django.contrib import messages
from Admin.utils import login_required_custom

@login_required_custom
def danh_sach_nhan_su(request):
    m = M_nhan_su()
    ds = m.dsNhanSu()
    return render(request, 'QuanTri/nhan-su/danh-sach-nhan-su.html', {"ds": ds})

@login_required_custom
def them_nhan_su(request):
    # Lấy danh sách phòng ban từ model
    m_phong_ban = M_phong_ban()
    ds_phong_ban = m_phong_ban.dsPhongBan()

    if request.method == "POST":
        try:
            m = M_nhan_su()

            # AUTO MSS (sửa chỗ này)
            maSoNhanSu = m.layMaSoNhanSuMoi()

            hoTen = request.POST.get("HoTen")
            email = request.POST.get("Email")
            dienThoai = request.POST.get("DienThoai")
            chucVu = request.POST.get("ChucVu")
            maSoPhongBan = request.POST.get("MaSoPhongBan")
            tt = True
            nguoiDung = request.session.get("HoTen", "Hệ thống")  

            hinh_anh_file = request.FILES.get("HinhAnh")
            hinh_anh_path = None

            # giữ nguyên logic upload
            if hinh_anh_file:
                folder = os.path.join(settings.BASE_DIR, "static", "hinhanh", "nhansu")
                os.makedirs(folder, exist_ok=True)

                ext = os.path.splitext(hinh_anh_file.name)[1]

                safe_maSo = "".join(
                    c for c in maSoNhanSu 
                    if c.isalnum() or c in ("-", "_")
                ).strip() or "ns"

                file_name = f"{safe_maSo}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"

                file_path = os.path.join(folder, file_name)

                with open(file_path, "wb+") as dest:
                    for chunk in hinh_anh_file.chunks():
                        dest.write(chunk)

                hinh_anh_path = f"hinhanh/nhansu/{file_name}"

            kq = m.themNhanSu(
                maSoNhanSu,
                hoTen,
                email,
                dienThoai,
                chucVu,
                maSoPhongBan,
                trangThai=tt,
                hinhAnh=hinh_anh_path,
                nguoiTao=nguoiDung,
                nguoiCapNhat=nguoiDung
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": f"Thêm nhân sự thành công! MSS: {maSoNhanSu}"
                })

            else:
                if kq == -2:
                    return JsonResponse({
                        "success": False,
                        "message": "Mã số nhân sự đã tồn tại.",
                        "error_code": -2
                    })

                if kq == -3:
                    return JsonResponse({
                        "success": False, 
                        "message": "Email đã tồn tại.", 
                        "error_code": -3
                    })

                return JsonResponse({
                    "success": False,
                    "message": "Không thể thêm nhân sự. Vui lòng thử lại!",
                    "error": None
                })

        except Exception as ex:

            tb = traceback.format_exc()

            print("Lỗi khi xử lý thêm nhân sự:\n", tb)

            return JsonResponse({
                "success": False,
                "message": "Đã xảy ra lỗi trong quá trình xử lý.",
                "error": str(ex),
                "traceback": tb
            }, status=500)

    return render(request, "QuanTri/nhan-su/them-nhan-su.html", {
        "ds_phong_ban": ds_phong_ban,
    })

@login_required_custom
def thong_tin_nhan_su(request, id):
    try:
        m = M_nhan_su()
        ns = m.thongTinNhanSu(id)

        M_pb = M_phong_ban()
        dsPhongBan_raw = M_pb.dsPhongBan()

        # convert Row -> dict
        dsPhongBan = []

        if dsPhongBan_raw:
            for pb in dsPhongBan_raw:
                dsPhongBan.append({
                    "MaSoPhongBan": pb[1],
                    "TenPhongBan": pb[2],
                })

        if not ns:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy nhân sự"
            })

        data = {
            "id": ns["Id"],
            "maSoNhanSu": ns["MaSoNhanSu"],
            "hoTen": ns["HoTen"],
            "email": ns["Email"],
            "dienThoai": ns["DienThoai"],
            "chucVu": ns["ChucVu"],
            "trangThai": ns["TrangThai"] == 1,

            "ngayTao": ns["NgayTao"].strftime("%d/%m/%Y %H:%M") if ns["NgayTao"] else None,
            "nguoiTao": str(ns["NguoiTao"]) if ns["NguoiTao"] else "",

            "ngayCapNhat": ns["NgayCapNhat"].strftime("%d/%m/%Y %H:%M") if ns["NgayCapNhat"] else None,
            "nguoiCapNhat": str(ns["NguoiCapNhat"]) if ns["NguoiCapNhat"] else "",

            "maSoPhongBan": str(ns["MaSoPhongBan"]).strip() if ns["MaSoPhongBan"] else "",
            "tenPhongBan": str(ns["TenPhongBan"]) if ns["TenPhongBan"] else "",


            "hinhAnh": str(ns["HinhAnh"]) if ns["HinhAnh"] else "",
            "vaiTro": ns["VaiTro"],
        }

        return JsonResponse({
            "success": True,
            "dulieu": data,
            "dsPhongBan": dsPhongBan   # dùng bản đã convert
        })

    except Exception as ex:
        print("Lỗi khi lấy thông tin nhân sự:", str(ex))

        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })

@login_required_custom
@csrf_exempt
def profile_nhan_su(request):
    try:
        nhan_su_id = request.session.get("NhanSuId")

        if not nhan_su_id:
            return JsonResponse({
                "success": False,
                "message": "Tài khoản chưa liên kết nhân sự"
            })

        m = M_nhan_su()
        ns = m.thongTinNhanSu(nhan_su_id)

        if not ns:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy nhân sự"
            })

        data = {
            "id": ns["Id"],
            "maSoNhanSu": ns["MaSoNhanSu"],
            "hoTen": ns["HoTen"],
            "email": ns["Email"],
            "dienThoai": ns["DienThoai"],
            "chucVu": ns["ChucVu"],
            "trangThai": ns["TrangThai"] == 1,
            "maSoPhongBan": str(ns["MaSoPhongBan"]).strip() if ns["MaSoPhongBan"] else "",
            "tenPhongBan": str(ns.get("TenPhongBan", "")),
            "hinhAnh": str(ns.get("HinhAnh", "")),
            "vaiTro": ns.get("VaiTro", ""),
        }

        print("Thông tin profile nhân sự:", data)

        return render(request, "QuanTri/nhan-su/profile.html", {
            "thong_tin_ca_nhan": data,
            "is_edit_mode": True,
        })

    except Exception as ex:
        print("Lỗi khi lấy thông tin profile nhân sự:", str(ex))

        return JsonResponse({
            "success": False,
            "message": "Có lỗi xảy ra"
        })
    
@login_required_custom
@csrf_exempt
def xoa_nhan_su(request, id):
    if request.method == "POST":
        try:
            m = M_nhan_su()
            kq = m.xoaNhanSu(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa nhân sự thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa nhân sự!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

@login_required_custom
@csrf_exempt
def cap_nhat_nhan_su(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            maSo = request.POST.get("MaSoNhanSu")
            hoTen = request.POST.get("HoTen")
            email = request.POST.get("Email")
            dienThoai = request.POST.get("DienThoai")
            chucVu = request.POST.get("ChucVu")
            vaiTro = request.POST.get("VaiTro")
            maSoPhongBan = request.POST.get("MaSoPhongBan")
            trangThai = request.POST.get("TrangThai") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            # Xử lý hình ảnh
            hinh_anh_file = request.FILES.get("HinhAnh")
            hinhAnh_path = None

            if hinh_anh_file:
                folder = os.path.join(settings.BASE_DIR, "static", "hinhanh", "nhansu")
                os.makedirs(folder, exist_ok=True)

                ext = os.path.splitext(hinh_anh_file.name)[1]
                file_name = f"{maSo}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                file_path = os.path.join(folder, file_name)

                with open(file_path, "wb+") as dest:
                    for chunk in hinh_anh_file.chunks():
                        dest.write(chunk)

                hinhAnh_path = f"hinhanh/nhansu/{file_name}"
            else:
                hinhAnh_path = request.POST.get("HinhAnhCu") or ""

            # Gọi model cập nhật nhân sự
            m = M_nhan_su()
            kq = m.capNhatNhanSu(
                id=id,
                maSoMoi=maSo,
                hoTenMoi=hoTen,
                chucVuMoi=chucVu,
                emailMoi=email,
                trangThaiMoi=trangThai,
                nguoiCapNhat=nguoiCapNhat,
                hinhAnh=hinhAnh_path,
                vaiTro=vaiTro,
                dienThoai=dienThoai,
                maSoPhongBan=maSoPhongBan
            )

            if kq > 0:
                return JsonResponse({"success": True, "message": "Cập nhật nhân sự thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể cập nhật nhân sự!"})

        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

    return JsonResponse({"success": False, "message": "Phương thức không hợp lệ!"})

