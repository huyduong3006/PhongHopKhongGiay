from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from datetime import datetime
import json
from pathlib import Path
import os
from django.conf import settings

class M_phong_ban():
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
        
    def dsPhongBan(self):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = """
                SELECT [Id], [MaSoPhongBan], [TenPhongBan], [TrangThai], [NgayTao], [NguoiTao],
                    [NgayCapNhat], [NguoiCapNhat]
                FROM [PhongHopKhongGiay].[dbo].[CT_tblPhongBan]
                WHERE [TrangThai] = 1
                ORDER BY [NgayTao] DESC
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()
            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách phòng ban:", str(ex))
            return []
        
    def dsPhongBan_dict(self):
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
                    [Id],
                    [MaSoPhongBan],
                    [TenPhongBan],
                    [TrangThai],
                    [NgayTao],
                    [NguoiTao],
                    [NgayCapNhat],
                    [NguoiCapNhat]
                FROM [PhongHopKhongGiay].[dbo].[CT_tblPhongBan]
                WHERE [TrangThai] = 1
                ORDER BY [NgayTao] DESC
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall() or []
            db.deconnect()

            return [
                {
                    "Id": r[0],
                    "MaSoPhongBan": r[1],
                    "TenPhongBan": r[2],
                    "TrangThai": r[3],
                    "NgayTao": r[4].strftime("%Y-%m-%d %H:%M:%S") if r[4] else None,
                    "NguoiTao": r[5],
                    "NgayCapNhat": r[6].strftime("%Y-%m-%d %H:%M:%S") if r[6] else None,
                    "NguoiCapNhat": r[7],
                }
                for r in rows
            ]

        except Exception as ex:
            print("Lỗi khi lấy danh sách phòng ban:", str(ex))
            return []

        
    def themPhongBan(self, tenPhongBan, maSoPhongBan, trangThai, nguoiTao=None, nguoiCapNhat=None):
        """
        Thêm phòng ban mới vào bảng CT_tblPhongBan
        TongSoNhanSu mặc định = 0 khi tạo mới
        """
        try:
            if not nguoiTao:
            # Lấy từ thread local hoặc mặc định admin
                nguoiTao = getattr(self, "HoTen", "admin")
            if not nguoiCapNhat:
                nguoiCapNhat = nguoiTao
                
            ngayTao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            # Xử lý input chống lỗi nháy đơn
            tenPhongBan_sql = str(tenPhongBan).replace("'", "''")
            maSoPhongBan_sql = str(maSoPhongBan).replace("'", "''")
            tt = 1 if trangThai else 0
            tongSoNhanSu = 0  # Mặc định khi tạo mới

            chuoi_sql_insert = f"""
                INSERT INTO [PhongHopKhongGiay].[dbo].[CT_tblPhongBan]
                ([TenPhongBan], [MaSoPhongBan], [TongSoNhanSu], [TrangThai], 
                [NgayTao], [NguoiTao], [NgayCapNhat], [NguoiCapNhat])
                VALUES (N'{tenPhongBan_sql}', N'{maSoPhongBan_sql}', {tongSoNhanSu}, {tt},
                        '{ngayTao}', N'{nguoiTao}', '{ngayCapNhat}', N'{nguoiCapNhat}')
            """

            db.set_sql(chuoi_sql_insert)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi khi thêm mới phòng ban:", str(ex))
            return -1

    def xoaPhongBan(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)
            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblPhongBan]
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

    def capNhatPhongBan(self, id, maSoMoi, tenMoi, trangThaiMoi, nguoiCapNhat=None, ngayCapNhat=None):
        try:
            if not maSoMoi:
                raise Exception("Mã số phòng ban không được để trống")
            if not tenMoi:
                raise Exception("Tên phòng ban không được để trống")

            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            maso = maSoMoi.replace("'", "''")
            ten = tenMoi.replace("'", "''")
            tt = 1 if trangThaiMoi else 0

            if not ngayCapNhat:
                ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if not nguoiCapNhat:
                nguoiCapNhat = "Hệ thống"

            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblPhongBan]
                SET [TenPhongBan] = N'{ten}',
                    [MaSoPhongBan] = N'{maso}',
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
            print("Lỗi khi cập nhật phòng ban:", str(ex))
            return -1
