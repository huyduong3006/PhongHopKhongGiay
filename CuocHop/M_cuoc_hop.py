from PhongHopKhongGiay.database import database
from PhongHopKhongGiay.security import Security
from pathlib import Path
import json, os
from django.conf import settings

class M_cuoc_hop():

    def DocFileCauHinh(self, key):
        BASE_DIR = Path(__file__).resolve().parent.parent
        path = os.path.join(BASE_DIR, "PhongHopKhongGiay", "db_config.json")
        with open(path, encoding="utf8") as f:
            return json.load(f).get(key)

    def _get_db(self):
        cfg = self.DocFileCauHinh("DB_PHONG_HOP_KHONG_GIAY")
        sec = Security()
        password = sec.decrypt(settings.THEKEY, str.encode(cfg["password"]))
        return database(cfg["server"], cfg["db"], cfg["username"], password)
    
    def taoCuocHop(self, lich_hop_id, duong_dan_cuoc_hop, nguoi_tao, is_notification):
        db = self._get_db()
        db.connect()

        try:
            check_sql = """
                SELECT COUNT(*)
                FROM CT_tblLichHop
                WHERE Id = ? AND TrangThaiDuyet = 1
            """
            db.cursor.execute(check_sql, (lich_hop_id,))
            count = db.cursor.fetchone()[0]

            if count == 0:
                raise Exception("Lịch họp không tồn tại hoặc chưa được duyệt")

            insert_sql = """
                INSERT INTO CT_tblCuocHop (
                    LichHopID,
                    NgayHop,
                    GioBatDau,
                    GioKetThuc,
                    DuongDanCuocHop,
                    TrangThai,
                    is_notification,
                    TrangThaiDiemDanh,   -- thêm dòng này
                    NgayTao,
                    NguoiTao
                )
                SELECT
                    Id,
                    NgayHop,
                    GioBatDau,
                    GioKetThuc,
                    ?,
                    1,
                    ?,
                    0,                  -- set mặc định = 0
                    GETDATE(),
                    ?
                FROM CT_tblLichHop
                WHERE Id = ? AND TrangThaiDuyet = 1
            """

            db.cursor.execute(insert_sql, (
                duong_dan_cuoc_hop,
                is_notification,
                nguoi_tao,
                lich_hop_id
            ))

            db.conn.commit()  

        except Exception as e:
            db.conn.rollback()
            raise e

        finally:
            db.deconnect()

    def getFullCuocHop(self, cuoc_hop_id):
        db = self._get_db()
        db.connect()

        sql = """
            SELECT 
                ch.*,
                lh.TieuDe,
                lh.DuongDan,
                lh.ChuTriCuocHop,
                lh.NhanSu
            FROM CT_tblCuocHop ch
            INNER JOIN CT_tblLichHop lh ON ch.LichHopID = lh.Id
            WHERE ch.Id = %s
        """ % cuoc_hop_id

        db.set_sql(sql)
        row = db.fetchone()

        if not row:
            db.deconnect()
            return None

        columns = [col[0] for col in db.cursor.description]
        data = dict(zip(columns, row))

        db.deconnect()
        return data
    
    def dsCuocHop(self):
        db = self._get_db()
        db.connect()

        sql = """
            SELECT 
                ch.Id AS CuocHopId,
                ch.LichHopID,
                lh.TieuDe,
                lh.NgayHop,
                lh.GioBatDau,
                lh.GioKetThuc,
                lh.PhongHop,
                lh.ChuTriCuocHop,
                lh.NhanSu,
                ch.TrangThai,
                ch.DuongDanCuocHop,
                ch.NgayTao
            FROM CT_tblCuocHop ch
            INNER JOIN CT_tblLichHop lh 
                ON ch.LichHopID = lh.Id
            WHERE lh.TrangThaiDuyet = 1
            AND lh.is_delete = 0
            ORDER BY lh.NgayHop DESC, lh.GioBatDau DESC
        """

        db.set_sql(sql)
        rows = db.fetchall()

        columns = [col[0] for col in db.cursor.description]
        data = [dict(zip(columns, row)) for row in rows]

        db.deconnect()
        return data
    
    def dsCuocHopTheoNguoiDung(self, nguoi_dung):
        db = self._get_db()
        db.connect()
        
    def luuDiemDanh(self, cuoc_hop_id, danh_sach_nhan_su, trang_thai, time_in=None, time_out=None):
        db = self._get_db()
        db.connect()

        try:
            # =========================
            # Chuẩn hóa dữ liệu
            # =========================
            ten_sql = ",".join([ten.replace("'", "''") for ten in danh_sach_nhan_su])

            time_in_sql = f"'{time_in.strftime('%Y-%m-%d %H:%M:%S')}'" if time_in else "GETDATE()"
            time_out_sql = f"'{time_out.strftime('%Y-%m-%d %H:%M:%S')}'" if time_out else "GETDATE()"

            # =========================
            # GỘP SQL (QUAN TRỌNG)
            # =========================
            sql = f"""
                BEGIN TRY

                    BEGIN TRAN

                    INSERT INTO CT_tblDiemDanh (
                        CuocHopID,  
                        TenNhanSu,
                        TrangThai,
                        ThoiGianDiemDanh,
                        ThoiGianVao,
                        ThoiGianRa
                    )
                    VALUES (
                        {cuoc_hop_id},
                        N'{ten_sql}',
                        {trang_thai},
                        GETDATE(),
                        {time_in_sql},
                        {time_out_sql}
                    )

                    UPDATE CT_tblCuocHop
                    SET TrangThaiDiemDanh = 1,
                        NgayCapNhat = GETDATE()
                    WHERE Id = {cuoc_hop_id}

                    COMMIT TRAN

                END TRY
                BEGIN CATCH
                    ROLLBACK TRAN
                    THROW
                END CATCH
            """

            db.set_sql(sql)
            result = db.execute()

            if not result:
                raise Exception("Lưu điểm danh thất bại")

        except Exception as e:
            print("SQL ERROR:", e)
            raise

        finally:
            db.deconnect()

    def dsCuocHopDaDiemDanh(self):
        db = self._get_db()
        db.connect()

        sql = """
            SELECT DISTINCT 
            ch.Id, 
            lh.TieuDe,
            lh.DuongDan,
            ch.NgayHop,
            ch.GioBatDau,
            ch.GioKetThuc,
            lh.NoiDung,

            -- Chủ trì (map email -> họ tên)
            ns_ct.HoTen AS ChuTriCuocHop,

            -- Danh sách nhân sự (gộp lại)
            STRING_AGG(ns.HoTen, ', ') AS NhanSu,

            lh.PhongHop

        FROM CT_tblDiemDanh dd
        INNER JOIN CT_tblCuocHop ch ON dd.CuocHopID = ch.Id
        INNER JOIN CT_tblLichHop lh ON ch.LichHopID = lh.Id

        -- JOIN chủ trì
        LEFT JOIN CT_tblNhanSu ns_ct 
            ON ns_ct.Email = lh.ChuTriCuocHop

        -- tách danh sách email
        OUTER APPLY STRING_SPLIT(lh.NhanSu, ',') s

        -- JOIN từng email -> họ tên
        LEFT JOIN CT_tblNhanSu ns 
            ON ns.Email = LTRIM(RTRIM(s.value))

        WHERE dd.TrangThai = 1

        GROUP BY 
            ch.Id, lh.TieuDe, lh.DuongDan,
            ch.NgayHop, ch.GioBatDau, ch.GioKetThuc,
            lh.NoiDung, ns_ct.HoTen, lh.PhongHop
        """

        db.set_sql(sql)
        rows = db.fetchall()

        data = [
            {
                "CuocHopId": row[0],
                "TieuDe": row[1],
                "DuongDan": row[2],
                "NgayHop": row[3],
                "GioBatDau": row[4],
                "GioKetThuc": row[5],
                "NoiDung": row[6],
                "ChuTriCuocHop": row[7],
                "NhanSu": row[8],
                "PhongHop": row[9]
            }
            for row in rows
        ]

        db.deconnect()
        return data
    
    def dsCuocHopChuaDiemDanh(self):
        db = self._get_db()
        db.connect()

        sql = """
            SELECT 
                ch.Id AS CuocHopId,
                ch.LichHopID,
                lh.TieuDe,
                ch.NgayHop,
                ch.GioBatDau,
                ch.GioKetThuc,
                lh.PhongHop,
                lh.ChuTriCuocHop,
                lh.NhanSu,
                ch.TrangThai,
                ch.TrangThaiDiemDanh,
                ch.DuongDanCuocHop,
                ch.NgayTao
            FROM CT_tblCuocHop ch
            INNER JOIN CT_tblLichHop lh 
                ON ch.LichHopID = lh.Id
            WHERE 
                ch.TrangThaiDiemDanh = 0
                AND lh.TrangThaiDuyet = 1
                AND lh.is_delete = 0
            ORDER BY 
                ch.NgayHop DESC, 
                ch.GioBatDau DESC
        """

        db.set_sql(sql)
        rows = db.fetchall()

        columns = [col[0] for col in db.cursor.description]
        data = [dict(zip(columns, row)) for row in rows]

        db.deconnect()
        return data

    def nhanSuCoMat(self, cuoc_hop_id):
        db = self._get_db()
        db.connect()

        sql = f"""
            SELECT TenNhanSu, ThoiGianVao, ThoiGianRa
            FROM CT_tblDiemDanh
            WHERE CuocHopID = {cuoc_hop_id} AND TrangThai = 1
        """

        db.set_sql(sql)
        rows = db.fetchall()
        db.deconnect()

        # ✅ chống None
        if rows is None:
            rows = []

        return [
            {
                "ten": row[0],
                "time_in": row[1].strftime("%Y-%m-%d %H:%M:%S") if row[1] else None,
                "time_out": row[2].strftime("%Y-%m-%d %H:%M:%S") if row[2] else None
            }
            for row in rows
        ]
    def getDanhSachNhanSu(self, lich_hop_id):
        db = self._get_db()
        db.connect()

        sql = f"""
            SELECT NhanSu
            FROM CT_tblLichHop
            WHERE Id = {lich_hop_id}
        """

        db.set_sql(sql)
        row = db.fetchone()
        db.deconnect()

        if not row:
            return []

        return [x.strip() for x in row[0].split(",")]
    
