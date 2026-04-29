from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from datetime import datetime
import json, bcrypt
from pathlib import Path
import os
from django.conf import settings
import unicodedata
import re
from django.http import JsonResponse

class M_permission():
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

    def dsPermission(self):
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
                    Id,
                    Name,
                    TrangThai,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat
                FROM CT_tblPermission
                WHERE TrangThai = 1
                ORDER BY NgayTao DESC
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách permission:", str(ex))
            return []
    
    def xoaPermission(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                UPDATE CT_tblPermission
                SET TrangThai = 0
                WHERE Id = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi xóa permission:", str(ex))
            return -1
        
    def thongTinPermission(self, id):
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
                    Id,
                    Name,
                    TrangThai,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat
                FROM CT_tblPermission
                WHERE Id = ?
            """

            db.connect()
            db.cursor.execute(chuoi_sql, (id,))
            row = db.cursor.fetchone()
            db.deconnect()

            if not row:
                return None

            return {
                "Id": row[0],
                "Name": row[1],
                "TrangThai": 1 if row[2] in (True, 1, "1") else 0,
                "NgayTao": row[3],
                "NguoiTao": row[4],
                "NgayCapNhat": row[5],
                "NguoiCapNhat": row[6],
            }

        except Exception as ex:
            print("Lỗi khi lấy thông tin permission:", str(ex))
            return None
        
    def capNhatPermission(
        self,
        id,
        nameMoi,
        trangThaiMoi,
        nguoiCapNhat=None,
    ):
        try:
            if not nameMoi:
                raise Exception("Tên quyền không được để trống")

            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            Name = nameMoi.replace("'", "''")

            tt = 1 if trangThaiMoi else 0
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nguoiCapNhat = nguoiCapNhat or "Hệ thống"

            chuoi_sql = f"""
                UPDATE CT_tblPermission
                SET Name = N'{Name}',
                    TrangThai = {tt},
                    NgayCapNhat = '{ngayCapNhat}',
                    NguoiCapNhat = N'{nguoiCapNhat}'
                WHERE Id = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi cập nhật permission:", str(ex))
            return -1
        
    def themPermission(
        self,
        name,
        trangThai=True,
        nguoiTao=None,
        nguoiCapNhat=None,
    ):
        try:
            nguoiTao = nguoiTao or "admin"
            nguoiCapNhat = nguoiCapNhat or nguoiTao

            ngayTao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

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

            def esc(val):
                if not val:
                    return None
                return str(val).replace("'", "''")

            name = esc(name)

            if not name:
                return -6

            # ===== CHECK TRÙNG =====
            sql_check = f"""
                SELECT COUNT(*)
                FROM CT_tblPermission
                WHERE LOWER(Name) = LOWER(N'{name}')
            """

            db.set_sql(sql_check)
            db.connect()
            row = db.fetchone()
            db.deconnect()

            if row and row[0] > 0:
                return -3

            tt = 1 if trangThai else 0

            # ===== INSERT =====
            sql_insert = f"""
            INSERT INTO CT_tblPermission
            (
                Name,
                TrangThai,
                NgayTao,
                NguoiTao,
                NgayCapNhat,
                NguoiCapNhat
            )
            VALUES
            (
                N'{name}',
                {tt},
                '{ngayTao}',
                N'{nguoiTao}',
                '{ngayCapNhat}',
                N'{nguoiCapNhat}'
            )
            """

            db.set_sql(sql_insert)
            db.connect()
            result = db.run()
            db.deconnect()

            return result

        except Exception as ex:
            print("Lỗi thêm Permission:", ex)
            return -1
    
   