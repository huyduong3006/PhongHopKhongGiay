# ================= DJANGO =================
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.template.loader import render_to_string
from django.core.cache import cache

# ================= PYTHON CORE =================
import os
import re
import csv
import math
from datetime import datetime, timedelta
from collections import Counter

# ================= THIRD PARTY =================
import numpy as np
import pdfkit
import fitz  # pymupdf

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity

from underthesea import sent_tokenize, word_tokenize, pos_tag
import google.generativeai as genai

# ================= LOCAL =================
from LichHop.M_lich_hop import M_lich_hop
from CuocHop.M_cuoc_hop import M_cuoc_hop
from CuocHop.nlp_noi_dung import MeetingNLP
from CuocHop.nlp_huong_giai_quyet import OpinionNLP
from Admin.utils import login_required_custom, require_permission

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

@login_required_custom
def tao_bien_ban_tu_dong(request):
    m_lh = M_cuoc_hop()
    ds_cuoc_hop = m_lh.dsCuocHopDaDiemDanh()
    return render(request, "tao-bien-ban-tu-dong.html", {
        "ds_cuoc_hop": ds_cuoc_hop
    })

@csrf_exempt
def tao_bien_ban_nhap_ai(request):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        # ================= INPUT =================
        cuoc_hop_id = request.POST.get("cuoc_hop_id")
        gop_y = request.POST.get("GopY", "").strip()

        if not cuoc_hop_id:
            return JsonResponse({"error": "Chưa chọn cuộc họp"}, status=400)

        # ================= CACHE =================
        cache_key = f"bien_ban_ai_{cuoc_hop_id}"
        cached_bien_ban = cache.get(cache_key)

        if cached_bien_ban:
            return JsonResponse({
                "status": "success",
                "bien_ban_nhap": cached_bien_ban,
                "cached": True
            })

        # ================= DATA =================
        m_ch = M_cuoc_hop()
        ds = m_ch.dsCuocHopDaDiemDanh()

        cuoc_hop = next(
            (x for x in ds if str(x["CuocHopId"]) == str(cuoc_hop_id)),
            None
        )

        if not cuoc_hop:
            return JsonResponse({"error": "Cuộc họp không tồn tại"}, status=404)

        # ================= FILE =================
        duong_dan = cuoc_hop.get("DuongDan")

        if not duong_dan:
            return JsonResponse({"error": "Chưa có file đính kèm"}, status=400)

        pdf_path = os.path.join(settings.MEDIA_ROOT, duong_dan)

        if not os.path.exists(pdf_path):
            return JsonResponse({"error": "File không tồn tại"}, status=404)

        with open(pdf_path, "rb") as f:
            pdf_data = f.read()

        # ================= CLEAN DATA =================
        def safe(val):
            return str(val).strip() if val else ""

        tieu_de = safe(cuoc_hop.get("TieuDe"))
        ngay_hop = safe(cuoc_hop.get("NgayHop"))
        gio_bat_dau = safe(cuoc_hop.get("GioBatDau"))
        gio_ket_thuc = safe(cuoc_hop.get("GioKetThuc"))
        phong_hop = safe(cuoc_hop.get("PhongHop"))
        chu_tri = safe(cuoc_hop.get("ChuTriCuocHop"))
        thanh_phan = safe(cuoc_hop.get("NhanSu"))
        noi_dung = safe(cuoc_hop.get("NoiDung"))

        if len(noi_dung) > 2000:
            noi_dung = noi_dung[:2000] + "..."

        if len(gop_y) > 2000:
            gop_y = gop_y[:2000] + "..."

        # ================= NLP EXTRACT (GIỮ NGUYÊN) =================
        nlpNP = MeetingNLP()
        sent_count = len(nlpNP.split_sentences(noi_dung))
        top_n = min(max(sent_count // 2, 3), 6)
        summary = nlpNP.summarize(noi_dung, top_n=top_n)

        noi_dung_chinh = []

        for sent, meta in zip(summary["key_sentences"], summary["key_meta"]):
            if meta["label"] in ["decision","priority","problem","info"]:
                noi_dung_chinh.append(sent)
            else:
                noi_dung_chinh.append(sent)

        # ================= GÓP Ý =================
        y_kien_trong_tam = []

        if gop_y:
            y_kien_trong_tam = [
                x.strip()
                for x in re.split(r'[.;\n]', gop_y)
                if len(x.strip()) > 10
            ]

        # ================= TÓM TẮT Ý KIẾN (CHỈ TỪ GÓP Ý) =================
        tom_tat_y_kien = []

        try:
            if gop_y:
                nlp = OpinionNLP()
                nlp_result = nlp.summarize(gop_y)
                tom_tat_y_kien = nlp_result.get("top_actions", [])

                if not tom_tat_y_kien:
                    tom_tat_y_kien = nlp_result.get("top_priorities", [])

                tom_tat_y_kien = [
                    x.strip()
                    for x in tom_tat_y_kien
                    if len(x.split()) >= 6
                ][:6]

                # fallback nếu NLP không parse được speaker
                if not tom_tat_y_kien:
                    tom_tat_y_kien = [
                        x.strip()
                        for x in re.split(r'[.;\n]', gop_y)
                        if len(x.strip()) > 15
                    ][:5]

        except Exception as e:
            print("Lỗi NLP tóm tắt ý kiến:", e)

        # ================= DATA =================
        extract_data = {
            "noi_dung_chinh": noi_dung_chinh[:6],
            "y_kien_trong_tam": y_kien_trong_tam[:10],
            "tom_tat_y_kien": tom_tat_y_kien
        }

        extract_data["tom_tat_y_kien"] = tom_tat_y_kien

        # ================= GEMINI =================
        conclusion_prompt = f"""
        Bạn là THƯ KÝ HÀNH CHÍNH CẤP CAO.

        Dựa trên:
        Nội dung chính: {extract_data.get("noi_dung_chinh", [])}
        Ý kiến trọng tâm: {extract_data.get("y_kien_trong_tam", [])}
        Tóm tắt ý kiến: {extract_data.get("tom_tat_y_kien", [])}

        Soạn PHẦN KẾT LUẬN & KIẾN NGHỊ (HTML thuần):
        <b>4. Kết luận & kiến nghị</b>
        - Quyết định rõ ràng theo hướng tổng thể cho toàn cuộc họp, không đi vào chi tiết nhỏ lẻ
        - Không chung chung
        - Không giao nhiệm vụ
        - Không liệt kê ý kiến
        - Không trích dẫn ý kiến

        CHỈ TRẢ VỀ HTML PHẦN NÀY.
        """

        concl_response = model.generate_content(conclusion_prompt)

        concl_html = concl_response.text if concl_response and concl_response.text else "<b>4. Kết luận & kiến nghị</b><ul><li>Không có kết luận cụ thể.</li></ul>"

        # ================= HTML =================
        info_html = f"""<b>1. Thông tin cuộc họp</b>
<ul>
<li><b>Tiêu đề:</b> {tieu_de}</li>
<li><b>Ngày:</b> {ngay_hop}</li>
<li><b>Thời gian:</b> {gio_bat_dau} - {gio_ket_thuc}</li>
<li><b>Địa điểm:</b> {phong_hop}</li>
<li><b>Chủ trì:</b> {chu_tri}</li>
<li><b>Thành phần tham dự:</b> {thanh_phan}</li>
</ul>"""

        noi_dung_html = f"""<b>2. Nội dung chính</b>
<ul>
{"".join(f"<li>{item}</li>" for item in extract_data.get("noi_dung_chinh", []))}
</ul>"""

        ykien_html = f"""<b>3. Ý kiến đóng góp</b>
<ul>
{"".join(f"<li>{item}</li>" for item in extract_data.get("y_kien_trong_tam", []))}
</ul>"""

        tom_tat_html = ""
        if extract_data.get("tom_tat_y_kien"):
            tom_tat_html = f"""<b>4. Tóm tắt ý kiến</b>
<ul>
{"".join(f"<li>{item}</li>" for item in extract_data.get("tom_tat_y_kien", []))}
</ul>"""

        result = f"""<h3>BIÊN BẢN CUỘC HỌP</h3>
{info_html}
{noi_dung_html}
{ykien_html}
{tom_tat_html}
{concl_html}"""

        # ================= CACHE =================
        cache.set(cache_key, result, 60 * 60 * 24)

        return JsonResponse({
            "status": "success",
            "bien_ban_nhap": result,
            "nlp_noi_dung": extract_data.get("noi_dung_chinh", []),
            "nlp_tom_tat": extract_data.get("tom_tat_y_kien", []),
        })

    except Exception as e:
        msg = str(e)
        print("LỖI AI:", msg)

        if "429" in msg or "Quota exceeded" in msg:
            return JsonResponse({
                "error": "AI đã hết lượt hôm nay"
            }, status=429)

        return JsonResponse({
            "error": "Có lỗi khi tạo biên bản"
        }, status=500)


@csrf_exempt
def xuat_bien_ban_pdf(request):
    html_content = request.POST.get("content")

    html = render_to_string("pdfs/bien_ban_pdf.html", {
        "content": html_content
    })

    config = pdfkit.configuration(
        wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
    )

    pdf = pdfkit.from_string(html, False, configuration=config)

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=bien_ban_nhap.pdf"
    return response

@login_required_custom
@require_permission("tao-cuoc-hop")
@csrf_exempt
def tao_cuoc_hop(request):
    m_lh = M_lich_hop()
    m_ch = M_cuoc_hop()

    # =========================
    # GET
    # =========================
    if request.method == "GET":
        ds_lich_hop = m_lh.dsLichHop()
        return render(request, "tao-cuoc-hop.html", {
            "ds_lich_hop": ds_lich_hop
        })

    # =========================
    # POST
    # =========================
    if request.method == "POST":
        try:
            lich_hop_id = request.POST.get("LichHopId")
            duong_dan = request.POST.get("DuongDanCuocHop", "").strip()
            is_notification = 1 if request.POST.get("IsNotification") else 0

            if not lich_hop_id:
                return JsonResponse({"error": "Chưa chọn lịch họp"}, status=400)

            if not duong_dan:
                return JsonResponse({"error": "Chưa nhập đường dẫn cuộc họp"}, status=400)

            nguoi_tao = request.session.get("HoTen", "Hệ thống")

            m_ch.taoCuocHop(
                lich_hop_id=int(lich_hop_id),
                duong_dan_cuoc_hop=duong_dan,
                nguoi_tao=nguoi_tao,
                is_notification=is_notification
            )

            return JsonResponse({
                "status": "success",
                "message": "Tạo cuộc họp thành công"
            })

        except Exception as e:
            print("LỖI:", str(e))
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=500)

    return JsonResponse({"error": "Method not allowed"}, status=405)

@csrf_exempt
def diem_danh_cuoc_hop(request):
    m_ch = M_cuoc_hop()
    cuoc_hop = m_ch.dsCuocHopChuaDiemDanh()

    print("Cuộc họp chưa điểm danh:", cuoc_hop)
    return render(request, "diem-danh-cuoc-hop.html", {
        "cuoc_hop": cuoc_hop
    })

@csrf_exempt
def nhanSuCoMat(request, cuoc_hop_id):
    try:
        cuoc_hop_id = int(cuoc_hop_id)
    except:
        return JsonResponse({"status": "error", "message": "ID không hợp lệ"})

    m = M_cuoc_hop()
    data = m.nhanSuCoMat(cuoc_hop_id)

    if data is None:
        data = []

    return JsonResponse({
        "status": "success",
        "data": data
    })

@csrf_exempt
def parse_csv(file):
    decoded = file.read().decode("utf-8-sig").splitlines()

    print("===== NỘI DUNG FILE CSV =====")
    for line in decoded:
        print(line)
    print("===== END CSV =====")

    # Tìm dòng header bắt đầu bằng "Full Name"
    header_idx = None
    for i, line in enumerate(decoded):
        if "Full Name" in line:
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("File CSV không có header 'Full Name'")

    rows = decoded[header_idx:]
    reader = csv.reader(rows, delimiter=',')
    rows = [row for row in reader if row]

    header = rows[0]
    required_headers = ["Full Name", "First Seen", "Time in Call"]
    for h in required_headers:
        if h not in header:
            raise ValueError(f"File CSV thiếu header: {h}")

    idx_name = header.index("Full Name")
    idx_first = header.index("First Seen")
    idx_duration = header.index("Time in Call")

    ket_qua = []
    for row in rows[1:]:
        try:
            ten = row[idx_name].strip().strip('"')
            first_seen_str = row[idx_first].strip().strip('"')
            duration_str = row[idx_duration].strip().strip('"')

            time_in = datetime.strptime(first_seen_str, "%Y-%m-%d %H:%M:%S")
            h, m, s = map(int, duration_str.split(":"))
            duration = timedelta(hours=h, minutes=m, seconds=s)
            time_out = time_in + duration

            print(f"Parsed CSV: {ten} vào lúc {time_in}, ra lúc {time_out}, duration {duration}")

            ket_qua.append({
                "ten": ten,
                "time_in": time_in,
                "time_out": time_out,
                "duration": duration
            })
        except Exception as e:
            print("Lỗi dòng CSV:", row, e)
            continue

    return ket_qua

@csrf_exempt
def preview_csv(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)

    file = request.FILES.get("file_csv")

    if not file:
        return JsonResponse({"status": "error", "message": "Thiếu file CSV"})

    try:
        data = parse_csv(file)

        return JsonResponse({
            "status": "success",
            "ket_qua": [
                {
                    "ten": item["ten"],
                    "time_in": item["time_in"].strftime("%Y-%m-%d %H:%M:%S"),
                    "time_out": item["time_out"].strftime("%Y-%m-%d %H:%M:%S"),
                    "duration": str(item["duration"])
                } for item in data
            ]
        })

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})

@csrf_exempt
def luuDiemDanh(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)

    cuoc_hop_id = request.POST.get("CuocHopId")
    file = request.FILES.get("file_csv")

    if not cuoc_hop_id or not file:
        return JsonResponse({"status": "error", "message": "Thiếu cuộc họp hoặc file CSV"})

    try:
        # ✅ GỌI HÀM BÊN NGOÀI (KHÔNG DEFINE LẠI)
        danh_sach_diem_danh = parse_csv(file)

        if not danh_sach_diem_danh:
            return JsonResponse({"status": "error", "message": "Không đọc được dữ liệu điểm danh"})
        
        # =========================
        # Lọc người có mặt (>= 30 phút)
        # =========================
        danh_sach_co_mat = []

        for item in danh_sach_diem_danh:
            duration = item["duration"]
            total_minutes = duration.total_seconds() / 60

            if total_minutes >= 5:
                danh_sach_co_mat.append(item)

        # =========================
        # Gom tất cả tên và lưu 1 record
        # =========================
        m_ch = M_cuoc_hop()

        if not danh_sach_co_mat:
            return JsonResponse({
                "status": "error",
                "message": "Không có nhân sự nào tham dự đủ 5 phút để được tính có mặt"
            })

        danh_sach_ten = [item["ten"] for item in danh_sach_co_mat]

        thoi_gian_vao = min(item["time_in"] for item in danh_sach_co_mat)
        thoi_gian_ra = max(item["time_out"] for item in danh_sach_co_mat)

        m_ch.luuDiemDanh(
            cuoc_hop_id,
            danh_sach_ten,
            1,
            thoi_gian_vao,
            thoi_gian_ra
        )

        return JsonResponse({
            "status": "success",
            "message": "Đã lưu điểm danh thành công",
            "ket_qua": [
                {
                    "ten": item["ten"],
                    "time_in": item["time_in"].strftime("%Y-%m-%d %H:%M:%S"),
                    "time_out": item["time_out"].strftime("%Y-%m-%d %H:%M:%S"),
                    "duration": str(item["duration"]),
                    "trang_thai": "Có mặt" if item["duration"].total_seconds()/60 >= 5 else "Vắng"
                } for item in danh_sach_diem_danh
            ]
        })

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})