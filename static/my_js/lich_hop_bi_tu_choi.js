(function ($) {
    $(document).ready(function () {
        function updateTrangThai(id, trang_thai) {
            $.ajax({
                url: "/lich-hop/cap-nhat-trang-thai-duyet/",
                type: "POST",
                data: {
                    id: id,
                    trang_thai: trang_thai,
                    csrfmiddlewaretoken: csrf_token
                },
                success: function (res) {
                    if (res.status === "success") {
                        if (trang_thai === "1") {
                            alert("Duyệt lịch họp thành công!");
                        } else if (trang_thai === "2") {
                            alert("Đã từ chối lịch họp!");
                        }
                        location.reload();
                    } else {
                        alert(res.message || "Có lỗi xảy ra");
                    }
                },
                error: function () {
                    alert("Lỗi hệ thống");
                }
            });
        }

        // ============================
        // BIẾN TOÀN CỤC
        // ============================
        let CURRENT_LICH_HOP = null;

        // ============================
        // HELPER FORMAT DATE dd-MM-yyyy
        // ============================
        function formatDateDMY(dateStr) {
            if (!dateStr) return "";
            const date = new Date(dateStr);
            if (isNaN(date)) return "";

            const d = String(date.getDate()).padStart(2, '0');
            const m = String(date.getMonth() + 1).padStart(2, '0');
            const y = date.getFullYear();

            return `${d}-${m}-${y}`;
        }

        // ============================
        // XEM CHI TIẾT LỊCH HỌP ĐÃ DUYỆT
        // ============================
        $(document).on("click", ".btnEdit", function () {

            let id = $(this).data("id");
            if (!id) return;

            $.ajax({
                type: "GET",
                url: `/lich-hop/chi-tiet-lich-hop/${id}/`,
                success: function (res) {

                    if (!res.success || !res.data) {
                        alert(res.message || "Không tìm thấy dữ liệu");
                        return;
                    }

                    let data = res.data;
                    CURRENT_LICH_HOP = data;
                    console.log("Chi tiết lịch họp:", data);

                    // ===== THÔNG TIN CƠ BẢN =====
                    $("#edit_TieuDe").val(data.TieuDe || "");
                    $("#edit_NoiDung").val(data.NoiDung || "");

                    // NGÀY / GIỜ
                    $("#edit_NgayHop").val(formatDateDMY(data.NgayHop));
                    $("#edit_GioBatDau").val(data.GioBatDau || "");
                    $("#edit_GioKetThuc").val(data.GioKetThuc || "");
                    $("#edit_NgayDuyet").val(formatDateDMY(data.NgayDuyet));

                    // ===== KHÁC =====
                    $("#edit_ChuTriCuocHop").val(data.ChuTriCuocHop || "");
                    $("#edit_PhongHop").val(data.PhongHop || "");
                    $("#edit_KhachMoiThamDu").val(data.KhachMoiThamDu || "");
                    $("#edit_NguoiDuyet").val(data.NguoiDuyet || "");
                    $("#edit_LiDoTuChoi").val(data.LiDoTuChoi || "");
                    // ===== MỨC ĐỘ =====
                    $("#edit_MucDo").val(
                        data.is_important ? "Quan trọng" : "Thường"
                    );

                    // ===== TRẠNG THÁI GỬI =====
                    $("#edit_TrangThaiGuiText").val(
                        data.TrangThaiGui ? "Cho phép" : "Không cho phép"
                    );

                    // ===== PHÒNG BAN =====
                    $("#edit_PhongBanThamDu").val(
                        data.PhongBanThamDuTen || ""
                    );

                    // ===== NHÂN SỰ =====
                    $("#edit_NhanSu").val(
                        data.NhanSuTen || ""
                    );

                    // ===== FILE ĐÍNH KÈM =====
                    if (data.DuongDan) {
                        $("#edit_DuongDanHienThi").val(data.DuongDan);
                        $("#btnXemFile")
                            .attr("href", `/media/${data.DuongDan}`)
                            .removeClass("disabled");
                    } else {
                        $("#edit_DuongDanHienThi").val("Không có file đính kèm");
                        $("#btnXemFile")
                            .attr("href", "javascript:void(0)")
                            .addClass("disabled");
                    }

                    // ===== MỞ MODAL =====
                    $("#capNhatModalToggle").modal("show");
                },
                error: function () {
                    alert("Lỗi tải dữ liệu chi tiết");
                }
            });
        });

        // ================================
        // SUBMIT DUYỆT LẠI LỊCH HỌP
        // ================================
        $(document).on("click", "#btnDuyetLai", function () {

            if (!CURRENT_LICH_HOP) {
                alert("Không xác định lịch họp.");
                return;
            }

            let id = CURRENT_LICH_HOP.Id;

            // Hỏi xác nhận
            if (!confirm("Bạn có chắc chắn muốn duyệt lại lịch họp này không?")) {
                return;
            }

            // Cập nhật trạng thái = 1 (Đã duyệt)
            updateTrangThai(id, "1");

        });
    });
})(jQuery);
