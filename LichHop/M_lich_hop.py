from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import *
from datetime import datetime
import json
from pathlib import Path
import os
from django.conf import settings
from django.core.mail import EmailMultiAlternatives

class M_lich_hop():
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

    def layEmailLanhDao(self):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            sql = """
                SELECT Email 
                FROM CT_tblNhanSu
                WHERE Email IS NOT NULL 
                AND Email <> ''
                AND VaiTro = N'giamdoc'
            """
            db.set_sql(sql)
            db.connect()
            data = db.fetchall()
            db.deconnect()

            return [row[0] for row in data] if data else []

        except Exception as ex:
            print("Lỗi khi lấy email lãnh đạo:", ex)
            return []

    def dsLichHop(self):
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
                    Id,
                    TieuDe,
                    DuongDan,
                    NguoiTao,
                    ThoiGianUpload,
                    TrangThaiGui,
                    is_important,
                    NhanSu,
                    is_delete,
                    NoiDung,
                    PhongBanThamDu,
                    SoLuongThamDu,
                    KhachMoiThamDu,
                    ChuTriCuocHop,
                    NgayHop,
                    PhongHop,
                    TrangThaiDuyet,
                    NguoiDuyet,
                    NguoiCapNhat,
                    NgayCapNhat,
                    NgayDuyet,
                    GioBatDau,
                    GioKetThuc,
                    FileBaoCao,
                    NguoiUpload,
                    NgayUploadFileBaoCao
                FROM CT_tblLichHop
                WHERE is_delete = 0
                ORDER BY NgayHop DESC, GioBatDau DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            columns = [col[0] for col in db.cursor.description]
            db.deconnect()

            return [dict(zip(columns, row)) for row in rows]

        except Exception as ex:
            print("Lỗi dsLichHop:", str(ex))
            return []
    
    def taoLichHop(
        self,
        TieuDe,
        NoiDung,
        PhongBanThamDu,
        NhanSuThamDu,
        KhachMoiThamDu,
        ChuTriCuocHop,
        NguoiTao,
        SoLuongThamDu,
        is_important=False,
        NgayHop=None,
        GioBatDau=None,
        GioKetThuc=None,
        PhongHop="",
        DuongDan="",
        TrangThaiGui=False,
        TrangThaiDuyet=0
    ):

        """
        Lưu lịch họp vào DB.
        - PhongBanThamDu: danh sách MaSoNhanSu của trưởng phòng
        - NhanSuThamDu: danh sách MaSoNhanSu của nhân sự chọn riêng
        - KhachMoiThamDu: chuỗi khách mời
        """

        dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
        security = Security()
        _pass = security.decrypt(settings.THEKEY, str.encode(dbConnect["password"]))

        db = database(
            dbConnect["server"],
            dbConnect["db"],
            dbConnect["username"],
            _pass
        )
        db.connect()

        try:
            # Chuyển list → chuỗi để lưu DB
            PhongBanThamDuStr = ",".join(PhongBanThamDu)
            NhanSuThamDuStr = ",".join(NhanSuThamDu)

            sql = f"""
                INSERT INTO CT_tblLichHop
                (
                    TieuDe, NoiDung,
                    PhongBanThamDu, NhanSu,
                    KhachMoiThamDu, ChuTriCuocHop,
                    NguoiTao, SoLuongThamDu, is_important, is_delete,
                    NgayHop, GioBatDau, GioKetThuc,
                    PhongHop, DuongDan,
                    TrangThaiGui, TrangThaiDuyet
                )
                VALUES
                (
                    N'{TieuDe}', N'{NoiDung}',
                    N'{PhongBanThamDuStr}', N'{NhanSuThamDuStr}',
                    N'{KhachMoiThamDu}', N'{ChuTriCuocHop}',
                    N'{NguoiTao}', {int(SoLuongThamDu)}, {int(is_important)}, 0,
                    '{NgayHop.strftime("%Y-%m-%d")}',
                    '{GioBatDau.strftime("%H:%M:%S")}',
                    '{GioKetThuc.strftime("%H:%M:%S")}',
                    N'{PhongHop}', N'{DuongDan}',
                    {int(TrangThaiGui)}, {int(TrangThaiDuyet)}
                )
            """
            db.set_sql(sql)
            db.execute()
            return True

        except Exception as ex:
            print("Lỗi tạo lịch họp:", ex)
            return False

        finally:
            db.deconnect()
    
    def chiTietLichHop(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(dbConnect["password"]))

            db = database(
                dbConnect["server"],
                dbConnect["db"],
                dbConnect["username"],
                _pass
            )

            sql = """
                SELECT
                    Id,
                    TieuDe,
                    DuongDan,
                    NguoiTao,
                    ThoiGianUpload,
                    TrangThaiGui,
                    is_important,
                    NhanSu,
                    NoiDung,
                    PhongBanThamDu,
                    SoLuongThamDu,
                    KhachMoiThamDu,
                    ChuTriCuocHop,
                    NgayHop,
                    PhongHop,
                    TrangThaiDuyet,
                    NguoiDuyet,
                    NguoiCapNhat,
                    NgayCapNhat,
                    NgayDuyet,
                    GioBatDau,
                    GioKetThuc,
                    LiDoTuChoi
                FROM CT_tblLichHop
                WHERE Id = ? AND is_delete = 0
            """

            db.connect()
            rows = db.fetchall_params(sql, (id,))
            db.deconnect()

            if not rows:
                return None

            row = rows[0]

            data = {
                "Id": row[0],
                "TieuDe": row[1],
                "DuongDan": row[2],
                "NguoiTao": row[3],
                "ThoiGianUpload": row[4],
                "TrangThaiGui": row[5],
                "is_important": row[6],

                "NhanSu": row[7],
                "NoiDung": row[8],
                "PhongBanThamDu": row[9],
                "SoLuongThamDu": row[10],
                "KhachMoiThamDu": row[11],
                "ChuTriCuocHop": row[12],

                "NgayHop": row[13].strftime("%Y-%m-%d") if row[13] else "",
                "PhongHop": row[14],

                "TrangThaiDuyet": row[15],
                "NguoiDuyet": row[16],
                "NguoiCapNhat": row[17],
                "NgayCapNhat": row[18].strftime("%Y-%m-%d") if row[18] else "",
                "NgayDuyet": row[19].strftime("%Y-%m-%d") if row[19] else "",

                "GioBatDau": row[20].strftime("%H:%M") if row[20] else "",
                "GioKetThuc": row[21].strftime("%H:%M") if row[21] else "",
                "LiDoTuChoi": row[22] or "",
            }

            # ===== MAP PHÒNG BAN (LƯU MÃ NHÂN SỰ) =====
            phongban_ten = []
            for ns_id in (data["PhongBanThamDu"] or "").split(","):
                ns_id = ns_id.strip()
                if not ns_id:
                    continue

                db.connect()
                r = db.fetchall_params(
                    "SELECT HoTen FROM CT_tblNhanSu WHERE MaSoNhanSu = ?",
                    (ns_id,)
                )
                db.deconnect()

                if r:
                    phongban_ten.append(r[0][0])

            data["PhongBanThamDuTen"] = ", ".join(phongban_ten)

            # ===== MAP NHÂN SỰ THAM DỰ =====
            nhansu_ten = []
            for ns_id in (data["NhanSu"] or "").split(","):
                ns_id = ns_id.strip()
                if not ns_id:
                    continue

                db.connect()
                r = db.fetchall_params(
                    "SELECT HoTen FROM CT_tblNhanSu WHERE MaSoNhanSu = ?",
                    (ns_id,)
                )
                db.deconnect()

                if r:
                    nhansu_ten.append(r[0][0])

            data["NhanSuTen"] = ", ".join(nhansu_ten)

            # ===== MAP CHỦ TRÌ CUỘC HỌP =====
            chutri_ten = []
            for ct_id in (data["ChuTriCuocHop"] or "").split(","):
                ct_id = ct_id.strip()
                if not ct_id:
                    continue

                db.connect()
                r = db.fetchall_params(
                    "SELECT HoTen FROM CT_tblNhanSu WHERE MaSoNhanSu = ?",
                    (ct_id,)
                )
                db.deconnect()

                if r:
                    chutri_ten.append(r[0][0])

            data["ChuTriCuocHopTen"] = ", ".join(chutri_ten)
            return data

        except Exception as ex:
            print("Lỗi khi lấy chi tiết lịch họp:", ex)
            return None

    def xoaLichHop(self, id):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblLichHop]
                SET [is_delete] = 1
                WHERE [Id] = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi khi xóa lịch họp:", str(ex))
            return -1
        
    def capNhatLichHop(
        self,
        id,
        tieuDeMoi,
        noiDungMoi,
        phongBanThamDuMoi=None,
        nhanSuMoi=None,
        duongDanMoi=None,
        chuTriMoi=None,
        phongHopMoi=None,
        khachMoiMoi=None,
        ngayHopMoi=None,
        gioBatDauMoi=None,
        gioKetThucMoi=None,
        isImportant=None,
        trangThaiGui=None,
        nguoiCapNhat=None,
        ngayCapNhat=None
        ):
        try:
            if not tieuDeMoi:
                raise Exception("Tiêu đề không được để trống")
            if not noiDungMoi:
                raise Exception("Nội dung không được để trống")

            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            if not dbConnect:
                raise Exception("Không tìm thấy cấu hình DB")

            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            # =====================================================
            # LẤY DỮ LIỆU CŨ (PHỤC VỤ LƯU LỊCH SỬ)
            # =====================================================
            sql_old = f"""
                SELECT
                    TieuDe, NoiDung, PhongBanThamDu, NhanSu, DuongDan,
                    ChuTriCuocHop, PhongHop, KhachMoiThamDu,
                    NgayHop, GioBatDau, GioKetThuc, is_important, TrangThaiGui
                FROM CT_tblLichHop
                WHERE Id = {id}
            """
            db.set_sql(sql_old)
            db.connect()
            row = db.fetchone()
            db.deconnect()

            if row:
                du_lieu_cu = {
                    "TieuDe": row[0],
                    "NoiDung": row[1],
                    "PhongBanThamDu": row[2],
                    "NhanSu": row[3],
                    "DuongDan": row[4],
                    "ChuTriCuocHop": row[5],
                    "PhongHop": row[6],
                    "KhachMoiThamDu": row[7],
                    "NgayHop": str(row[8]) if row[8] else None,
                    "GioBatDau": str(row[9]) if row[9] else None,
                    "GioKetThuc": str(row[10]) if row[10] else None,
                    "is_important": row[11],
                    "TrangThaiGui": row[12]
                }
            else:
                du_lieu_cu = None


            # Xử lý dữ liệu
            tieuDe_sql = tieuDeMoi.replace("'", "''")
            noiDung_sql = noiDungMoi.replace("'", "''")

            # Xử lý Phòng ban
            phongBan_sql = phongBanThamDuMoi.replace("'", "''") if phongBanThamDuMoi else None
            if phongBan_sql:
                phongBan_sql = f"N'{phongBan_sql}'"
            else:
                phongBan_sql = "NULL"

            # Xử lý Nhân sự
            nhanSu_sql = nhanSuMoi.replace("'", "''") if nhanSuMoi else None
            nhanSu_sql = f"N'{nhanSu_sql}'" if nhanSu_sql else "NULL"

            # Xử lý Đường dẫn file
            duongDan_sql = duongDanMoi.replace("'", "''") if duongDanMoi else None
            duongDan_sql = f"N'{duongDan_sql}'" if duongDan_sql else "NULL"

            # Xử lý Chủ trì
            chuTri_sql = chuTriMoi.replace("'", "''") if chuTriMoi else None
            chuTri_sql = f"N'{chuTri_sql}'" if chuTri_sql else "NULL"

            # Xử lý Phòng họp
            phongHop_sql = phongHopMoi.replace("'", "''") if phongHopMoi else None
            phongHop_sql = f"N'{phongHop_sql}'" if phongHop_sql else "NULL"

            # Xử lý Khách mời
            khachMoi_sql = khachMoiMoi.replace("'", "''") if khachMoiMoi else None
            khachMoi_sql = f"N'{khachMoi_sql}'" if khachMoi_sql else "NULL"

            # Xử lý Ngày và giờ
            ngayHop_sql = f"'{ngayHopMoi}'" if ngayHopMoi else "NULL"
            gioBatDau_sql = f"'{gioBatDauMoi}'" if gioBatDauMoi else "NULL"
            gioKetThuc_sql = f"'{gioKetThucMoi}'" if gioKetThucMoi else "NULL"

            # Mức độ và trạng thái gửi
            important_sql = 1 if isImportant else 0
            trangThaiGui_sql = 1 if trangThaiGui else 0


            if not ngayCapNhat:
                ngayCapNhat = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if not nguoiCapNhat:
                nguoiCapNhat = "Hệ thống"

            # Chuỗi SQL cập nhật
            chuoi_sql = f"""
                UPDATE [PhongHopKhongGiay].[dbo].[CT_tblLichHop]
                SET [TieuDe] = N'{tieuDe_sql}',
                    [NoiDung] = N'{noiDung_sql}',
                    [PhongBanThamDu] = {phongBan_sql},
                    [NhanSu] = {nhanSu_sql},
                    [DuongDan] = {duongDan_sql},
                    [ChuTriCuocHop] = {chuTri_sql},
                    [PhongHop] = {phongHop_sql},
                    [KhachMoiThamDu] = {khachMoi_sql},
                    [NgayHop] = {ngayHop_sql},
                    [GioBatDau] = {gioBatDau_sql},
                    [GioKetThuc] = {gioKetThuc_sql},
                    [is_important] = {important_sql},
                    [TrangThaiGui] = {trangThaiGui_sql},
                    [NgayCapNhat] = '{ngayCapNhat}',
                    [NguoiCapNhat] = N'{nguoiCapNhat}'
                WHERE [Id] = {id}
            """

            db.set_sql(chuoi_sql)
            db.connect()
            n = db.run()
            db.deconnect()

            # =====================================================
            # LƯU LỊCH SỬ CẬP NHẬT (CHỈ BỔ SUNG PHẦN NÀY)
            # =====================================================
            if n > 0 and du_lieu_cu:
                du_lieu_moi = {
                    "TieuDe": tieuDeMoi,
                    "NoiDung": noiDungMoi,
                    "PhongBanThamDu": phongBanThamDuMoi,
                    "NhanSu": nhanSuMoi,
                    "DuongDan": duongDanMoi,
                    "ChuTriCuocHop": chuTriMoi,
                    "PhongHop": phongHopMoi,
                    "KhachMoiThamDu": khachMoiMoi,
                    "NgayHop": ngayHopMoi,
                    "GioBatDau": gioBatDauMoi,
                    "GioKetThuc": gioKetThucMoi,
                    "is_important": important_sql,
                    "TrangThaiGui": trangThaiGui_sql
                }

                sql_lan = f"""
                    SELECT ISNULL(MAX(LanCapNhat), 0) + 1
                    FROM CT_tblLichSuCapNhatLichHop
                    WHERE LichHopId = {id}
                """
                db.set_sql(sql_lan)
                db.connect()
                lan_cap_nhat = db.fetchone()[0]
                db.deconnect()

                sql_log = f"""
                    INSERT INTO CT_tblLichSuCapNhatLichHop (
                        LichHopId,
                        LanCapNhat,
                        NoiDungThayDoi,
                        DuLieuCu,
                        DuLieuMoi,
                        NguoiCapNhat
                    )
                    VALUES (
                        {id},
                        {lan_cap_nhat},
                        N'Cập nhật lịch họp',
                        N'{json.dumps(du_lieu_cu, ensure_ascii=False)}',
                        N'{json.dumps(du_lieu_moi, ensure_ascii=False)}',
                        N'{nguoiCapNhat}'
                    )
                """
                db.set_sql(sql_log)
                db.connect()
                db.run()
                db.deconnect()

            return n
        except Exception as ex:
            print("Lỗi khi cập nhật lịch họp:", str(ex))
            return -1
        
    def layLichSuCapNhat(self, id_lich_hop):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            sql = f"""
                SELECT
                    Id,
                    LichHopId,
                    LanCapNhat,
                    NoiDungThayDoi,
                    DuLieuCu,
                    DuLieuMoi,
                    NguoiCapNhat,
                    FORMAT(ThoiGianCapNhat, 'dd/MM/yyyy HH:mm') AS ThoiGianCapNhat
                FROM CT_tblLichSuCapNhatLichHop
                WHERE LichHopId = {int(id_lich_hop)}
                ORDER BY LanCapNhat DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            ds = []
            for r in rows:
                ds.append({
                    "Id": r[0],
                    "LichHopId": r[1],
                    "LanCapNhat": r[2],
                    "NoiDungThayDoi": r[3],
                    "DuLieuCu": r[4],
                    "DuLieuMoi": r[5],
                    "NguoiCapNhat": r[6],
                    "ThoiGianCapNhat": r[7],
                })

            return ds

        except Exception as ex:
            print("Lỗi khi lấy lịch sử cập nhật lịch họp:", str(ex))
            return []
        
    def uploadFileBaoCao(self, meeting_id, duong_dan_file_bao_cao, nguoiUpload=None, thoiGianUpload=None):
        try:
            if not nguoiUpload:
                nguoiUpload = "admin"

            if not thoiGianUpload:
                thoiGianUpload = datetime.now()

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

            db.connect()

            sql = """
                UPDATE CT_tblLichHop
                SET 
                    FileBaoCao = ?,
                    NguoiUpload = ?,
                    NgayUploadFileBaoCao = ?
                WHERE Id = ?
            """

            params = (
                duong_dan_file_bao_cao,   # NVARCHAR
                nguoiUpload,              # NVARCHAR
                thoiGianUpload,            # DATETIME (pyodbc xử lý OK)
                int(meeting_id)            # INT
            )

            rowcount = db.execute_params(sql, params)
            db.deconnect()

            return rowcount > 0

        except Exception as ex:
            print("Lỗi upload file báo cáo:", ex)
            return False
        
    def dsLichHopChoDuyet(self):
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
                    Id,
                    TieuDe,
                    NoiDung,
                    PhongBanThamDu,
                    NhanSu,
                    KhachMoiThamDu,
                    ChuTriCuocHop,
                    NguoiTao,
                    SoLuongThamDu,
                    is_important,
                    GioBatDau,
                    GioKetThuc,
                    NgayHop,
                    PhongHop,
                    DuongDan,
                    TrangThaiGui,
                    TrangThaiDuyet
                FROM CT_tblLichHop
                WHERE is_delete = 0 AND TrangThaiDuyet = 0
                ORDER BY NgayHop DESC, GioBatDau DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            columns = [col[0] for col in db.cursor.description]
            db.deconnect()

            ds = [dict(zip(columns, row)) for row in rows]

            # ===== MAP TÊN =====
            for item in ds:

                # ---- PHÒNG BAN ----
                pb_ids = (item.get("PhongBanThamDu") or "").split(",")
                pb_ten = []

                for pb_id in pb_ids:
                    pb_id = pb_id.strip()
                    if pb_id:
                        db.connect()
                        r = db.fetchall_params(
                            "SELECT TenPhongBan FROM CT_tblPhongBan WHERE MaSoPhongBan = ?",
                            (pb_id,)
                        )
                        db.deconnect()
                        if r:
                            pb_ten.append(r[0][0])

                item["PhongBanTen"] = ", ".join(pb_ten)

                # ---- NHÂN SỰ ----
                ns_ids = (item.get("NhanSu") or "").split(",")
                ns_ten = []

                for ns_id in ns_ids:
                    ns_id = ns_id.strip()
                    if ns_id:
                        db.connect()
                        r = db.fetchall_params(
                            "SELECT HoTen FROM CT_tblNhanSu WHERE MaSoNhanSu = ?",
                            (ns_id,)
                        )
                        db.deconnect()
                        if r:
                            ns_ten.append(r[0][0])

                item["NhanSuTen"] = ", ".join(ns_ten)

                # ---- CHỦ TRÌ ----
                chu_tri = item.get("ChuTriCuocHop")
                if chu_tri:
                    db.connect()
                    r = db.fetchall_params(
                        "SELECT HoTen FROM CT_tblNhanSu WHERE MaSoNhanSu = ?",
                        (chu_tri,)
                    )
                    db.deconnect()
                    item["ChuTriCuocHopTen"] = r[0][0] if r else ""
                else:
                    item["ChuTriCuocHopTen"] = ""

            return ds

        except Exception as ex:
            print("Lỗi khi lấy danh sách lịch họp:", ex)
            return []

    def capNhatTrangThaiDuyetLichHop(self, id, trang_thai_duyet, nguoi_duyet):
        try:
            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            ngayDuyet = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            sql = f"""
                UPDATE CT_tblLichHop
                SET TrangThaiDuyet = {int(trang_thai_duyet)}, NguoiDuyet = N'{nguoi_duyet}', NgayDuyet = '{ngayDuyet}'
                WHERE Id = {int(id)}
            """

            db.set_sql(sql)
            db.connect()
            n = db.run()
            db.deconnect()
            return n

        except Exception as ex:
            print("Lỗi khi cập nhật trạng thái duyệt lịch họp:", str(ex))
            return -1
        
    def dsLichHopDaDuyet(self):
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
                    Id,
                    TieuDe,
                    NoiDung,
                    PhongBanThamDu,
                    NhanSu,
                    KhachMoiThamDu,
                    ChuTriCuocHop,
                    NguoiTao,
                    SoLuongThamDu,
                    is_important,
                    GioBatDau,
                    GioKetThuc,
                    NgayHop,
                    PhongHop,
                    DuongDan,
                    TrangThaiGui,
                    TrangThaiDuyet,
                    NguoiDuyet,
                    NgayDuyet
                FROM CT_tblLichHop
                WHERE is_delete = 0
                AND TrangThaiDuyet = 1
                ORDER BY NgayHop DESC, GioBatDau DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            columns = [col[0] for col in db.cursor.description]
            db.deconnect()

            return [dict(zip(columns, row)) for row in rows]

        except Exception as ex:
            print("Lỗi dsLichHopDaDuyet:", str(ex))
            return []

    def tu_choi_lich_hop(self, id, nguoi_tu_choi, ly_do):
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

            ngayTuChoi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # tránh lỗi dấu '
            ly_do = ly_do.replace("'", "''")
            nguoi_tu_choi = nguoi_tu_choi.replace("'", "''")

            sql = f"""
            UPDATE CT_tblLichHop
            SET 
                TrangThaiDuyet = 2,
                NguoiDuyet = N'{nguoi_tu_choi}',
                NgayDuyet = '{ngayTuChoi}',
                LiDoTuChoi = N'{ly_do}'
            WHERE Id = {int(id)}
            """

            db.set_sql(sql)
            db.connect()
            n = db.run()
            db.deconnect()

            return n

        except Exception as ex:
            print("Lỗi khi từ chối lịch họp:", str(ex))
            return -1
        
    def dsLichHopBiTuChoi(self):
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
                    Id,
                    TieuDe,
                    NoiDung,
                    PhongBanThamDu,
                    NhanSu,
                    KhachMoiThamDu,
                    ChuTriCuocHop,
                    NguoiTao,
                    SoLuongThamDu,
                    is_important,
                    GioBatDau,
                    GioKetThuc,
                    NgayHop,
                    PhongHop,
                    DuongDan,
                    TrangThaiGui,
                    TrangThaiDuyet,
                    NguoiDuyet,
                    NgayDuyet,
                    LiDoTuChoi
                FROM CT_tblLichHop
                WHERE is_delete = 0
                AND TrangThaiDuyet = 2
                ORDER BY NgayHop DESC, GioBatDau DESC
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            columns = [col[0] for col in db.cursor.description]
            db.deconnect()

            return [dict(zip(columns, row)) for row in rows]

        except Exception as ex:
            print("Lỗi dsLichHopBiTuChoi:", str(ex))
            return []

    def dsLichHopTheoNguoiDung(
        self,
        ma_nhan_su,
        ma_phong_ban,
        chi_lay_da_duyet=True
    ):
        try:
            print("=== dsLichHopTheoNguoiDung START ===")
            print("Ma nhan su:", ma_nhan_su)
            print("Ma phong ban:", ma_phong_ban)

            # =============================
            # CONNECT DB
            # =============================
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

            dieu_kien_duyet = "AND LH.TrangThaiDuyet = 1" if chi_lay_da_duyet else ""

            # =============================
            # SQL (JOIN AN TOÀN – FIX DATA CŨ)
            # =============================
            sql = f"""
                SELECT
                    LH.Id,
                    LH.TieuDe,
                    LH.NoiDung,
                    LH.NgayHop,
                    LH.GioBatDau,
                    LH.GioKetThuc,
                    LH.PhongHop,
                    LH.DuongDan,
                    LH.is_important,

                    LH.FileBaoCao,
                    LH.NguoiUpload,
                    LH.NgayUploadFileBaoCao,

                    NS.HoTen        AS TenNguoiUpload,
                    PB.TenPhongBan  AS TenPhongBanUpload

                FROM CT_tblLichHop LH

                LEFT JOIN CT_tblNhanSu NS
                    ON (
                        LH.NguoiUpload = NS.MaSoNhanSu
                        OR LH.NguoiUpload = NS.HoTen
                    )

                LEFT JOIN CT_tblPhongBan PB
                    ON NS.MaSoPhongBan = PB.MaSoPhongBan

                WHERE LH.is_delete = 0
                {dieu_kien_duyet}
                AND ',' + LH.NhanSu + ',' LIKE '%,{ma_nhan_su},%'

                ORDER BY LH.NgayHop, LH.GioBatDau, LH.GioKetThuc
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()


            # =============================
            # BUILD DATA
            # =============================
            ds = []
            for idx, r in enumerate(rows, start=1):

                if r[9]:
                    print("---- FILE BAO CAO ----")
                    print("Row:", idx)
                    print("LichHop ID:", r[0])
                    print("FileBaoCao:", r[9])
                    print("NguoiUpload (Raw):", r[10])
                    print("TenNguoiUpload:", r[12])
                    print("TenPhongBanUpload:", r[13])
                    print("NgayUpload:", r[11])
                    print("----------------------")

                start_dt = datetime.combine(
                    r[3].date() if hasattr(r[3], "date") else r[3],
                    r[4].time() if hasattr(r[4], "time") else r[4]
                )

                ds.append({
                    # Cuộc họp
                    "id": r[0],
                    "title": r[1],
                    "description": r[2],
                    "start": start_dt,
                    "phong_hop": r[6],
                    "file": r[7],
                    "important": bool(r[8]),

                    # File báo cáo
                    "file_bao_cao": r[9],
                    "nguoi_upload_bao_cao": r[10],
                    "ngay_upload_bao_cao": (
                        r[11].strftime("%Y-%m-%d %H:%M")
                        if r[11] else ""
                    ),

                    # Người upload & phòng ban
                    "ten_nguoi_upload": r[12] or "",
                    "phong_ban_file_bao_cao": r[13] or "",
                })

            print("=== dsLichHopTheoNguoiDung END ===")
            return ds

        except Exception as ex:
            print("LỖI dsLichHopTheoNguoiDung:", ex)
            return []

    def luu_file(self, file_obj, allowed_ext=None):
        """Lưu file vào media/tai_lieu_attach/, trả về đường dẫn tương đối."""
        ext = os.path.splitext(file_obj.name)[1].lower()
        if allowed_ext is None:
            allowed_ext = {'.pdf'}
        if ext not in allowed_ext:
            raise ValueError(f"Loại file '{ext}' không được phép")
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file_obj.name}"
        path = os.path.join('tai_lieu_attach', filename)
        full_path = os.path.join(settings.MEDIA_ROOT, path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'wb+') as f:
            for chunk in file_obj.chunks():
                f.write(chunk)
        return path

    def luuThongBaoVaoDB(
        self,
        nguoi_gui,
        nguoi_nhan,
        tieu_de,
        noi_dung_html,
        duong_dan="",
        chu_tri_cuoc_hop=""
    ):
        try:
            # ===== KẾT NỐI DB =====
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
            db.connect()

            # ===== CHUẨN HÓA DỮ LIỆU =====
            nhan_su = (
                ",".join(nguoi_nhan) if isinstance(nguoi_nhan, list)
                else str(nguoi_nhan)
            ).replace("'", "''")

            tieu_de = str(tieu_de).replace("'", "''")
            noi_dung_html = str(noi_dung_html).replace("'", "''")
            nguoi_gui = str(nguoi_gui).replace("'", "''")
            duong_dan = str(duong_dan).replace("'", "''")
            chu_tri_cuoc_hop = str(chu_tri_cuoc_hop).replace("'", "''")

            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # ===== INSERT =====
            sql = f"""
                INSERT INTO CT_tblThongBaoLichHop
                (
                    TieuDe,
                    NoiDung,
                    NguoiTao,
                    DuongDan,
                    ChuTriCuocHop,
                    NhanSu,
                    NgayGui
                )
                OUTPUT INSERTED.Id
                VALUES
                (
                    N'{tieu_de}',
                    N'{noi_dung_html}',
                    N'{nguoi_gui}',
                    N'{duong_dan}',
                    N'{chu_tri_cuoc_hop}',
                    N'{nhan_su}',
                    '{now}'
                )
            """

            db.set_sql(sql)
            row = db.execute_return()
            db.deconnect()

            return row[0] if row else None

        except Exception as ex:
            print("Lỗi lưu thông báo lịch họp:", ex)
            return None

    def guiThongBaoLichHop(
        self,
        nguoi_gui_ten,
        tieu_de,
        noi_dung_html,
        ds_email,
        file_obj=None,
        duong_dan_file=None,
    ):
        try:
            if not ds_email:
                raise Exception("Danh sách email rỗng")

            # ===== XỬ LÝ FILE =====
            file_data = None
            file_name = None
            tep_luu = ""

            if file_obj:
                tep_luu = self.luu_file(file_obj)
                file_obj.seek(0)
                file_data = file_obj.read()
                file_name = file_obj.name

            elif duong_dan_file:
                tep_luu = duong_dan_file
                full_path = os.path.join(settings.MEDIA_ROOT, duong_dan_file)

                if os.path.exists(full_path):
                    with open(full_path, "rb") as f:
                        file_data = f.read()
                    file_name = os.path.basename(duong_dan_file)

            # ===== GỬI EMAIL =====
            ds_email = list(set(ds_email))  # chống trùng

            for email_nhan in ds_email:
                msg = EmailMultiAlternatives(
                    subject=tieu_de,
                    body="Trình duyệt không hỗ trợ HTML.",
                    from_email=str(nguoi_gui_ten),
                    to=[email_nhan],
                )

                msg.attach_alternative(noi_dung_html, "text/html")

                if file_data and file_name:
                    msg.attach(file_name, file_data)

                msg.send(fail_silently=False)

                print(f"✅ Đã gửi: {email_nhan}")

            # ===== LƯU DB =====
            last_id = self.luuThongBaoVaoDB(
                nguoi_gui=nguoi_gui_ten,
                nguoi_nhan=",".join(ds_email),
                tieu_de=tieu_de,
                noi_dung_html=noi_dung_html,
                duong_dan=tep_luu,
                chu_tri_cuoc_hop=None
            )

            return last_id

        except Exception as ex:
            print("❌ Lỗi gửi mail:", ex)
            return None

    def layTenNhanSuTheoEmail(self, emails):
        """
        Trả về dict {email: HoTen}
        """
        try:
            if not emails:
                return {}

            # Chuyển list email thành chuỗi IN()
            email_list_str = ",".join([f"'{e}'" for e in emails])

            dbConnect = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
            token = dbConnect["password"]
            security = Security()
            _pass = security.decrypt(settings.THEKEY, str.encode(token))
            db = database(dbConnect["server"], dbConnect["db"], dbConnect["username"], _pass)

            sql = f"""
                SELECT Email, HoTen
                FROM CT_tblNhanSu
                WHERE Email IN ({email_list_str})
            """

            db.set_sql(sql)
            db.connect()
            rows = db.fetchall()
            db.deconnect()

            if not rows:
                return {}

            return {r[0]: r[1] for r in rows}

        except Exception as ex:
            print("Lỗi lấy tên nhân sự theo email:", ex)
            return {}

    
