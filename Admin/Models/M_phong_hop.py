from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from datetime import datetime
import json
from pathlib import Path
import os
from django.conf import settings


class M_phong_hop():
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

    # ================= THÊM PHÒNG HỌP =================
    def themPhongHop(
        self,
        tenPhongHop,
        trangThai=True,
        nguoiTao=None,
        nguoiCapNhat=None
    ):
        try:
            if not nguoiTao:
                nguoiTao = "admin"
            if not nguoiCapNhat:
                nguoiCapNhat = nguoiTao

            ngayTao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ngayCapNhat = ngayTao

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

            tenPhongHop = str(tenPhongHop).replace("'", "''")
            tt = 1 if trangThai else 0

            # ---- kiểm tra trùng tên phòng họp ----
            sql_check = f"""
                SELECT COUNT(*) AS SL
                FROM [PhongHopKhongGiay].[dbo].[CT_tblPhongHop]
                WHERE TenPhongHop = N'{tenPhongHop}'
            """
            db.set_sql(sql_check)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            if rows and rows[0].SL > 0:
                return -2  # trùng tên phòng họp

            sql_insert = f"""
                INSERT INTO [PhongHopKhongGiay].[dbo].[CT_tblPhongHop]
                (
                    TenPhongHop, TrangThai,
                    NguoiTao, NgayTao,
                    NguoiCapNhat, NgayCapNhat
                )
                VALUES
                (
                    N'{tenPhongHop}', {tt},
                    N'{nguoiTao}', '{ngayTao}',
                    N'{nguoiCapNhat}', '{ngayCapNhat}'
                )
            """

            db.set_sql(sql_insert)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi khi thêm phòng họp:", str(ex))
            return -1

    # ================= DANH SÁCH PHÒNG HỌP =================
    def dsPhongHop(self):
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

            sql = """
                SELECT
                    Id, TenPhongHop, TrangThai,
                    NgayTao, NguoiTao,
                    NgayCapNhat, NguoiCapNhat
                FROM [PhongHopKhongGiay].[dbo].[CT_tblPhongHop]
                ORDER BY NgayTao DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()
            return rows

        except Exception as ex:
            print("Lỗi lấy danh sách phòng họp:", str(ex))
            return []

    # ================= THÔNG TIN PHÒNG HỌP =================
    def thongTinPhongHop(self, id):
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
                SELECT
                    Id, TenPhongHop, TrangThai,
                    NgayTao, NguoiTao,
                    NgayCapNhat, NguoiCapNhat
                FROM [PhongHopKhongGiay].[dbo].[CT_tblPhongHop]
                WHERE Id = {id}
            """

            db.set_sql(sql)
            db.connect()
            row = db.fetchone()
            db.deconnect()

            if not row:
                return None

            return {
                "Id": row[0],
                "TenPhongHop": row[1],
                "TrangThai": 1 if row[2] in (1, True) else 0,
                "NgayTao": row[3],
                "NguoiTao": row[4],
                "NgayCapNhat": row[5],
                "NguoiCapNhat": row[6],
            }

        except Exception as ex:
            print("Lỗi lấy thông tin phòng họp:", str(ex))
            return None

    # ================= CẬP NHẬT PHÒNG HỌP =================
    def capNhatPhongHop(
        self,
        id,
        tenPhongHopMoi,
        trangThaiMoi,
        nguoiCapNhat=None
    ):
        try:
            if not tenPhongHopMoi:
                raise Exception("Tên phòng họp không được để trống")

            if not nguoiCapNhat:
                nguoiCapNhat = "Hệ thống"

            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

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

            tenPhongHopMoi = tenPhongHopMoi.replace("'", "''")
            tt = 1 if trangThaiMoi else 0

            sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblPhongHop]
                SET TenPhongHop = N'{tenPhongHopMoi}',
                    TrangThai = {tt},
                    NgayCapNhat = '{ngayCapNhat}',
                    NguoiCapNhat = N'{nguoiCapNhat}'
                WHERE Id = {id}
            """

            db.set_sql(sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi cập nhật phòng họp:", str(ex))
            return -1

    # ================= XOÁ (ẨN) PHÒNG HỌP =================
    def xoaPhongHop(self, id):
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
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblPhongHop]
                SET TrangThai = 0
                WHERE Id = {id}
            """

            db.set_sql(sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi xóa phòng họp:", str(ex))
            return -1
