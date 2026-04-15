(function ($) {
    $(document).ready(function () {
        // XÓA
        $(document).on("click", ".btnRemove", function () {
            var id = $(this).data("id");
            if (!confirm("Bạn có chắc chắn muốn xóa phòng ban này?")) return;

            $.ajax({
                url: `/admin/xoa-phong-ban/${id}/`,
                type: "POST",
                data: { csrfmiddlewaretoken: csrf_token },
                success: function (res) {
                    if (res.success) {
                        alert(res.message);
                        location.reload();
                    } else {
                        alert(res.message);
                    }
                },
                error: function (xhr, status, error) {
                    console.error("XHR object:", xhr);
                    console.error("Status:", status);
                    console.error("Error:", error);
                    alert("Có lỗi xảy ra, xem console để biết chi tiết!");
                }
            });
        });

        // EDIT
        $(document).on("click", ".btnEdit", function () {
            var row = $(this).closest("tr");
            var maso = row.find(".colMaSo").text().trim();
            var ten = row.find(".colTen").text().trim();
            var trangThai = row.find(".colTrangThai input").is(":checked");

            row.data("oldMaSo", maso);
            row.data("oldTen", ten);
            row.data("oldTrangThaiHtml", row.find(".colTrangThai").html());

            row.find(".colMaSo").html('<input type="text" class="form-control txtMaSo" value="' + maso + '"/>');
            row.find(".colTen").html('<input type="text" class="form-control txtTen" value="' + ten + '"/>');
            row.find(".colTrangThai").html(
                '<div class="form-check d-flex justify-content-center align-items-center">' +
                '<input type="checkbox" class="form-check-input chkTrangThai" ' + (trangThai ? 'checked' : '') + ' />' +
                '</div>'
            );

            row.find(".btnEdit, .btnRemove").addClass("d-none");
            row.find(".btnSave, .btnCancel").removeClass("d-none");
        });

        $(document).on("click", ".btnSave", function () {
            var row = $(this).closest("tr");
            var id = row.data("id");
            var maSoMoi = row.find(".txtMaSo").val();
            var tenMoi = row.find(".txtTen").val();
            var trangThaiMoi = row.find(".chkTrangThai").is(":checked");

            $.ajax({
                url: `/admin/cap-nhat-phong-ban/`,
                type: "POST",
                data: {
                    id: id,
                    maSo: maSoMoi,
                    tenLoai: tenMoi,
                    trangThai: trangThaiMoi,
                    csrfmiddlewaretoken: csrf_token
                },
                success: function (res) {
                    if (res.success) {
                        alert(res.message);

                        row.find(".colMaSo").text(maSoMoi);
                        row.find(".colTen").text(tenMoi);
                        row.find(".colTrangThai").html(
                            '<div class="form-check d-flex justify-content-center align-items-center">' +
                            '<input type="checkbox" class="form-check-input" disabled ' + (trangThaiMoi ? 'checked' : '') + ' />' +
                            '</div>'
                        );

                        row.find(".btnEdit, .btnRemove").removeClass("d-none");
                        row.find(".btnSave, .btnCancel").addClass("d-none");
                        location.reload();
                    } else {
                        alert(res.message);
                    }
                },
                error: function () {
                    alert("Có lỗi xảy ra khi cập nhật!");
                }
            });
        });

        // CANCEL
        $(document).on("click", ".btnCancel", function () {
            var row = $(this).closest("tr");

            row.find(".colMaSo").text(row.data("oldMaSo"));
            row.find(".colTen").text(row.data("oldTen"));
            row.find(".colTrangThai").html(row.data("oldTrangThaiHtml"));

            row.find(".btnEdit, .btnRemove").removeClass("d-none");
            row.find(".btnSave, .btnCancel").addClass("d-none");
        });

    });
})(jQuery);
