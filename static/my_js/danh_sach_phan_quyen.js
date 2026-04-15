(function ($) {
    $(document).ready(function () {
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa quyền này?")) return;

            $.ajax({
                url: `/admin/xoa-phan-quyen/${id}/`,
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
            $("#formCapNhatPhanQuyen").attr("data-id", id);

            $.ajax({
                type: "GET",
                url: `/admin/thong-tin-phan-quyen/${id}/`,
                success: function (res) {
                    if (res.success) {
                        var data = res.dulieu;

                        console.log("Dữ liệu load:", data);

                        // Mapping dữ liệu vào form
                        $("#Id").val(data.id);
                        $("#TenQuyen").val(data.tenQuyen);

                        $("#TrangThai").val(1);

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

            var form = $("#formCapNhatPhanQuyen")[0];
            var formData = new FormData(form);

            formData.append("Id", $("#formCapNhatPhanQuyen").attr("data-id"));
            formData.append("TenQuyen", $("#TenQuyen").val());
            
            formData.append("TrangThai", "1");
            
            $.ajax({
                url: `/admin/cap-nhat-phan-quyen/`,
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
