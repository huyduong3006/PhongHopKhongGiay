from datetime import datetime
import json

from django.shortcuts import render
from importlib_metadata import files
from importlib_metadata import files
import os, requests, time
import uuid
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import google.generativeai as genai
import speech_recognition as sr
from pydub import AudioSegment
import torchaudio

from CuocHop.M_cuoc_hop import M_cuoc_hop
from SpeechToText.M_giong_noi import M_giong_noi
from datetime import datetime

from pyannote.audio import Pipeline
import whisper
import soundfile as sf
from django.core.files.storage import default_storage
import torch
from django.http import HttpResponse
import subprocess
import tempfile
import noisereduce as nr
import soundfile as sf
import numpy as np
def ghi_am(request):
    return render(request, "ghi_am.html")

@csrf_exempt
def luu_file_ghi_am(request):

    if request.method != "POST":
        return JsonResponse({"ketqua": -1, "noi_dung": "Sai phương thức"})

    audio_file = request.FILES.get("audio_file")
    new_name = request.POST.get("new_name")

    if not audio_file or not new_name:
        return JsonResponse({"ketqua": 0, "noi_dung": "Thiếu dữ liệu."})

    try:
        # ===== 1. Lấy đúng extension =====
        ext = audio_file.name.split('.')[-1].lower()
        temp_filename = f"temp_{uuid.uuid4().hex}.{ext}"
        temp_path = os.path.join(settings.MEDIA_ROOT, "temp", temp_filename)

        os.makedirs(os.path.dirname(temp_path), exist_ok=True)

        # ===== 2. Lưu file tạm =====
        with open(temp_path, "wb+") as f:
            for chunk in audio_file.chunks():
                f.write(chunk)

        # Debug (có thể xoá sau)
        if os.path.getsize(temp_path) == 0:
            return JsonResponse({
                "ketqua": -1,
                "noi_dung": "File ghi âm rỗng."
            })

        # ===== 3. Chuẩn hóa tên file =====
        safe_name = new_name.strip().replace(" ", "_")
        mp3_filename = f"{safe_name}.mp3"

        relative_path = f"recordings/{mp3_filename}"
        final_path = os.path.join(settings.MEDIA_ROOT, relative_path)

        os.makedirs(os.path.dirname(final_path), exist_ok=True)

        if os.path.exists(final_path):
            return JsonResponse({
                "ketqua": 0,
                "noi_dung": "Tên file đã tồn tại."
            })

        # ===== 4. Convert sang mp3 =====
        command = [
            "ffmpeg",
            "-y",
            "-i", temp_path,
            "-vn",
            "-ab", "192k",
            "-ar", "44100",
            final_path
        ]

        result = subprocess.run(command, capture_output=True, text=True)

        # ===== 5. Kiểm tra lỗi ffmpeg =====
        if result.returncode != 0:
            return JsonResponse({
                "ketqua": -1,
                "noi_dung": f"Lỗi convert:\n{result.stderr}"
            })

        # ===== 6. Kiểm tra file output =====
        if not os.path.exists(final_path):
            return JsonResponse({
                "ketqua": -1,
                "noi_dung": "Không tạo được file mp3."
            })

        # ===== 7. Xóa file tạm =====
        if os.path.exists(temp_path):
            os.remove(temp_path)

        # ===== 8. Lưu DB =====
        M_giong_noi().luu_file(relative_path)

        return JsonResponse({
            "ketqua": 1,
            "noi_dung": "Lưu + convert mp3 thành công."
        })

    except Exception as e:
        return JsonResponse({
            "ketqua": -1,
            "noi_dung": str(e)
        })
def danh_sach_file_ghi_am(request):
    m = M_giong_noi()
    ds = m.dsFileGhiAm()

    for item in ds:
        try:
            if item.NgayTao:
                item.NgayTao = datetime.strptime(
                    str(item.NgayTao), "%Y-%m-%d %H:%M:%S"
                ).strftime("%d-%m-%Y")
        except:
            pass

        try:
            if item.NgayCapNhat:
                item.NgayCapNhat = datetime.strptime(
                    str(item.NgayCapNhat), "%Y-%m-%d %H:%M:%S"
                ).strftime("%d-%m-%Y")
        except:
            item.NgayCapNhat = ""

    return render(request, 'danh-sach-file-ghi-am.html', {"ds": ds})

@csrf_exempt
def xoa_file_ghi_am(request, id):
    if request.method == "POST":
        try:
            m = M_giong_noi()
            kq = m.xoaFileGhiAm(id)
            if kq > 0:
                return JsonResponse({"success": True, "message": "Xóa file ghi âm thành công!"})
            else:
                return JsonResponse({"success": False, "message": "Không thể xóa file ghi âm!"})
        except Exception as ex:
            return JsonResponse({"success": False, "message": str(ex)})

def thong_tin_file_ghi_am(request, id):
    try:
        m = M_giong_noi()
        ns = m.thongTinFileGhiAm(id)
        if not ns:
            return JsonResponse({"success": False, "message": "Không tìm thấy file ghi âm"})

        data = {
            "id": ns["Id"],
            "duongDan": ns["DuongDan"],
            "ngayTao": ns["NgayTao"],
            "nguoiTao": ns["NguoiTao"],
            "ngayCapNhat": ns["NgayCapNhat"],
            "nguoiCapNhat": ns["NguoiCapNhat"],
            "trangThai": ns["TrangThai"] == 1,
        }

        return JsonResponse({"success": True, "dulieu": data})

    except Exception as ex:
        print("Lỗi khi lấy thông tin file ghi âm:", str(ex))
        return JsonResponse({"success": False, "message": "Có lỗi xảy ra"})
    
@csrf_exempt
def cap_nhat_file_ghi_am(request):
    if request.method == "POST":
        try:
            id = request.POST.get("Id")
            ten_file_moi = request.POST.get("TenFile")

            m = M_giong_noi()

            # Lấy thông tin file cũ
            file_info = m.thongTinFileGhiAm(id)
            duong_dan_cu = file_info["DuongDan"]

            # đường dẫn file thật
            path_cu = os.path.join(settings.MEDIA_ROOT, duong_dan_cu)

            # tạo đường dẫn mới
            folder = os.path.dirname(duong_dan_cu)
            duong_dan_moi = f"{folder}/{ten_file_moi}"

            path_moi = os.path.join(settings.MEDIA_ROOT, duong_dan_moi)

            # đổi tên file thật
            if os.path.exists(path_cu):
                os.rename(path_cu, path_moi)

            # cập nhật database
            kq = m.capNhatFileGhiAm(
                id=id,
                duongDanMoi=duong_dan_moi,
                ngayCapNhatMoi=None,
                nguoiCapNhatMoi="admin",
                trangThaiMoi=True
            )

            if kq > 0:
                return JsonResponse({
                    "success": True,
                    "message": "Cập nhật tên file thành công!"
                })
            else:
                return JsonResponse({
                    "success": False,
                    "message": "Không thể cập nhật!"
                })

        except Exception as ex:
            return JsonResponse({
                "success": False,
                "message": str(ex)
            })

@csrf_exempt
def ai_tom_tat_noi_dung(request):

    if request.method != "POST":
        return JsonResponse({"ketqua":0,"noi_dung":"Sai phương thức"})

    text = request.POST.get("text")

    if not text:
        return JsonResponse({"ketqua":0,"noi_dung":"Không có nội dung"})

    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)

        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = f"""
Bạn là AI thư ký cuộc họp chuyên nghiệp.

Nhiệm vụ:
Phân tích nội dung cuộc họp và tóm tắt lại một cách logic, rõ ràng, dễ đọc.

Nội dung cuộc họp:
{text}

Yêu cầu thực hiện:

1. Tóm tắt ý chính theo từng người phát biểu
- Ghi rõ tên người nói
- Tóm tắt ngắn gọn ý họ đưa ra
- Không lặp lại câu gốc
- Chỉ giữ thông tin quan trọng

2. Tổng hợp các vấn đề chính của cuộc họp
- Những vấn đề đang được thảo luận
- Những điểm còn chưa thống nhất

3. Đề xuất hướng giải quyết / hành động tiếp theo
- Những việc cần làm sau cuộc họp
- Nếu có thể thì đề xuất hướng giải quyết hợp lý

Format trả về:

TÓM TẮT THEO NGƯỜI NÓI:
[Tên người]
• ý chính 1
• ý chính 2

[Tên người]
• ý chính

TỔNG HỢP VẤN ĐỀ:
• vấn đề 1
• vấn đề 2

HÀNH ĐỘNG ĐỀ XUẤT:
• việc cần làm 1
• việc cần làm 2

Quy tắc:
- Viết ngắn gọn
- Không giải thích dài dòng
- Không thêm thông tin không có trong nội dung
- Không viết mở đầu kiểu "Dưới đây là..."
- Chỉ trả về kết quả theo đúng format
"""
        response = model.generate_content(prompt)

        return JsonResponse({
            "ketqua":1,
            "noi_dung":response.text
        })

    except Exception as e:

        return JsonResponse({
            "ketqua":0,
            "noi_dung":str(e)
        })

@csrf_exempt
def file_to_text(request):
    m = M_giong_noi()
    files = m.dsFileGhiAm()

    m_ch = M_cuoc_hop()
    cuoc_hop = m_ch.dsCuocHopDaDiemDanh()

    for item in files:
        try:
            if item.NgayTao:
                item.NgayTao = datetime.strptime(
                    str(item.NgayTao), "%Y-%m-%d %H:%M:%S"
                ).strftime("%d-%m-%Y")
        except:
            pass

        try:
            if item.NgayCapNhat:
                item.NgayCapNhat = datetime.strptime(
                    str(item.NgayCapNhat), "%Y-%m-%d %H:%M:%S"
                ).strftime("%d-%m-%Y")
        except:
            item.NgayCapNhat = ""

    return render(request, "speech_to_text_file.html", {
        "files": files,
        "cuoc_hop": cuoc_hop
    })

API_KEY = "9236881a067d4a8aa6c8eaa72c792c74"
BASE_URL = "https://api.assemblyai.com"

def clean_audio(audio_file_obj):
    """
    Đọc file audio, khử tạp âm và trả về path file đã làm sạch (WAV).
    audio_file_obj: file-like object (InMemoryUploadedFile hoặc file đã mở)
    """
    # Ghi tạm file gốc ra disk để soundfile đọc được
    suffix = ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_in:
        tmp_in.write(audio_file_obj.read())
        tmp_in_path = tmp_in.name

    # Đọc dữ liệu audio
    data, sample_rate = sf.read(tmp_in_path)

    # Nếu stereo thì chuyển sang mono
    if data.ndim > 1:
        data = np.mean(data, axis=1)

    # --- Khử tạp âm ---
    # prop_decrease=0.75: giảm 75% tạp âm, tăng lên 1.0 nếu muốn mạnh hơn
    # stationary=True: phù hợp tạp âm nền đều (quạt, điều hoà, hiss)
    reduced = nr.reduce_noise(
        y=data,
        sr=sample_rate,
        stationary=True,
        prop_decrease=0.75,
    )

    # Ghi file đã làm sạch ra file tạm mới
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_out:
        tmp_out_path = tmp_out.name

    sf.write(tmp_out_path, reduced, sample_rate)

    # Dọn file tạm gốc
    os.unlink(tmp_in_path)

    return tmp_out_path  # caller chịu trách nhiệm xoá file này

def upload_file(audio_file):
    """Upload file lên AssemblyAI, trả về audio_url."""
    headers = {"authorization": API_KEY}
    response = requests.post(
        BASE_URL + "/v2/upload",
        headers=headers,
        data=audio_file,
    )
    return response.json()["upload_url"]


@csrf_exempt
def transcribe_audio(request):
    audio_file = None
    tmp_cleaned_path = None  # theo dõi để dọn dẹp sau

    # --- Lấy file từ request ---
    if "audio" in request.FILES:
        audio_file = request.FILES["audio"]

    elif request.POST.get("file_url"):
        file_url = request.POST.get("file_url")
        path = os.path.join(settings.MEDIA_ROOT, file_url)
        if not os.path.exists(path):
            return JsonResponse({"error": "File không tồn tại"}, status=404)
        audio_file = open(path, "rb")
    else:
        return JsonResponse({"error": "Chưa chọn file"}, status=400)

    try:
        # ── BƯỚC MỚI: Làm sạch tạp âm ──────────────────────────────────────
        tmp_cleaned_path = clean_audio(audio_file)
        clean_file = open(tmp_cleaned_path, "rb")
        # ────────────────────────────────────────────────────────────────────

        audio_url = upload_file(clean_file)
        clean_file.close()

        headers = {
            "authorization": API_KEY,
            "content-type": "application/json",
        }

        data = {
            "audio_url": audio_url,
            "language_code": "vi",
            "speech_models":[
                "universal-3-pro",
                "universal-2"
            ],   
            "speaker_labels": True,
        }

        # Gửi job transcription
        response = requests.post(
            BASE_URL + "/v2/transcript",
            json=data,
            headers=headers,
        )
        transcript_id = response.json()["id"]
        polling_endpoint = BASE_URL + "/v2/transcript/" + transcript_id

        # Polling cho đến khi xong
        while True:
            transcription_result = requests.get(
                polling_endpoint, headers=headers
            ).json()

            if transcription_result["status"] == "completed":
                full_text = transcription_result["text"]
                speaker_text = ""

                if transcription_result.get("utterances"):
                    for utt in transcription_result["utterances"]:
                        speaker_text += f"Người nói {utt['speaker']}: {utt['text']}\n"

                return JsonResponse({"text": full_text, "speaker_text": speaker_text})

            elif transcription_result["status"] == "error":
                return JsonResponse(
                    {"error": transcription_result["error"]}, status=500
                )

            time.sleep(3)

    finally:
        # Đóng file DB nếu có
        try:
            audio_file.close()
        except Exception:
            pass

        # Xoá file WAV tạm đã làm sạch
        if tmp_cleaned_path and os.path.exists(tmp_cleaned_path):
            os.unlink(tmp_cleaned_path)