(function ($) {
    $(document).ready(function () {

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

                    console.log("Lịch họp chi tiết:", CURRENT_LICH_HOP);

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
                        data.NhanSu || ""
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
        // MỞ MODAL GỬI THÔNG BÁO
        // ================================
        $(document).on("click", ".btnGuiThongBao", function () {

            let id = $(this).data("id");
            if (!id) {
                alert("Không xác định được lịch họp");
                return;
            }

            $.ajax({
                type: "GET",
                url: `/lich-hop/chi-tiet-lich-hop/${id}/`,
                success: function (res) {

                    if (!res.success || !res.data) {
                        alert(res.message || "Không tìm thấy dữ liệu lịch họp");
                        return;
                    }

                    let data = res.data;
                    CURRENT_LICH_HOP = data;
                    console.log("Dữ liệu lịch họp cho gửi thông báo:", data);
                    // RESET FORM
                    $("#formGuiThongBao")[0].reset();
                    $("#tb_lichhop_id").val(data.Id);
                    $("#tb_file_goc").addClass("d-none");
                    $("#tb_duong_dan_file").val("");

                    // CHỦ TRÌ
                    $("#tb_chu_tri").text(data.ChuTriCuocHop || "—");

                    // NHÂN SỰ
                    let nhanSuText = data.NhanSu || "";
                    $("#tb_ds_nhan_su").html("");

                    if (nhanSuText) {
                        [...new Set(
                            nhanSuText.split(",").map(x => x.trim()).filter(Boolean)
                        )].forEach(name => {
                            $("#tb_ds_nhan_su").append(
                                `<span class="badge badge-info mr-1 mb-1">${name}</span>`
                            );
                        });
                    } else {
                        $("#tb_ds_nhan_su").html("<span class='text-muted'>—</span>");
                    }

                    // FILE ĐÍNH KÈM
                    if (data.DuongDan) {
                        $("#tb_duong_dan_file").val(data.DuongDan);
                        $("#tb_file_link")
                            .attr("href", `/media/${data.DuongDan}`)
                            .text("Xem file đính kèm lịch họp");
                        $("#tb_file_goc").removeClass("d-none");
                    }

                    // TIÊU ĐỀ EMAIL
                    $("input[name='tieu_de']").val(
                        "Thông báo lịch họp: " + (data.TieuDe || "")
                    );

                    // NỘI DUNG EMAIL
                    $("textarea[name='noi_dung']").val(`
Kính gửi anh/chị,

Xin gửi đến anh/chị thông tin lịch họp đã được phê duyệt:

- Tiêu đề: ${data.TieuDe || "—"}
- Ngày họp: ${formatDateDMY(data.NgayHop)}
- Thời gian: ${data.GioBatDau || "—"} - ${data.GioKetThuc || "—"}
- Địa điểm: ${data.PhongHop || "—"}
- Chủ trì: ${data.ChuTriCuocHop || "—"}

Anh/chị vui lòng sắp xếp thời gian tham dự đầy đủ và đúng giờ.

Trân trọng.
                    `.trim());

                    $("#guiThongBaoModal").modal("show");
                },
                error: function () {
                    alert("Lỗi tải dữ liệu lịch họp");
                }
            });
        });

        // ================================
        // SUBMIT GỬI THÔNG BÁO
        // ================================
        $(document).on("click", "#btnSubmitGuiThongBao", function () {

            let form = document.getElementById("formGuiThongBao");
            let formData = new FormData(form);

            $.ajax({
                url: "/lich-hop/gui-thong-bao-lich-hop/",
                type: "POST",
                data: formData,
                processData: false,
                contentType: false,
                headers: { "X-CSRFToken": csrf_token },
                beforeSend: function () {
                    $("#btnSubmitGuiThongBao")
                        .prop("disabled", true)
                        .html('<i class="la la-spinner la-spin"></i> Đang gửi...');
                },
                success: function (res) {
                    if (res.success) {
                        alert("✅ Gửi thông báo thành công!");
                        $("#guiThongBaoModal").modal("hide");
                    } else {
                        alert("❌ " + res.message);
                    }
                },
                error: function () {
                    alert("❌ Lỗi hệ thống");
                },
                complete: function () {
                    $("#btnSubmitGuiThongBao")
                        .prop("disabled", false)
                        .html('<i class="la la-paper-plane"></i> Gửi thông báo');
                }
            });
        });

    });
})(jQuery);
