(function ($) {
    $(document).ready(function () {

        // ============================
        // XÓA NHÂN SỰ
        // ============================
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa file ghi âm này?")) return;

            $.ajax({
                url: `/speech-to-text/xoa-file-ghi-am/${id}/`,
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
            let path = $(this).data("name");   // sửa ở đây

            // lấy tên file
            let fileName = path.split("/").pop();

            $("#formCapNhatFile").attr("data-id", id);

            $.ajax({
                type: "GET",
                url: `/speech-to-text/thong-tin-file-ghi-am/${id}/`,
                success: function (res) {

                    if (res.success) {

                        var data = res.dulieu;

                        $("#Id").val(data.id);
                        $("#TenFile").val(fileName);

                        $("#capNhatModalToggle").modal("show");
                    }
                    else{
                        alert("Không tìm thấy dữ liệu file ghi âm");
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
        $("#btnLuuCapNhat").click(function () {
            var formData = new FormData();

            formData.append("Id", $("#Id").val());
            formData.append("TenFile", $("#TenFile").val());

            $.ajax({
                url: "/speech-to-text/cap-nhat-file-ghi-am/",
                type: "POST",
                data: formData,
                processData: false,
                contentType: false,
                headers: {
                    "X-CSRFToken": csrf_token
                },
                success: function (res) {
                    alert(res.message);

                    if (res.success) {
                        location.reload();
                    }
                }
            });
        });
    });
})(jQuery);
