(function ($) {
    $(document).ready(function () {

        // ============================
        // XÓA PHÒNG HỌP
        // ============================
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa phòng họp này?")) return;

            $.ajax({
                url: `/admin/xoa-phong-hop/${id}/`,
                type: "POST",
                data: {
                    id: id,
                    csrfmiddlewaretoken: csrf_token
                },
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
        // CHỈNH SỬA PHÒNG HỌP
        // ============================
        $(document).on("click", ".btnEdit", function () {

            var id = $(this).data("id");
            $("#formCapNhatPhongHop").attr("data-id", id);

            $.ajax({
                type: "GET",
                url: `/admin/thong-tin-phong-hop/${id}/`,
                success: function (res) {
                    if (res.success) {
                        var data = res.dulieu;

                        console.log("Dữ liệu phòng họp:", data);

                        // Mapping dữ liệu vào form
                        $("#Id").val(data.id);
                        $("#TenPhongHop").val(data.tenPhongHop);
                        $("#TrangThai").val(data.trangThai ? 1 : 0);

                        $("#capNhatModalToggle").modal("show");
                    } else {
                        alert("Không tìm thấy dữ liệu phòng họp");
                    }
                },
                error: function (xhr) {
                    alert("Error: " + xhr.responseText);
                }
            });

        });

        // ============================
        // LƯU CẬP NHẬT PHÒNG HỌP
        // ============================
        $(document).on("click", "#btnLuuCapNhat", function () {

            var form = $("#formCapNhatPhongHop")[0];
            var formData = new FormData(form);

            formData.append("Id", $("#formCapNhatPhongHop").attr("data-id"));
            formData.append("TenPhongHop", $("#TenPhongHop").val());
            formData.append("TrangThai", $("#TrangThai").val());

            $.ajax({
                url: `/admin/cap-nhat-phong-hop/`,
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
