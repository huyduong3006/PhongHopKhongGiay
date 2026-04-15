$(document).ready(function () {

    $("#btnSave").click(function () {

        const email = $("#Email").val();
        const vaiTro = $("#VaiTro").val();

        if (!email || !vaiTro) {
            showMessage("Vui lòng chọn đầy đủ thông tin!");
            return;
        }

        $.ajax({
            url: "/admin/phan-quyen/",
            type: "POST",
            headers: {
                "X-CSRFToken": csrf_token
            },
            data: {
                Email: email,
                VaiTro: vaiTro
            },

            success: function (res) {
                if (res.success) {
                    showMessage(res.message, true);
                } else {
                    showMessage(res.message);
                }
            },

            error: function () {
                showMessage("Lỗi server!");
            }
        });

    });

    // =====================
    // HELPER
    // =====================
    function showMessage(msg, reload = false) {
        $("#modalMessage").text(msg);
        $("#modalThongBao").modal("show");

        if (reload) {
            $("#btnCloseModal").off().click(function () {
                window.location.href = "/admin/danh-sach-nguoi-dung/";
            });
        }
    }

});