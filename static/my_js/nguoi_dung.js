(function ($) {
    $(document).ready(function () {

        // ============================
        // XÓA NGƯỜI DÙNG
        // ============================
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa người dùng này?")) return;

            $.ajax({
                url: `/admin/xoa-nguoi-dung/${id}/`,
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
        // CHỈNH SỬA NGƯỜI DÙNG
        // ============================
        $(document).on("click", ".btnEdit", function () {

            var id = $(this).data("id");
            $("#formCapNhatNguoiDung").attr("data-id", id);

            $.ajax({
                type: "GET",
                url: `/admin/thong-tin-nguoi-dung/${id}/`,
                success: function (res) {
                    if (res.success) {
                        var data = res.dulieu;

                        // Mapping dữ liệu vào form
                        $("#Id").val(data.id);
                        $("#HoTen").val(data.hoTen);
                        $("#Email").val(data.email);
                        $("#TenQuyen").val(data.tenQuyen);
                        if ($("#VaiTro").length) {
                            $("#VaiTro").val(data.vaiTro);
                        }

                        $("#TrangThai").val(1);
                        // Hình ảnh
                        if (data.hinhAnh) {
                            $("#previewImage")
                                .attr("src", "/static/" + data.hinhAnh)
                                .show();
                            $("#HinhAnhCu").val(data.hinhAnh);
                        } else {
                            $("#previewImage").hide();
                            $("#HinhAnhCu").val("");
                        }

                        $("#capNhatModalToggle").modal("show");
                    } else {
                        alert("Không tìm thấy dữ liệu NGƯỜI DÙNG");
                    }
                },
                error: function (xhr) {
                    alert("Error: " + xhr.responseText);
                }
            });

        });

        // ============================
        // LƯU CẬP NHẬT NGƯỜI DÙNG
        // ============================
        $(document).on("click", "#btnLuuCapNhat", function () {

            var form = $("#formCapNhatNguoiDung")[0];
            var formData = new FormData(form);

            formData.append("Id", $("#formCapNhatNguoiDung").attr("data-id"));
            formData.append("HoTen", $("#HoTen").val());
            formData.append("Email", $("#Email").val());
            formData.append("VaiTro", $("#VaiTro").val());
            formData.append("TenQuyen", $("#TenQuyen").val());
            formData.append("TrangThai", "1");
            // File ảnh
            var file = $("#HinhAnh")[0].files[0];
            if (file) {
                formData.append("HinhAnh", file);
            } else {
                formData.append("HinhAnhCu", $("#HinhAnhCu").val());
            }

            $.ajax({
                url: `/admin/cap-nhat-nguoi-dung/`,
                type: "POST",
                data: formData,
                processData: false,
                contentType: false,
                success: function (res) {
                    alert(res.message);
                    if (res.success) {
                        $("#capNhatModalToggle").modal("hide");
                        setTimeout(() => location.reload(), 300);
                    }
                },
                error: function (xhr) {
                    alert("Lỗi: " + xhr.responseText);
                }
            });
        });

        // ============================
        // KHOÁ NGƯỜI DÙNG
        // ============================
        $(document).on("click", ".btnLock", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn khoá người dùng này?")) return;

            $.ajax({
                url: `/admin/khoa-nguoi-dung/${id}/`,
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

        $(document).on("click", ".btnUnLock", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn mở khóa người dùng này?")) return;

            $.ajax({
                url: `/admin/mo-khoa-nguoi-dung/${id}/`,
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
        // QUẢN LÝ QUYỀN NGƯỜI DÙNG
        // ============================
        $(document).on("click", ".btnPermission", function () {

            var id = $(this).data("id");

            $("#formPermission").attr("data-id", id);

            // bỏ check cũ
            $("#permissionList input[type='checkbox']").prop("checked", false);

            $("#modalPermission").modal("show");

            $.ajax({
                url: `/admin/dsPermissionCuaNguoiDung/${id}/`,
                type: "GET",
                success: function (res) {
                    if (res.success) {
                        let ds = res.permissions;
                        ds.forEach(function (item) {
                            $("#permissionList input[type='checkbox']").each(function () {

                                if ($(this).val() == item.permission) {
                                    $(this).prop("checked", true);
                                }
                            });
                        });
                    }
                }
            });
        });

        $(document).on("click", "#btnGanPermission", function () {
            var id = $("#formPermission").attr("data-id");
            var permissionIds = [];

            // Lấy tất cả checkbox đã chọn
            $("#permissionList input[type='checkbox']:checked").each(function () {
                permissionIds.push($(this).val());
            });
            
            $.ajax({
                url: `/admin/ganPermission/${id}/`,
                type: "POST",
                data: {
                    id: id,
                    permissionIds: permissionIds,
                    csrfmiddlewaretoken: csrf_token
                },
                traditional: true, // Đảm bảo mảng được gửi đúng định dạng
                success: function (res) {
                    alert(res.message);
                    if (res.success) {
                        $("#modalPermission").modal("hide");
                        setTimeout(() => location.reload(), 300);
                    }
                },
                error: function (xhr) {
                    alert("Lỗi: " + xhr.responseText);
                }
            });
        });
    });
})(jQuery);
