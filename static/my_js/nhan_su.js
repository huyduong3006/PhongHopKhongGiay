(function ($) {
    $(document).ready(function () {

        // ============================
        // XÓA NHÂN SỰ
        // ============================
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa nhân sự này?")) return;

            $.ajax({
                url: `/admin/xoa-nhan-su/${id}/`,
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
        // CHỈNH SỬA NHÂN SỰ
        // ============================
        $(document).on("click", ".btnEdit", function () {

            var id = $(this).data("id");
            $("#formCapNhatNhanSu").attr("data-id", id);

            $.ajax({
                type: "GET",
                url: `/admin/thong-tin-nhan-su/${id}/`,
                success: function (res) {
                    if (res.success) {
                        var data = res.dulieu;

                        console.log("Dữ liệu load:", data);

                        // Mapping dữ liệu vào form
                        $("#Id").val(data.id);
                        $("#MaSoNhanSu").val(data.maSoNhanSu);
                        $("#HoTen").val(data.hoTen);
                        $("#Email").val(data.email);
                        $("#DienThoai").val(data.dienThoai);
                        $("#ChucVu").val(data.chucVu);
                        $("#MaSoPhongBan").val(data.maSoPhongBan);
                        $("#TenPhongBan").val(data.tenPhongBan || "");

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
                        alert("Không tìm thấy dữ liệu nhân sự");
                    }
                },
                error: function (xhr) {
                    alert("Error: " + xhr.responseText);
                }
            });

        });

        // ============================
        // LƯU CẬP NHẬT NHÂN SỰ
        // ============================
        $(document).on("click", "#btnLuuCapNhat", function () {

            var form = $("#formCapNhatNhanSu")[0];
            var formData = new FormData(form);

            formData.append("Id", $("#formCapNhatNhanSu").attr("data-id"));
            formData.append("MaSoNhanSu", $("#MaSoNhanSu").val());
            formData.append("HoTen", $("#HoTen").val());
            formData.append("Email", $("#Email").val());
            formData.append("DienThoai", $("#DienThoai").val());
            formData.append("ChucVu", $("#ChucVu").val());
            formData.append("MaSoPhongBan", $("#MaSoPhongBan").val());
            formData.append("VaiTro", $("#VaiTro").val());
            formData.append("TrangThai", "1");
            // File ảnh
            var file = $("#HinhAnh")[0].files[0];
            if (file) {
                formData.append("HinhAnh", file);
            } else {
                formData.append("HinhAnhCu", $("#HinhAnhCu").val());
            }

            $.ajax({
                url: `/admin/cap-nhat-nhan-su/`,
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

    });
})(jQuery);
