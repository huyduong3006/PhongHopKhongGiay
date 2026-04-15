from django.shortcuts import render
from django.http import JsonResponse
from LichHop.M_lich_hop import M_lich_hop as M
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from Admin.utils import login_required_custom
from Admin.Models.M_phong_ban import M_phong_ban
from Admin.Models.M_nhan_su import M_nhan_su
from Admin.Models.M_phong_hop import M_phong_hop
from django.core.paginator import Paginator
from django.http import JsonResponse
import json, traceback, os, html, uuid
from datetime import datetime
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage

@login_required_custom
def tao_lich_hop(request):
    m_pb = M_phong_ban()
    m_ns = M_nhan_su()
    m_ph = M_phong_hop()

    # ===== LOAD DỮ LIỆU =====
    ds_phong_ban = m_pb.dsPhongBan()
    ds_nhan_su = m_ns.dsNhanSu()
    ds_phong_hop = m_ph.dsPhongHop()

    ds_chu_tri = m_ns.dsChuTriHopLe()

    ds_truong_phong = []
    ds_lanh_dao = []

    for ct in ds_chu_tri:
        if ct.Nhom == "TRUONG_PHONG":
            ds_truong_phong.append(ct)
        else:
            ds_lanh_dao.append(ct)

    NguoiTao = request.session.get("HoTen")

    # ==================================================
    # POST
    # ==================================================
    if request.method == "POST":
        try:
            # ===== CƠ BẢN =====
            TieuDe = request.POST.get("TieuDe")
            NoiDung = request.POST.get("NoiDung")
            ChuTriCuocHop = request.POST.get("ChuTriCuocHop")
            KhachMoiThamDu = request.POST.get("KhachMoiThamDu", "")
            PhongHop = request.POST.get("PhongHop")

            is_important = request.POST.get("is_important") == "1"
            TrangThaiGui = request.POST.get("TrangThaiGui") == "1"
            TrangThaiDuyet = 0

            # ===== VALIDATE =====
            if not ChuTriCuocHop:
                messages.error(request, "Vui lòng chọn chủ trì cuộc họp.")
                return redirect(request.path)

            # ===== PHÒNG BAN → TRƯỞNG PHÒNG =====
            ds_ma_phong_ban = request.POST.getlist("PhongBanThamDu")
            PhongBanThamDu = []

            if ds_ma_phong_ban:
                ds_truong_phong_pb = m_ns.dsTruongPhongTheoPhongBan(tuple(ds_ma_phong_ban))
                PhongBanThamDu = [row[0] for row in ds_truong_phong_pb]  # email

            # ===== NHÂN SỰ =====
            NhanSuThamDu = request.POST.getlist("NhanSu")

            # ===== NGÀY GIỜ =====
            ngay_hop_str = request.POST.get("NgayHop", "").strip()
            gio_bat_dau_str = request.POST.get("GioBatDau", "").strip()
            gio_ket_thuc_str = request.POST.get("GioKetThuc", "").strip()

            if not ngay_hop_str or not gio_bat_dau_str or not gio_ket_thuc_str:
                messages.error(request, "Ngày và giờ họp không được để trống.")
                return redirect(request.path)

            try:
                NgayHop = datetime.strptime(ngay_hop_str, "%d %B, %Y").date()
                GioBatDau = datetime.strptime(gio_bat_dau_str, "%H:%M").time()
                GioKetThuc = datetime.strptime(gio_ket_thuc_str, "%H:%M").time()
            except ValueError:
                messages.error(request, "Định dạng ngày hoặc giờ không hợp lệ.")
                return redirect(request.path)

            if datetime.combine(NgayHop, GioKetThuc) <= datetime.combine(NgayHop, GioBatDau):
                messages.error(request, "Giờ kết thúc phải lớn hơn giờ bắt đầu.")
                return redirect(request.path)

            # ===== FILE PDF =====
            DuongDan = ""
            uploaded_file = request.FILES.get("DuongDan")

            if uploaded_file:
                if uploaded_file.content_type != "application/pdf":
                    messages.error(request, "Chỉ chấp nhận file PDF.")
                    return redirect(request.path)

                filename = uploaded_file.name
                save_path = os.path.join(settings.MEDIA_ROOT, "lich_hop", filename)
                os.makedirs(os.path.dirname(save_path), exist_ok=True)

                with open(save_path, "wb+") as f:
                    for chunk in uploaded_file.chunks():
                        f.write(chunk)

                DuongDan = f"lich_hop/{filename}"

            # ==================================================
            # GỘP DANH SÁCH THAM DỰ
            # ==================================================
            tap_tham_du = set()

            # Trưởng phòng theo phòng ban
            tap_tham_du.update(PhongBanThamDu)

            # Nhân sự chọn riêng
            tap_tham_du.update(NhanSuThamDu)

            # Chủ trì luôn có mặt
            tap_tham_du.add(ChuTriCuocHop)

            if ChuTriCuocHop not in NhanSuThamDu:
                NhanSuThamDu.append(ChuTriCuocHop)

            # Khách mời
            if KhachMoiThamDu:
                ds_khach = [k.strip() for k in KhachMoiThamDu.split(",") if k.strip()]
                tap_tham_du.update(ds_khach)

            SoLuongThamDu = len(tap_tham_du)

            # ===== LƯU DB =====
            m = M()
            kq = m.taoLichHop(
                TieuDe=TieuDe,
                NoiDung=NoiDung,
                PhongBanThamDu=PhongBanThamDu,
                NhanSuThamDu=NhanSuThamDu,
                KhachMoiThamDu=KhachMoiThamDu,
                ChuTriCuocHop=ChuTriCuocHop,
                NguoiTao=NguoiTao,
                SoLuongThamDu=SoLuongThamDu,
                is_important=is_important,
                NgayHop=NgayHop,
                GioBatDau=GioBatDau,
                GioKetThuc=GioKetThuc,
                PhongHop=PhongHop,
                DuongDan=DuongDan,
                TrangThaiGui=TrangThaiGui,
                TrangThaiDuyet=TrangThaiDuyet
            )

            if kq:
                messages.success(request, "Tạo lịch họp thành công.")
            else:
                messages.error(request, "Tạo lịch họp thất bại.")

            return redirect(request.path)

        except Exception as e:
            messages.error(request, f"Lỗi hệ thống: {e}")
            return redirect(request.path)

    # ==================================================
    # GET
    # ==================================================
    return render(request, "tao-lich-hop.html", {
        "ds_phong_ban": ds_phong_ban,
        "ds_nhan_su": ds_nhan_su,
        "ds_phong_hop": ds_phong_hop,
        "ds_truong_phong": ds_truong_phong,
        "ds_lanh_dao": ds_lanh_dao,
    })

@login_required_custom
def lich_hop_cho_duyet(request):
    nguoi_dung_ten = request.session.get('HoTen', 'admin')

    m = M()
    ds = m.dsLichHopChoDuyet()

    return render(request, 'danh-sach-lich-hop-cho-duyet.html', {
        "nguoidung": nguoi_dung_ten,
        "ds": ds,
    })

def cap_nhat_trang_thai_lich_hop(request):
    if request.method == "POST":
        id = request.POST.get("id")
        trang_thai = request.POST.get("trang_thai")  # 1: duyệt, 2: từ chối
        lanh_dao_duyet = request.session.get("HoTen")

        if not id or trang_thai not in ["1", "2"]:
            return JsonResponse({"status": "error", "message": "Dữ liệu không hợp lệ"})

        m = M()

        try:
            m.capNhatTrangThaiDuyetLichHop(id, trang_thai, lanh_dao_duyet)
            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "error", "message": "Phương thức không hợp lệ"})

@login_required_custom
def lich_hop_da_duyet(request):
    nguoi_dung_ten = request.session.get('HoTen', 'admin')

    m = M()
    ds = m.dsLichHopDaDuyet()

    return render(request, 'danh-sach-lich-hop-da-duyet.html', {
        "nguoidung": nguoi_dung_ten,
        "ds": ds,
    })  

def tu_choi_lich_hop(request):
    if request.method == "POST":
        id = request.POST.get("id")
        ly_do_tu_choi = request.POST.get("ly_do_tu_choi", "").strip()
        lanh_dao_duyet = request.session.get("HoTen")

        if not id:
            return JsonResponse({"status": "error", "message": "ID lịch họp không hợp lệ"})

        m = M()

        try:
            m.tu_choi_lich_hop(id, lanh_dao_duyet, ly_do_tu_choi)
            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "error", "message": "Phương thức không hợp lệ"})

@login_required_custom
def lich_hop_bi_tu_choi(request):
    nguoi_dung_ten = request.session.get('HoTen', 'admin')

    m = M()
    ds = m.dsLichHopBiTuChoi()

    return render(request, 'danh-sach-lich-hop-bi-tu-choi.html', {
        "nguoidung": nguoi_dung_ten,
        "ds": ds,
    })  

@login_required_custom
@csrf_exempt
def xoa_lich_hop(request, id):
    if request.method == "POST":
        try:
            m = M()
            kq = m.xoaLichHop(int(id))
            if kq > 0:
                return JsonResponse({"success": True, "message": "Đã xóa lịch họp thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Xóa thất bại."})

        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

def chi_tiet_lich_hop(request, id):
    m = M()
    chi_tiet = m.chiTietLichHop(id)

    if not chi_tiet:
        return JsonResponse({
            "success": False,
            "message": "Lịch họp không tồn tại."
        })

    data = {
        "Id": chi_tiet["Id"],
        "TieuDe": chi_tiet["TieuDe"],
        "NoiDung": chi_tiet["NoiDung"],

        # ===== DỮ LIỆU MÃ (LƯU DB) =====
        "PhongBanThamDu": chi_tiet["PhongBanThamDu"],
        "NhanSu": chi_tiet["NhanSu"],
        "ChuTriCuocHop": chi_tiet["ChuTriCuocHop"],
        "KhachMoiThamDu": chi_tiet["KhachMoiThamDu"],
        "SoLuongThamDu": chi_tiet["SoLuongThamDu"],
        "LiDoTuChoi": chi_tiet["LiDoTuChoi"],

        # ===== DỮ LIỆU ĐÃ MAP TÊN =====
        "PhongBanThamDuTen": chi_tiet.get("PhongBanThamDuTen", ""),
        "NhanSuTen": chi_tiet.get("NhanSuTen", ""),
        "ChuTriCuocHopTen": chi_tiet.get("ChuTriCuocHopTen", ""),

        # ===== THỜI GIAN =====
        "NgayHop": chi_tiet["NgayHop"],
        "GioBatDau": chi_tiet["GioBatDau"],
        "GioKetThuc": chi_tiet["GioKetThuc"],

        # ===== KHÁC =====
        "PhongHop": chi_tiet["PhongHop"],
        "DuongDan": chi_tiet["DuongDan"],
        "is_important": chi_tiet["is_important"],
        "TrangThaiGui": chi_tiet["TrangThaiGui"],
        "TrangThaiDuyet": chi_tiet["TrangThaiDuyet"],
        "NguoiDuyet": chi_tiet["NguoiDuyet"],
        "NgayDuyet": chi_tiet["NgayDuyet"]
    }

    return JsonResponse({
        "success": True,
        "data": data
    })


@login_required_custom
@csrf_exempt
def cap_nhat_lich_hop(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            tieuDe = request.POST.get("TieuDe")
            noiDung = request.POST.get("NoiDung")
            phongBan = request.POST.get("PhongBanThamDu")
            nhanSu = request.POST.get("NhanSu")
            duongDan_file = request.FILES.get("DuongDan")
            chuTri = request.POST.get("ChuTriCuocHop")
            phongHop = request.POST.get("PhongHop")
            khachMoi = request.POST.get("KhachMoiThamDu")
            ngayHop = request.POST.get("NgayHop")
            gioBatDau = request.POST.get("GioBatDau")
            gioKetThuc = request.POST.get("GioKetThuc")
            isImportant = request.POST.get("is_important") == "1"
            trangThaiGui = request.POST.get("TrangThaiGui") == "1"
            nguoiCapNhat = request.session.get("HoTen", "Hệ thống")

            # ===== NGÀY + GIỜ =====
            ngay_hop_str = request.POST.get("NgayHop", "").strip()
            gio_bat_dau_str = request.POST.get("GioBatDau", "").strip()
            gio_ket_thuc_str = request.POST.get("GioKetThuc", "").strip()

            if not ngay_hop_str or not gio_bat_dau_str or not gio_ket_thuc_str:
                return JsonResponse({
                    "success": False,
                    "message": "Ngày và giờ họp không được để trống."
                })

            try:
                NgayHop = datetime.strptime(ngay_hop_str, "%Y-%m-%d").date()
                GioBatDau = datetime.strptime(gio_bat_dau_str, "%H:%M").time()
                GioKetThuc = datetime.strptime(gio_ket_thuc_str, "%H:%M").time()
            except ValueError:
                return JsonResponse({
                    "success": False,
                    "message": "Định dạng ngày hoặc giờ không hợp lệ."
                })

            if datetime.combine(NgayHop, GioKetThuc) <= datetime.combine(NgayHop, GioBatDau):
                return JsonResponse({
                    "success": False,
                    "message": "Giờ kết thúc phải lớn hơn giờ bắt đầu."
                })


            # Xử lý file đính kèm
            duongDan_file = None
            uploaded_file = request.FILES.get("DuongDan")
            if uploaded_file:
                if uploaded_file.content_type != "application/pdf":
                    messages.error(request, "Chỉ chấp nhận file PDF.")
                    return redirect(request.path)

                filename = uploaded_file.name
                save_path = os.path.join(settings.MEDIA_ROOT, "lich_hop", filename)
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                with open(save_path, "wb+") as f:
                    for chunk in uploaded_file.chunks():
                        f.write(chunk)
                duongDan_file = f"lich_hop/{filename}"
            else:
                # Nếu không upload file mới, giữ file cũ
                duongDan_file = request.POST.get("DuongDanCu", "")

            # Gọi model cập nhật lịch họp
            m = M()
            kq = m.capNhatLichHop(
                id=id,
                tieuDeMoi=tieuDe,
                noiDungMoi=noiDung,
                phongBanThamDuMoi=phongBan,
                nhanSuMoi=nhanSu,
                duongDanMoi=duongDan_file,
                chuTriMoi=chuTri,
                phongHopMoi=phongHop,
                khachMoiMoi=khachMoi,
                ngayHopMoi=ngayHop,
                gioBatDauMoi=gioBatDau,
                gioKetThucMoi=gioKetThuc,
                isImportant=isImportant,
                trangThaiGui=trangThaiGui,
                nguoiCapNhat=nguoiCapNhat
            )

            if kq > 0:
                return JsonResponse({"success": True, "message": "Cập nhật lịch họp thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể cập nhật lịch họp!"})

        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

    return JsonResponse({"success": False, "message": "Phương thức không hợp lệ!"})

@login_required_custom
def lich_su_cap_nhat(request, id):
    try:
        m = M()
        lich_su = m.layLichSuCapNhat(id)

        return JsonResponse({
            "success": True,
            "data": lich_su
        }, safe=False)

    except Exception as ex:
        return JsonResponse({
            "success": False,
            "message": str(ex)
        })

@login_required_custom
@csrf_exempt
def gui_thong_bao_lich_hop(request):

    if request.method != "POST":
        return JsonResponse({"success": False}, status=405)

    try:
        nguoi_gui_ten = request.session.get("Email")

        # ===== LẤY DỮ LIỆU =====
        lichhop_id = request.POST.get("lichhop_id")
        tieu_de = request.POST.get("tieu_de", "").strip()
        noi_dung = request.POST.get("noi_dung", "").strip()
        noi_dung_html = html.escape(noi_dung).replace("\n", "<br>")

        if not lichhop_id:
            return JsonResponse({
                "success": False,
                "message": "Thiếu ID lịch họp."
            }, status=400)

        if not tieu_de or not noi_dung:
            return JsonResponse({
                "success": False,
                "message": "Tiêu đề và nội dung không được để trống."
            }, status=400)

        m = M()

        # ===== LẤY CHI TIẾT LỊCH HỌP =====
        chi_tiet = m.chiTietLichHop(int(lichhop_id))

        if not chi_tiet:
            return JsonResponse({
                "success": False,
                "message": "Lịch họp không tồn tại."
            }, status=400)

        # ===== LẤY EMAIL TẤT CẢ =====
        nhan_su_raw = chi_tiet.get("NhanSu") or ""
        khach_moi_raw = chi_tiet.get("KhachMoiThamDu") or ""
        chu_tri = (chi_tiet.get("ChuTriCuocHop") or "").strip()

        # Gộp tất cả email
        tat_ca_raw = ",".join([nhan_su_raw, khach_moi_raw, chu_tri])

        ds_email = [
            x.strip()
            for x in tat_ca_raw.split(",")
            if x.strip()
        ]

        # Loại trùng
        ds_email = list(set(ds_email))

        print("DANH SÁCH EMAIL GỬI:", ds_email)

        if not ds_email:
            return JsonResponse({
                "success": False,
                "message": "Không có email để gửi."
            }, status=400)

        # ===== FILE =====
        file_obj = request.FILES.get("file")
        duong_dan_file = request.POST.get("duong_dan_file")

        # ===== GỬI =====
        last_id = m.guiThongBaoLichHop(
            nguoi_gui_ten=nguoi_gui_ten,
            tieu_de=tieu_de,
            noi_dung_html=noi_dung_html,
            ds_email=ds_email,
            file_obj=file_obj,
            duong_dan_file=duong_dan_file if not file_obj else None,
        )

        print("LAST ID:", last_id)

        if not last_id:
            return JsonResponse({
                "success": False,
                "message": "Gửi thông báo thất bại."
            }, status=500)

        return JsonResponse({
            "success": True,
            "message": "Gửi thông báo thành công.",
            "id": last_id
        })

    except Exception as ex:
        import traceback
        error_trace = traceback.format_exc()

        print("===== LỖI =====")
        print(str(ex))
        print(error_trace)

        return JsonResponse({
            "success": False,
            "message": "Lỗi hệ thống.",
            "error": str(ex)
        }, status=500)

def upload_report(request):
    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "Phương thức không hợp lệ!"
        })

    meeting_id = request.POST.get("meeting_id")
    nguoiDung = request.session.get("HoTen", "admin")
    uploaded_file = request.FILES.get("FileBaoCao")

    if not meeting_id or not uploaded_file:
        return JsonResponse({
            "success": False,
            "message": "Vui lòng chọn file để upload!"
        })

    # Chỉ cho phép PDF
    if uploaded_file.content_type != "application/pdf":
        return JsonResponse({
            "success": False,
            "message": "Chỉ chấp nhận file PDF."
        })

    try:
        # ===== LƯU FILE =====
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        safe_filename = f"{uuid.uuid4().hex}{ext}"

        fs = FileSystemStorage(
            location=os.path.join(settings.MEDIA_ROOT, "lich_hop")
        )

        saved_name = fs.save(safe_filename, uploaded_file)

        # Đường dẫn lưu DB (tương đối MEDIA_ROOT)
        file_path_db = f"lich_hop/{saved_name}"

        # ===== GỌI MODEL =====
        m = M()
        kq = m.uploadFileBaoCao(
            meeting_id=meeting_id,
            duong_dan_file_bao_cao=file_path_db,
            nguoiUpload=nguoiDung
        )

        if not kq:
            return JsonResponse({
                "success": False,
                "message": "Không thể cập nhật dữ liệu báo cáo!"
            })

        return JsonResponse({
            "success": True,
            "message": "Upload file báo cáo thành công!"
        })

    except Exception as ex:
        traceback.print_exc()
        return JsonResponse({
            "success": False,
            "message": f"Lỗi upload file: {str(ex)}"
        })

@login_required_custom
def ds_file_bao_cao(request):
    nguoi_dung = request.session.get('HoTen', None)
    ma_nhan_su = request.session.get('MaSoNhanSu', None)
    ma_phong_ban = request.session.get('MaSoPhongBan', None)

    ds_lich_hop = []

    if ma_nhan_su and ma_phong_ban:
        m_lich = M()
        ds_lich_hop = m_lich.dsLichHopTheoNguoiDung(
            ma_nhan_su=ma_nhan_su,
            ma_phong_ban=ma_phong_ban,
            chi_lay_da_duyet=True
        )

    return render(
        request,
        'upload-file-bao-cao.html',
        {
            'nguoi_dung': nguoi_dung,
            'ds_lich_hop': ds_lich_hop
        }
    )