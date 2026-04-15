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

        // DUYỆT
        $(document).on("click", ".btnDuyet", function () {
            let id = $(this).data("id");
            if (confirm("Bạn có chắc chắn DUYỆT lịch họp này?")) {
                updateTrangThai(id, "1");
            }
        });

        // TỪ CHỐI
        $(document).on("click", ".btnTuChoi", function () {
            let id = $(this).data("id");

            if (!id) {
                alert("Không xác định lịch họp");
                return;
            }

            $("#tc_lichhop_id").val(id);
            $("#tc_ly_do").val("");

            $("#modalTuChoiLichHop").modal("show");
        });

        $(document).on("click", "#btnXacNhanTuChoi", function () {

            let id = $("#tc_lichhop_id").val();
            let lyDo = $("#tc_ly_do").val().trim();

            if (!lyDo) {
                alert("Vui lòng nhập lý do từ chối");
                return;
            }

            if (!confirm("Bạn chắc chắn muốn từ chối lịch họp này?")) {
                return;
            }

            $.ajax({
                url: "/lich-hop/tu-choi-lich-hop/",
                type: "POST",
                data: {
                    id: id,
                    ly_do_tu_choi: lyDo
                },
                headers: {
                    "X-CSRFToken": csrf_token
                },
                success: function (res) {

                    if (res.status === "success") {

                        alert("Đã từ chối lịch họp");

                        $("#modalTuChoiLichHop").modal("hide");

                        location.reload();

                    } else {

                        alert(res.message || "Có lỗi xảy ra");
                    }
                },
                error: function () {
                    alert("Lỗi hệ thống");
                }
            });
        });

        // ============================
        // XÓA LỊCH HỌP
        // ============================
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa lịch họp này?")) return;

            $.ajax({
                url: `/lich-hop/xoa-lich-hop/${id}/`,
                type: "POST",
                data: { id: id, csrfmiddlewaretoken: csrf_token },
                success: function (res) {
                    alert(res.message);
                    if (res.success) location.reload();
                },
                error: function () {
                    alert("Có lỗi xảy ra, vui lòng thử lại!");
                }
            });
        });

        // ============================
        // CHỈNH SỬA LỊCH HỌP
        // ============================
        // helper chuẩn hóa giờ HH:mm
        function normalizeTime(t) {
            if (!t) return "";
            return t.length >= 5 ? t.substring(0, 5) : t;
        }

        // Chuyển "8 January, 2026" -> "2026-01-08"
        function convertDateToISO(dateStr) {
            if (!dateStr) return "";

            const d = new Date(dateStr);
            if (isNaN(d.getTime())) return "";

            const yyyy = d.getFullYear();
            const mm = String(d.getMonth() + 1).padStart(2, "0");
            const dd = String(d.getDate()).padStart(2, "0");

            return `${yyyy}-${mm}-${dd}`;
        }

        /* ============================
         * EDIT LỊCH HỌP
         * ============================ */
        $(document).on("click", ".btnEdit", function () {

            let id = $(this).data("id");
            $("#formCapNhatLichHop").attr("data-id", id);

            $.ajax({
                type: "GET",
                url: `/lich-hop/chi-tiet-lich-hop/${id}/`,
                success: function (res) {

                    if (!res.success) {
                        alert(res.message || "Không tìm thấy dữ liệu");
                        return;
                    }

                    let data = res.data;
                    console.log("Chi tiết lịch họp:", data);
                    // Destroy clockpicker cũ
                    $('.clockpicker').clockpicker('remove');

                    // Set value
                    $("#edit_TieuDe").val(data.TieuDe || "");
                    $("#edit_NoiDung").val(data.NoiDung || "");
                    $("#edit_PhongHop").val(data.PhongHop || "");
                    $("#edit_KhachMoiThamDu").val(data.KhachMoiThamDu || "");
                    $("#edit_ChuTriCuocHop").val(data.ChuTriCuocHop || "");

                    $("#edit_NgayHop").val(data.NgayHop || "");

                    $("#edit_GioBatDau").val(normalizeTime(data.GioBatDau));
                    $("#edit_GioKetThuc").val(normalizeTime(data.GioKetThuc));

                    $("#edit_is_important").val(data.is_important ? 1 : 0);
                    $("#edit_TrangThaiGui").val(data.TrangThaiGui ? 1 : 0);

                    $("#edit_PhongBanThamDuText").val(data.PhongBanThamDuTen || "");
                    $("#edit_PhongBanThamDu").val(data.PhongBanThamDu || "");

                    // ===== NHÂN SỰ =====
                    $("#edit_NhanSuText").val(data.NhanSuTen || "");
                    $("#edit_NhanSu").val(data.NhanSu || "");
                    
                    $("#edit_DuongDan").val("");
                    $("#edit_DuongDanCu").val(data.DuongDan || "");
                    $("#edit_DuongDanName").text(
                        data.DuongDan ? `File hiện tại: ${data.DuongDan}` : "Chưa có file"
                    );

                    $("#capNhatModalToggle").modal("show");
                }
            });
        });

        /* ============================
         * INIT DATEPICKER + CLOCKPICKER
         * ============================ */
        $("#capNhatModalToggle")
            .off("shown.bs.modal.initpicker")
            .on("shown.bs.modal.initpicker", function () {

                $('.datepicker-default').datepicker({
                    format: "d MM, yyyy",
                    autoclose: true,
                    todayHighlight: true
                });

                $('.clockpicker').clockpicker({
                    autoclose: true,
                    placement: "bottom",
                    align: "left"
                });
            });

        /* ============================
         * LƯU CẬP NHẬT
         * ============================ */
        $(document).on("click", "#btnLuuCapNhat", function () {

            let ngayHopText = $("#edit_NgayHop").val();
            let ngayHopISO = convertDateToISO(ngayHopText);

            if (!ngayHopISO) {
                alert("Ngày họp không hợp lệ");
                return;
            }

            let formData = new FormData();
            formData.append("csrfmiddlewaretoken", csrf_token);

            formData.append("Id", $("#formCapNhatLichHop").attr("data-id"));
            formData.append("TieuDe", $("#edit_TieuDe").val());
            formData.append("NoiDung", $("#edit_NoiDung").val());
            formData.append("PhongBanThamDu", $("#edit_PhongBanThamDu").val());
            formData.append("NhanSu", $("#edit_NhanSu").val());
            formData.append("ChuTriCuocHop", $("#edit_ChuTriCuocHop").val());
            formData.append("PhongHop", $("#edit_PhongHop").val());
            formData.append("KhachMoiThamDu", $("#edit_KhachMoiThamDu").val());

            // GỬI ISO CHO BACKEND
            formData.append("NgayHop", ngayHopISO);

            formData.append("GioBatDau", $("#edit_GioBatDau").val());
            formData.append("GioKetThuc", $("#edit_GioKetThuc").val());
            formData.append("is_important", $("#edit_is_important").val());
            formData.append("TrangThaiGui", $("#edit_TrangThaiGui").val());

            let file = $("#edit_DuongDan")[0].files[0];
            if (file) {
                formData.append("DuongDan", file);
            } else {
                formData.append("DuongDanCu", $("#edit_DuongDanCu").val());
            }

            $.ajax({
                url: "/lich-hop/cap-nhat-lich-hop/",
                type: "POST",
                data: formData,
                processData: false,
                contentType: false,
                success: function (res) {
                    alert(res.message);
                    if (res.success) {
                        $("#capNhatModalToggle").modal("hide");
                        location.reload();
                    }
                },
                error: function () {
                    alert("Lỗi hệ thống");
                }
            });
        });

        // XEM LỊCH SỬ CẬP NHẬT (PHÂN TRANG)
        // ============================
        $(document).on("click", ".btnLichSu", function () {

            let id = $(this).data("id");
            let pageSize = 5;
            let currentPage = 1;
            let allData = [];

            $("#lichSuCapNhatContainer").html(
                "<p class='text-muted text-center'>Đang tải...</p>"
            );

            // =============================
            // CHUẨN HÓA GIÁ TRỊ
            // =============================
            function normalizeValue(key, value) {
                if (!value || value === "—") return "—";

                if (key === "NgayHop") {
                    return value.toString().substring(0, 10);
                }

                if (key === "GioBatDau" || key === "GioKetThuc") {
                    if (value.includes(" ")) {
                        return value.split(" ")[1].substring(0, 5);
                    }
                    return value.substring(0, 5);
                }

                return value;
            }

            // =============================
            // RENDER SO SÁNH 2 CỘT
            // =============================
            function renderDiff2Col(oldData, newData) {

                let leftHtml = "";
                let rightHtml = "";
                let hasChange = false;

                const allKeys = new Set([
                    ...Object.keys(oldData || {}),
                    ...Object.keys(newData || {})
                ]);

                allKeys.forEach(key => {
                    let oldVal = normalizeValue(key, oldData[key] ?? "—");
                    let newVal = normalizeValue(key, newData[key] ?? "—");

                    if (oldVal != newVal) {
                        hasChange = true;

                        leftHtml += `
                            <div class="mb-2 text-danger">
                                <strong>${key}</strong><br>${oldVal}
                            </div>
                        `;

                        rightHtml += `
                            <div class="mb-2 text-success">
                                <strong>${key}</strong><br>${newVal}
                            </div>
                        `;
                    }
                });

                if (!hasChange) {
                    return `
                        <p class="text-muted fst-italic text-center">
                            Không có thay đổi dữ liệu
                        </p>
                    `;
                }

                return `
                    <div class="row">
                        <div class="col-md-6">
                            <h6 class="text-danger">DỮ LIỆU CŨ</h6>
                            ${leftHtml}
                        </div>
                        <div class="col-md-6">
                            <h6 class="text-success">DỮ LIỆU MỚI</h6>
                            ${rightHtml}
                        </div>
                    </div>
                `;
            }

            // =============================
            // RENDER 1 TRANG
            // =============================
            function renderPage(page) {

                currentPage = page;
                let start = (page - 1) * pageSize;
                let end = start + pageSize;
                let pageData = allData.slice(start, end);

                let html = "";

                pageData.forEach(item => {

                    let duLieuCu = {};
                    let duLieuMoi = {};

                    try {
                        duLieuCu = JSON.parse(item.DuLieuCu || "{}");
                        duLieuMoi = JSON.parse(item.DuLieuMoi || "{}");
                    } catch (e) {
                        console.error("JSON parse error", e);
                    }

                    html += `
                        <div class="card mb-3 shadow-sm">
                            <div class="card-header bg-light d-flex justify-content-between">
                                <strong>Lần cập nhật #${item.LanCapNhat}</strong>
                                <span class="text-muted">${item.ThoiGianCapNhat}</span>
                            </div>

                            <div class="card-body">
                                <p><strong>Người cập nhật:</strong> ${item.NguoiCapNhat || "—"}</p>
                                <p>
                                    <strong>Nội dung thay đổi:</strong><br>
                                    <span class="text-danger">${item.NoiDungThayDoi || "—"}</span>
                                </p>
                                <hr>
                                ${renderDiff2Col(duLieuCu, duLieuMoi)}
                            </div>
                        </div>
                    `;
                });

                $("#lichSuCapNhatContainer").html(html);
                renderPagination();
            }

            // =============================
            // RENDER PHÂN TRANG
            // =============================
            function renderPagination() {

                let totalPage = Math.ceil(allData.length / pageSize);
                if (totalPage <= 1) return;

                let pagiHtml = `
                    <nav>
                        <ul class="pagination justify-content-center mt-3">
                `;

                for (let i = 1; i <= totalPage; i++) {
                    pagiHtml += `
                        <li class="page-item ${i === currentPage ? "active" : ""}">
                            <a class="page-link btnPage" href="#" data-page="${i}">
                                ${i}
                            </a>
                        </li>
                    `;
                }

                pagiHtml += `
                        </ul>
                    </nav>
                `;

                $("#lichSuCapNhatContainer").append(pagiHtml);
            }

            // =============================
            // CLICK PHÂN TRANG
            // =============================
            $(document).off("click", ".btnPage").on("click", ".btnPage", function (e) {
                e.preventDefault();
                renderPage(parseInt($(this).data("page")));
            });

            // =============================
            // LOAD DATA
            // =============================
            $.ajax({
                url: `/lich-hop/lich-su-cap-nhat/${id}/`,
                type: "GET",
                success: function (res) {

                    if (!res.success || !res.data || res.data.length === 0) {
                        $("#lichSuCapNhatContainer").html(
                            "<p class='text-muted text-center'>Chưa có lịch sử cập nhật</p>"
                        );
                        $("#lichSuCapNhatModal").modal("show");
                        return;
                    }

                    allData = res.data;
                    renderPage(1);
                    $("#lichSuCapNhatModal").modal("show");
                },
                error: function () {
                    alert("Không tải được lịch sử cập nhật");
                }
            });
        });


    });
})(jQuery);

