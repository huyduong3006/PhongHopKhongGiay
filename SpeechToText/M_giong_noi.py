import speech_recognition as sr
from pydub import AudioSegment
from datetime import datetime
import os
import uuid
from pathlib import Path
import json

from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from django.conf import settings

class M_giong_noi:
    def DocFileCauHinh(self, key):
        try:
            BASE_DIR = Path(__file__).resolve().parent.parent
            _path = os.path.join(BASE_DIR, "PhongHopKhongGiay", "db_config.json")
            if os.path.isfile(_path):
                with open(_path, encoding="utf8") as f:
                    noi_dung = json.load(f)
                return noi_dung.get(key)
            return None
        except Exception as ex:
            print("Lỗi đọc file cấu hình:", str(ex))
            return None
    def __init__(self, save_folder="recordings"):
        self.recognizer = sr.Recognizer()
        self.save_folder = save_folder

        if not os.path.exists(save_folder):
            os.makedirs(save_folder)

    # =========================================================
    # 1. Nhận diện 1 lần từ micro
    # =========================================================
    def nhan_dien_thoi_gian_thuc(self, timeout=5, phrase_time_limit=10):

        try:
            with sr.Microphone() as source:
                print("🎤 Đang nghe...")

                self.recognizer.adjust_for_ambient_noise(source, duration=1)

                audio_data = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                try:
                    text = self.recognizer.recognize_google(
                        audio_data,
                        language="vi-VN"
                    )

                    return {
                        'ketqua': 1,
                        'noi_dung': text
                    }

                except sr.UnknownValueError:
                    return {
                        'ketqua': 0,
                        'noi_dung': 'Không thể nhận diện được lời nói.'
                    }

                except sr.RequestError as e:
                    return {
                        'ketqua': 0,
                        'noi_dung': f'Lỗi kết nối API Google: {e}'
                    }

        except Exception as ex:
            return {
                'ketqua': -1,
                'noi_dung': f'Lỗi hệ thống: {ex}'
            }

    # =========================================================
    # 2. Ghi âm và lưu file mp3
    # =========================================================
    def ghi_am_luu_file(self, duration=10):

        try:
            with sr.Microphone() as source:
                print("🎙 Bắt đầu ghi âm...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

                audio_data = self.recognizer.listen(
                    source,
                    phrase_time_limit=duration
                )

                # Lưu file wav tạm
                uid = uuid.uuid4().hex
                wav_path = os.path.join(self.save_folder, f"{uid}.wav")

                with open(wav_path, "wb") as f:
                    f.write(audio_data.get_wav_data())

                # Convert sang mp3
                mp3_path = wav_path.replace(".wav", ".mp3")
                sound = AudioSegment.from_wav(wav_path)
                sound.export(mp3_path, format="mp3")

                os.remove(wav_path)

                return {
                    'ketqua': 1,
                    'noi_dung': 'Ghi âm thành công.',
                    'duong_dan': mp3_path
                }

        except Exception as ex:
            return {
                'ketqua': -1,
                'noi_dung': f'Lỗi ghi âm: {ex}'
            }

    # =========================================================
    # 3. Nhận diện từ file audio
    # =========================================================
    def nhan_dien_tu_file(self, file_path):

        try:
            with sr.AudioFile(file_path) as source:
                audio_data = self.recognizer.record(source)

                try:
                    text = self.recognizer.recognize_google(
                        audio_data,
                        language="vi-VN"
                    )

                    return {
                        'ketqua': 1,
                        'noi_dung': text
                    }

                except sr.UnknownValueError:
                    return {
                        'ketqua': 0,
                        'noi_dung': 'Không nhận diện được nội dung.'
                    }

                except sr.RequestError as e:
                    return {
                        'ketqua': 0,
                        'noi_dung': f'Lỗi API: {e}'
                    }

        except Exception as ex:
            return {
                'ketqua': -1,
                'noi_dung': f'Lỗi hệ thống: {ex}'
            }

    def luu_file(self, file, nguoiCapNhat=None, ngayCapNhat=None, nguoiTao=None, ngayTao=None):
        try:
            if not nguoiTao:
                nguoiTao = getattr(self, "HoTen", "admin")
            if not nguoiCapNhat:
                nguoiCapNhat = nguoiTao

            ngayTao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # ================================
            # 1. Kết nối DB
            # ================================
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            db.connect()

            # ================================
            # 2. Chuẩn bị dữ liệu
            # ================================
            duongDan = file
            trangThai = 1

            sql = """
                INSERT INTO CT_tblFileGhiAm
                (
                    DuongDan,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat,
                    TrangThai
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """

            params = (
                duongDan,
                ngayTao,
                nguoiTao,
                ngayCapNhat,
                nguoiCapNhat,
                trangThai
            )

            # ================================
            # 3. Execute đúng theo database.py
            # ================================
            result = db.execute_params(sql, params)

            db.deconnect()

            return result  # rowcount hoặc -1

        except Exception as ex:
            print("Lỗi khi lưu file vào db:", str(ex))
            return -1

    def dsFileGhiAm(self):
        try:
            # ================================
            # 1. Kết nối DB
            # ================================
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            db.connect()

            sql = """
                SELECT Id, DuongDan, TenFile, NgayTao, NguoiTao, NgayCapNhat, NguoiCapNhat
                FROM CT_tblFileGhiAm
                WHERE TrangThai = 1
                ORDER BY NgayTao DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()
            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách file ghi âm:", str(ex))
            return []

    def xoaFileGhiAm(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)
            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblFileGhiAm]
                SET [TrangThai] = 0
                WHERE [Id] = {id}
            """
            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n
        except Exception as ex:
            print("Lỗi khi xóa file ghi âm:", str(ex))
            return -1

    def thongTinFileGhiAm(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                SELECT Id, DuongDan, NgayTao, NguoiTao, NgayCapNhat, NguoiCapNhat, TrangThai
                FROM [PhongHopKhongGiay].[dbo].[CT_tblFileGhiAm]
                WHERE Id = {id}
            """
            db.set_sql(chuoi_sql)
            db.connect()
            row = db.fetchone()
            db.deconnect()

            if not row:
                return None

            ns = {
                "Id": row[0],
                "DuongDan": row[1],
                "NgayTao": row[2],
                "NguoiTao": row[3],
                "NgayCapNhat": row[4],
                "NguoiCapNhat": row[5],
                "TrangThai": 1 if row[6] in (True, 1, "1") else 0,
            }
            return ns

        except Exception as ex:
            print("Lỗi khi lấy thông tin file ghi âm:", str(ex))
            return None

    def capNhatFileGhiAm(
        self,
        id,
        duongDanMoi,
        ngayCapNhatMoi,
        nguoiCapNhatMoi,
        trangThaiMoi
    ):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            duongDan = duongDanMoi.replace("'", "''") if duongDanMoi else None
            ngayCapNhat = ngayCapNhatMoi.replace("'", "''") if ngayCapNhatMoi else None
            nguoiCapNhat = nguoiCapNhatMoi.replace("'", "''") if nguoiCapNhatMoi else None
            tt = 1 if trangThaiMoi else 0

            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblFileGhiAm]
                SET [DuongDan] = {f"N'{duongDan}'" if duongDan else "NULL"},
                    [NgayCapNhat] = GETDATE(),
                    [NguoiCapNhat] = {f"N'{nguoiCapNhat}'" if nguoiCapNhat else "NULL"},
                    [TrangThai] = {tt}
                WHERE [Id] = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi khi cập nhật file ghi âm:", str(ex))
            return -1
