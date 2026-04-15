from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from datetime import datetime
import json, bcrypt
from pathlib import Path
import os
from django.conf import settings
import unicodedata
import re

class M_nhan_su():
    def DocFileCauHinh(self, key):
        try:
            _path = os.path.join(settings.BASE_DIR, "PhongHopKhongGiay", "db_config.json")
            print("Đang đọc config tại:", _path)
            if os.path.isfile(_path):
                with open(_path, encoding="utf8") as f:
                    noi_dung = json.load(f)
                return noi_dung.get(key)

            print("Không tìm thấy file:", _path)
            return None

        except Exception as ex:
            print("Lỗi đọc file cấu hình:", str(ex))
            return None

    @staticmethod
    def to_slug(text):
        if not text:
            return ""

        text = unicodedata.normalize("NFD", text)
        text = text.encode("ascii", "ignore").decode("utf-8")
        text = text.lower()
        text = re.sub(r"[^a-z0-9]", "", text)
        return text

    def dsNhanSuTheoPhongBan(self, ma_phong_ban):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            sql = f"""
                SELECT MaSoNhanSu, HoTen
                FROM CT_tblNhanSu
                WHERE MaSoPhongBan = N'{ma_phong_ban}'
                AND TrangThai = 1
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return [
                {"MaSoNhanSu": r[0], "HoTen": r[1]}
                for r in rows
            ]

        except Exception as e:
            print("Lỗi lấy nhân sự theo phòng ban:", e)
            return []

    def layMaSoNhanSuMoi(self):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                return "NS001"

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            sql = """
                SELECT TOP 1 MaSoNhanSu 
                FROM CT_tblNhanSu
                WHERE MaSoNhanSu LIKE 'NS%'
                ORDER BY CAST(SUBSTRING(MaSoNhanSu,3,LEN(MaSoNhanSu)) AS INT) DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            if not rows:
                return "NS001"

            last_code = rows[0][0]   # an toàn hơn .MaSoNhanSu
            num = int(last_code.replace("NS", "")) + 1

            return f"NS{num:03d}"

        except Exception as ex:
            print("Lỗi tạo mã:", ex)
            return "NS001"
        
    def kiemTraTrungMaSoNhanSu(self, maSoNhanSu):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                return False

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            maSoNhanSu = str(maSoNhanSu).replace("'", "''")

            sql = f"""
                SELECT COUNT(*) AS SL
                FROM CT_tblNhanSu
                WHERE MaSoNhanSu = N'{maSoNhanSu}'
            """

            db.set_sql(sql)
            db.connect()
            row = db.fetchone()
            db.deconnect()

            if row and row[0] > 0:
                return True   # bị trùng

            return False      # không trùng

        except Exception as ex:
            print("Lỗi kiểm tra mã số nhân sự:", ex)
            return False
        
    def themNhanSu(
        self,
        maSoNhanSu,
        hoTen,
        email=None,
        dienThoai=None,
        chucVu=None,
        maSoPhongBan=None,
        trangThai=True,
        nguoiCapNhat=None,
        ngayCapNhat=None,
        hinhAnh=None,
        nguoiTao=None
    ):
        try:

            # ===== DEFAULT VALUE =====
            nguoiTao = nguoiTao or "admin"
            nguoiCapNhat = nguoiCapNhat or nguoiTao

            ngayTao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # ===== CONNECT DB =====
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            _pass = Security().decrypt(
                settings.THEKEY,
                str.encode(dbConnect["password"])
            )

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            # ===== ESCAPE FUNCTION =====
            def esc(val):
                if not val:
                    return None
                return str(val).replace("'", "''")

            maSoNhanSu = esc(maSoNhanSu)
            hoTen = esc(hoTen)
            email = esc(email)
            dienThoai = esc(dienThoai)
            chucVu = esc(chucVu)
            maSoPhongBan = esc(maSoPhongBan)
            hinhAnh = esc(hinhAnh)

            # ===== VALIDATE =====
            if not maSoNhanSu:
                return -5

            if not hoTen:
                return -6

            # ===== CHECK TRÙNG MSS =====
            if self.kiemTraTrungMaSoNhanSu(maSoNhanSu):
                return -2

            # ===== CHECK EMAIL =====
            if email:
                sql = f"""
                    SELECT COUNT(*)
                    FROM CT_tblNhanSu
                    WHERE Email = N'{email}'
                """

                db.set_sql(sql)
                db.connect()
                row = db.fetchone()
                db.deconnect()

                if row and row[0] > 0:
                    return -3

            # ===== ROLE AUTO =====
            vaiTro = M_nhan_su.to_slug(chucVu) if chucVu else None

            # ===== STATUS =====
            tt = 1 if trangThai else 0

            # ===== INSERT =====
            sql_insert = f"""
            INSERT INTO CT_tblNhanSu
            (
                MaSoNhanSu,
                HoTen,
                Email,
                DienThoai,
                ChucVu,
                VaiTro,
                MaSoPhongBan,
                TrangThai,
                NgayTao,
                NguoiTao,
                NgayCapNhat,
                NguoiCapNhat,
                HinhAnh
            )
            VALUES
            (
                N'{maSoNhanSu}',
                N'{hoTen}',
                {f"N'{email}'" if email else "NULL"},
                {f"N'{dienThoai}'" if dienThoai else "NULL"},
                {f"N'{chucVu}'" if chucVu else "NULL"},
                {f"N'{vaiTro}'" if vaiTro else "NULL"},
                {f"N'{maSoPhongBan}'" if maSoPhongBan else "NULL"},
                {tt},
                '{ngayTao}',
                N'{nguoiTao}',
                '{ngayCapNhat}',
                N'{nguoiCapNhat}',
                {f"N'{hinhAnh}'" if hinhAnh else "NULL"}
            )
            """

            db.set_sql(sql_insert)

            db.connect()
            result = db.run()
            db.deconnect()

            return result

        except Exception as ex:
            print("Lỗi thêm nhân sự:", ex)
            return -1

    def dsNhanSu(self):
        try:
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

            chuoi_sql = """
                SELECT 
                    ns.[Id],
                    ns.[MaSoNhanSu],
                    ns.[HoTen],
                    ns.[Email],
                    ns.[DienThoai],
                    ns.[ChucVu],
                    ns.[TrangThai],
                    ns.[NgayTao],
                    ns.[NguoiTao],
                    ns.[NgayCapNhat],
                    ns.[NguoiCapNhat],
                    ns.[MaSoPhongBan],
                    pb.[TenPhongBan],   -- thêm dòng này
                    ns.[HinhAnh],
                    ns.[VaiTro]

                FROM CT_tblNhanSu ns

                LEFT JOIN CT_tblPhongBan pb 
                ON ns.MaSoPhongBan = pb.MaSoPhongBan

                WHERE ns.[TrangThai] = 1

                ORDER BY ns.[NgayTao] DESC
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách nhân sự:", str(ex))
            return []
        
    def dsChuTriHopLe(self):
        try:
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

            chuoi_sql = """
                -- Trưởng phòng
                SELECT 
                    ns.Email,
                    ns.HoTen,
                    ns.ChucVu,
                    pb.TenPhongBan,
                    N'TRUONG_PHONG' AS Nhom
                FROM CT_tblNhanSu ns
                JOIN CT_tblPhongBan pb 
                    ON ns.MaSoPhongBan = pb.MaSoPhongBan
                WHERE ns.ChucVu = N'Trưởng phòng' AND ns.TrangThai = 1
                
                UNION
                
                -- Ban lãnh đạo
                SELECT 
                    ns.Email,
                    ns.HoTen,
                    ns.ChucVu,
                    pb.TenPhongBan,
                    N'LANH_DAO' AS Nhom
                FROM CT_tblNhanSu ns
                JOIN CT_tblPhongBan pb 
                    ON ns.MaSoPhongBan = pb.MaSoPhongBan
                WHERE pb.TenPhongBan = N'Lãnh đạo' AND pb.TrangThai = 1 AND ns.TrangThai = 1
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách chủ trì hợp lệ:", str(ex))
            return []

    def dsTruongPhongTheoPhongBan(self, ds_ma_phong_ban):
        try:
            if not ds_ma_phong_ban:
                return []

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

            # ===== BUILD IN (...) AN TOÀN =====
            phong_ban_in = ",".join(
                [f"'{pb}'" for pb in ds_ma_phong_ban if pb]
            )

            chuoi_sql = f"""
                SELECT MaSoNhanSu
                FROM CT_tblNhanSu
                WHERE MaSoPhongBan IN ({phong_ban_in})
                AND ChucVu = N'Trưởng phòng'
                AND TrangThai = 1
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách trưởng phòng:", str(ex))
            return []
        
    def xoaNhanSu(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)
            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblNhanSu]
                SET [TrangThai] = 0
                WHERE [Id] = {id}
            """
            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n
        except Exception as ex:
            print("Lỗi khi xóa phòng ban:", str(ex))
            return -1

    def thongTinNhanSu(self, id):
        try:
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

            chuoi_sql = """
                SELECT 
                    ns.[Id],
                    ns.[MaSoNhanSu],
                    ns.[HoTen],
                    ns.[Email],
                    ns.[DienThoai],
                    ns.[ChucVu],
                    ns.[TrangThai],
                    ns.[NgayTao],
                    ns.[NguoiTao],
                    ns.[NgayCapNhat],
                    ns.[NguoiCapNhat],
                    ns.[MaSoPhongBan],
                    pb.[TenPhongBan],
                    ns.[HinhAnh],
                    ns.[VaiTro]

                FROM CT_tblNhanSu ns

                LEFT JOIN CT_tblPhongBan pb 
                ON ns.MaSoPhongBan = pb.MaSoPhongBan

                WHERE ns.Id = ?
            """

            db.connect()

            db.cursor.execute(chuoi_sql, (id,))
            row = db.cursor.fetchone()

            db.deconnect()

            if not row:
                return None

            ns = {
                "Id": row[0],
                "MaSoNhanSu": row[1],
                "HoTen": row[2],
                "Email": row[3],
                "DienThoai": row[4],
                "ChucVu": row[5],
                "TrangThai": 1 if row[6] in (True, 1, "1") else 0,
                "NgayTao": row[7],
                "NguoiTao": row[8],
                "NgayCapNhat": row[9],
                "NguoiCapNhat": row[10],
                "MaSoPhongBan": row[11],
                "TenPhongBan": row[12],
                "HinhAnh": row[13],
                "VaiTro": row[14],
            }

            return ns

        except Exception as ex:
            print("Lỗi khi lấy thông tin nhân sự:", str(ex))
            return None

    def capNhatNhanSu(
        self,
        id,
        maSoMoi,
        hoTenMoi,
        chucVuMoi,
        emailMoi,
        trangThaiMoi,
        nguoiCapNhat=None,
        ngayCapNhat=None,
        hinhAnh=None,
        vaiTro=None,
        dienThoai=None,
        maSoPhongBan=None,
    ):
        try:
            if not maSoMoi:
                raise Exception("Mã số nhân sự không được để trống")
            if not hoTenMoi:
                raise Exception("Họ tên nhân sự không được để trống")

            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            maso = str(maSoMoi).replace("'", "''")
            hoTen = hoTenMoi.replace("'", "''")
            chucVu = chucVuMoi.replace("'", "''") if chucVuMoi else None
            email = emailMoi.replace("'", "''") if emailMoi else None
            phongBan = maSoPhongBan.replace("'", "''") if maSoPhongBan else None
            vtro = vaiTro.replace("'", "''") if vaiTro else None
            dienThoai = dienThoai.replace("'", "''") if dienThoai else None
            hinhAnh_sql = f"N'{hinhAnh}'" if hinhAnh else "NULL"

            tt = 1 if trangThaiMoi else 0

            if not ngayCapNhat:
                ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if not nguoiCapNhat:
                nguoiCapNhat = "Hệ thống"

            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblNhanSu]
                SET [MaSoNhanSu] = N'{maso}',
                    [HoTen] = N'{hoTen}',
                    [ChucVu] = {f"N'{chucVu}'" if chucVu else "NULL"},
                    [Email] = {f"'{email}'" if email else "NULL"},
                    [DienThoai] = {f"'{dienThoai}'" if dienThoai else "NULL"},
                    [MaSoPhongBan] = {f"N'{phongBan}'" if phongBan else "NULL"},
                    [VaiTro] = {f"N'{vtro}'" if vtro else "NULL"},
                    [HinhAnh] = {hinhAnh_sql},
                    [TrangThai] = {tt},
                    [NgayCapNhat] = '{ngayCapNhat}',
                    [NguoiCapNhat] = N'{nguoiCapNhat}'
                WHERE [Id] = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi khi cập nhật nhân sự:", str(ex))
            return -1

    def hash_password(self, plain_password):
        return bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def check_password(self, plain_password, hashed_password):
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

    