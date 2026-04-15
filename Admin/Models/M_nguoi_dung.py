from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from datetime import datetime
import json, bcrypt
from pathlib import Path
import os
from django.conf import settings
import unicodedata
import re

class M_nguoi_dung():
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

    def hash_password(self, plain_password):
        return bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def check_password(self, plain_password, hashed_password):
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

    def dsNguoiDung(self):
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
                    HoTen,
                    Email,
                    TrangThai,
                    TrangThaiKhoa,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat,
                    HinhAnh,
                    VaiTro
                FROM CT_tblNguoiDung
                WHERE TrangThai = 1
                ORDER BY NgayTao DESC
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách người dùng:", str(ex))
            return []
    
    def xoaNguoiDung(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                UPDATE CT_tblNguoiDung
                SET TrangThai = 0
                WHERE Id = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi xóa người dùng:", str(ex))
            return -1
        
    def thongTinNguoiDung(self, id):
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
                    HoTen,
                    Email,
                    TrangThai,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat,
                    HinhAnh,
                    VaiTro
                FROM CT_tblNguoiDung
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
                "HoTen": row[1],
                "Email": row[2],
                "TrangThai": 1 if row[3] in (True, 1, "1") else 0,
                "NgayTao": row[4],
                "NguoiTao": row[5],
                "NgayCapNhat": row[6],
                "NguoiCapNhat": row[7],
                "HinhAnh": row[8],
                "VaiTro": row[9],
            }

        except Exception as ex:
            print("Lỗi khi lấy thông tin người dùng:", str(ex))
            return None
        
    def capNhatNguoiDung(
        self,
        id,
        hoTenMoi,
        emailMoi,
        tenQuyenMoi,
        trangThaiMoi,
        nguoiCapNhat=None,
        hinhAnh=None,
        vaiTro=None,
        dienThoai=None,
    ):
        try:
            if not hoTenMoi:
                raise Exception("Họ tên không được để trống")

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

            # ===== ESCAPE =====
            hoTen = hoTenMoi.replace("'", "''")
            email = emailMoi.replace("'", "''") if emailMoi else None
            tenQuyen = tenQuyenMoi.replace("'", "''") if tenQuyenMoi else None
            vtro = vaiTro.replace("'", "''") if vaiTro else None
            dienThoai = dienThoai.replace("'", "''") if dienThoai else None

            # ✅ CHỈ UPDATE ẢNH KHI CÓ
            set_hinh_anh = f"HinhAnh = N'{hinhAnh}'," if hinhAnh else ""

            tt = 1 if trangThaiMoi else 0
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nguoiCapNhat = nguoiCapNhat or "Hệ thống"

            chuoi_sql = f"""
                UPDATE CT_tblNguoiDung
                SET HoTen = N'{hoTen}',
                    Email = {f"N'{email}'" if email else "NULL"},
                    VaiTro = {f"N'{vtro}'" if vtro else "NULL"},
                    TenQuyen = {f"N'{tenQuyen}'" if tenQuyen else "NULL"},
                    {set_hinh_anh}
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
            print("Lỗi khi cập nhật người dùng:", str(ex))
            return -1
        
    def themNguoiDung(
        self,
        hoTen,
        email=None,
        trangThai=True,
        nguoiTao=None,
        nguoiCapNhat=None,
        hinhAnh=None,
        password=None
    ):
        try:
            # ===== DEFAULT =====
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

            # ===== ESCAPE =====
            def esc(val):
                if not val:
                    return None
                return str(val).replace("'", "''")

            hoTen = esc(hoTen)
            email = esc(email)
            hinhAnh = esc(hinhAnh)

            if not hoTen:
                return -6  # thiếu tên

            # ===== CHECK EMAIL =====
            if email:
                # CHECK EMAIL (không phân biệt hoa thường)
                sql_check = f"""
                    SELECT COUNT(*)
                    FROM CT_tblNguoiDung
                    WHERE LOWER(Email) = LOWER(N'{email}')
                """
                
                db.set_sql(sql_check)
                db.connect()
                row = db.fetchone()
                db.deconnect()

                if row and row[0] > 0:
                    return -3  # trùng email

            # ===== ROLE AUTO =====
            vaiTro = "admin" 
            # ===== STATUS =====
            tt = 1 if trangThai else 0

            # ===== PASSWORD HASH =====
            password_hash = self.hash_password(password) if password else None

            # ===== INSERT =====
            sql_insert = f"""
            INSERT INTO CT_tblNguoiDung
            (
                HoTen,
                Email,
                TrangThai,
                NgayTao,
                NguoiTao,
                NgayCapNhat,
                NguoiCapNhat,
                HinhAnh,
                VaiTro,
                Password
            )
            VALUES
            (
                N'{hoTen}',
                {f"N'{email}'" if email else "NULL"},
                {tt},
                '{ngayTao}',
                N'{nguoiTao}',
                '{ngayCapNhat}',
                N'{nguoiCapNhat}',
                {f"N'{hinhAnh}'" if hinhAnh else "NULL"},
                {f"N'{vaiTro}'" if vaiTro else "NULL"},
                {f"N'{password_hash}'" if password_hash else "NULL"}
            )
            """

            db.set_sql(sql_insert)
            db.connect()
            result = db.run()
            db.deconnect()

            return result

        except Exception as ex:
            print("Lỗi thêm người dùng:", ex)
            return -1
        
    def dang_nhap(self, email, mat_khau):
        try:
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

            sql = """
                SELECT 
                    Id, HoTen, Email, TrangThai, TrangThaiKhoa,
                    NgayTao, NguoiTao, NgayCapNhat, NguoiCapNhat,
                    HinhAnh, VaiTro, Password, TenQuyen
                FROM CT_tblNguoiDung
                WHERE LOWER(Email) = LOWER(?)
            """

            db.connect()
            db.cursor.execute(sql, (email,))
            row = db.cursor.fetchone()
            db.deconnect()

            if not row:
                return {"success": False, "message": "Email không tồn tại"}

            (user_id, ho_ten, email_db, trang_thai, trang_thai_khoa,
            ngay_tao, nguoi_tao, ngay_cap_nhat, nguoi_cap_nhat,
            hinh_anh, vai_tro, password_hash, ten_quyen) = row

            # CHECK STATUS
            if int(trang_thai_khoa) == 1:
                return {"success": False, "message": "Tài khoản đã bị khóa"}

            # CHECK PASSWORD
            is_valid = False
            if password_hash:
                if str(password_hash).startswith("$2b$"):
                    is_valid = self.check_password(mat_khau, password_hash)
                else:
                    is_valid = (mat_khau == password_hash)

            if not is_valid:
                return {"success": False, "message": "Sai mật khẩu"}

            return {
                "success": True,
                "data": {
                    "Id": user_id,
                    "HoTen": ho_ten,
                    "Email": email_db,
                    "VaiTro": vai_tro,
                    "TenQuyen": ten_quyen,
                }
            }

        except Exception as ex:
            return {"success": False, "message": str(ex)}
    
    def reset_mat_khau(self, email, mat_khau_moi):
        try:
            # ===== CONNECT DB =====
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

            # ===== LẤY USER =====
            sql = """
                SELECT Id, HoTen, Email, TrangThai
                FROM CT_tblNguoiDung
                WHERE LOWER(Email) = LOWER(?)
            """

            db.connect()
            rows = db.fetchall_params(sql, (email,))
            db.deconnect()

            if not rows:
                return {"success": False, "message": "Người dùng không tồn tại"}

            user_id, ho_ten, email_db, trang_thai = rows[0]

            # ===== CHECK TRẠNG THÁI =====
            if str(trang_thai) not in ("1", "True", "true"):
                return {"success": False, "message": "Tài khoản đang bị khóa"}

            # ===== HASH PASSWORD =====
            mat_khau_hash = self.hash_password(mat_khau_moi)

            # ===== UPDATE PASSWORD =====
            sql_update = """
                UPDATE CT_tblNguoiDung
                SET Password = ?, NgayCapNhat = GETDATE()
                WHERE Id = ?
            """

            db.connect()
            n = db.execute_params(sql_update, (mat_khau_hash, user_id))
            db.deconnect()

            if n > 0:
                return {
                    "success": True,
                    "message": f"Reset mật khẩu thành công cho {email_db}"
                }
            else:
                return {
                    "success": False,
                    "message": "Không thể reset mật khẩu"
                }

        except Exception as ex:
            print("Lỗi khi reset mật khẩu:", ex)
            return {
                "success": False,
                "message": f"Lỗi hệ thống: {str(ex)}"
            }
        
    def layNhanSuTheoEmail(self, email):
        try:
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

            sql = """
                SELECT 
                    Id,
                    MaSoNhanSu,
                    HoTen,
                    Email,
                    DienThoai,
                    ChucVu,
                    TrangThai,
                    MaSoPhongBan,
                    HinhAnh,
                    VaiTro
                FROM CT_tblNhanSu
                WHERE LOWER(Email) = LOWER(?)
            """

            db.connect()
            db.cursor.execute(sql, (email,))
            row = db.cursor.fetchone()
            db.deconnect()

            if not row:
                return None

            return {
                "NhanSuId": row[0],
                "MaSoNhanSu": row[1],
                "HoTenNhanSu": row[2],
                "EmailNhanSu": row[3],
                "DienThoai": row[4],
                "ChucVu": row[5],
                "TrangThaiNhanSu": row[6],
                "MaSoPhongBan": row[7],
                "HinhAnhNhanSu": row[8],
                "VaiTroNhanSu": row[9],
            }

        except Exception as ex:
            print("Lỗi lấy nhân sự:", ex)
            return None
        
    def doi_mat_khau(self, id, mat_khau_cu, mat_khau_moi):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            _pass = Security().decrypt(settings.THEKEY, str.encode(dbConnect["password"]))

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            # 1. Lấy password
            sql = "SELECT Password FROM CT_tblNguoiDung WHERE Id = ?"

            db.connect()
            row = db.fetchall_params(sql, (id,))
            db.deconnect()

            if not row or not row[0][0]:
                return {"success": False, "message": "Người dùng không tồn tại"}

            password_hash = row[0][0]

            # 2. Check mật khẩu cũ
            if not self.check_password(mat_khau_cu, password_hash):
                return {"success": False, "message": "Mật khẩu cũ không đúng"}

            # 3. Hash mới
            new_hash = self.hash_password(mat_khau_moi)

            # 4. Update password
            sql_update = """
                UPDATE CT_tblNguoiDung
                SET Password = ?, NgayCapNhat = GETDATE()
                WHERE Id = ?
            """

            db.connect()
            n = db.execute_params(sql_update, (new_hash, id))
            db.deconnect()

            if n > 0:
                return {"success": True, "message": "Đổi mật khẩu thành công"}
            else:
                return {"success": False, "message": "Không thể cập nhật mật khẩu"}

        except Exception as ex:
            return {"success": False, "message": str(ex)}
        
    def khoaNguoiDung(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                UPDATE CT_tblNguoiDung
                SET TrangThaiKhoa = 1
                WHERE Id = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi khoá người dùng:", str(ex))
            return -1
        
    def moKhoaNguoiDung(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                UPDATE CT_tblNguoiDung
                SET TrangThaiKhoa = 0
                WHERE Id = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi mở khóa người dùng:", str(ex))
            return -1
        
    def capNhatVaiTro(self, email, vai_tro):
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

            # ===== VALIDATE =====
            if not email:
                return -1

            if vai_tro not in ["admin", "user"]:
                return -2

            # ===== UPDATE =====
            sql = """
                UPDATE CT_tblNguoiDung
                SET VaiTro = ?, NgayCapNhat = GETDATE()
                WHERE LOWER(Email) = LOWER(?)
            """

            db.connect()
            n = db.execute_params(sql, (vai_tro, email))
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi cập nhật vai trò:", str(ex))
            return -99
        
    def dsPhanQuyen(self):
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
                    TenQuyen,
                    TrangThai,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat
                FROM CT_tblPhanQuyen
                WHERE TrangThai = 1
                ORDER BY NgayTao DESC
            """

            db.set_sql(chuoi_sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            return rows

        except Exception as ex:
            print("Lỗi khi lấy danh sách phân quyền:", str(ex))
            return []
    
    def xoaPhanQuyen(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                UPDATE CT_tblPhanQuyen
                SET TrangThai = 0
                WHERE Id = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi xóa phân quyền:", str(ex))
            return -1
        
    def thongTinPhanQuyen(self, id):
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
                    TenQuyen,
                    TrangThai,
                    NgayTao,
                    NguoiTao,
                    NgayCapNhat,
                    NguoiCapNhat
                FROM CT_tblPhanQuyen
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
                "TenQuyen": row[1],
                "TrangThai": 1 if row[2] in (True, 1, "1") else 0,
                "NgayTao": row[3],
                "NguoiTao": row[4],
                "NgayCapNhat": row[5],
                "NguoiCapNhat": row[6],
            }

        except Exception as ex:
            print("Lỗi khi lấy thông tin phân quyền:", str(ex))
            return None
        
    def capNhatPhanQuyen(
        self,
        id,
        tenQuyenMoi,
        trangThaiMoi,
        nguoiCapNhat=None,
    ):
        try:
            if not tenQuyenMoi:
                raise Exception("Tên quyền không được để trống")

            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))

            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            tenQuyen = tenQuyenMoi.replace("'", "''")

            tt = 1 if trangThaiMoi else 0
            ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nguoiCapNhat = nguoiCapNhat or "Hệ thống"

            chuoi_sql = f"""
                UPDATE CT_tblPhanQuyen
                SET TenQuyen = N'{tenQuyen}',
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
            print("Lỗi khi cập nhật phân quyền:", str(ex))
            return -1
        
    def themPhanQuyen(
        self,
        tenQuyen,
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

            tenQuyen = esc(tenQuyen)

            if not tenQuyen:
                return -6

            # ===== CHECK TRÙNG =====
            sql_check = f"""
                SELECT COUNT(*)
                FROM CT_tblPhanQuyen
                WHERE LOWER(TenQuyen) = LOWER(N'{tenQuyen}')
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
            INSERT INTO CT_tblPhanQuyen
            (
                TenQuyen,
                TrangThai,
                NgayTao,
                NguoiTao,
                NgayCapNhat,
                NguoiCapNhat
            )
            VALUES
            (
                N'{tenQuyen}',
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
            print("Lỗi thêm phân quyền:", ex)
            return -1