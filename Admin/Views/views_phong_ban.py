from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from Admin.Models.M_phong_ban import M_phong_ban
from Admin.utils import login_required_custom

# Create your views here.
@login_required_custom
def danh_sach_phong_ban(request):
    m = M_phong_ban()
    ds = m.dsPhongBan()
    print(ds)
    return render(request, 'QuanTri/phong-ban/danh-sach-phong-ban.html', {"ds": ds})

@login_required_custom
def them_phong_ban(request):
    if request.method == "POST":
        tenPhongBan = request.POST.get("TenPhongBan", "")
        maSoPhongBan = request.POST.get("MaSoPhongBan", "")
        nguoiDung = request.session.get("HoTen", "Hệ thống")  

        tt = True

        m = M_phong_ban()
        kq = m.themPhongBan(tenPhongBan, maSoPhongBan, trangThai=tt, nguoiTao=nguoiDung, nguoiCapNhat=nguoiDung)

        if kq > 0:
            return JsonResponse({
                "success": True,
                "message": "Thêm phòng ban thành công!"
            })
        else:
            return JsonResponse({
                "success": False,
                "message": "Không thể thêm phòng ban. Vui lòng thử lại!"
            })

    return render(request, "QuanTri/phong-ban/them-phong-ban.html")

@login_required_custom
@csrf_exempt
def xoa_phong_ban(request, id):
    if request.method == "POST":
        try:
            m = M_phong_ban()
            kq = m.xoaPhongBan(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa phòng ban thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa phòng ban!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

@login_required_custom
@csrf_exempt
def cap_nhat_phong_ban(request):
    if request.method == "POST":
        id = request.POST.get("id")
        maso = request.POST.get("maSo")
        ten = request.POST.get("tenLoai")
        trangThai = request.POST.get("trangThai") == "true"
        nguoiCapNhat = request.session.get("HoTen", "Hệ thống")  
        try:
            m = M_phong_ban()
            kq = m.capNhatPhongBan(id, maso, ten, trangThai, nguoiCapNhat=nguoiCapNhat)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Cập nhật thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể cập nhật phòng ban!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})
