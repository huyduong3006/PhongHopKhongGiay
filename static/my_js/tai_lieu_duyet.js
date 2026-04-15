$(document).ready(function () {

    function updateTrangThai(id, trang_thai) {
        $.ajax({
            url: "/tai-lieu/cap-nhat-trang-thai/",
            type: "POST",
            data: {
                id: id,
                trang_thai: trang_thai,
                csrfmiddlewaretoken: csrf_token
            },
            success: function (res) {
                if (res.status === "success") {
                    if (trang_thai === "1") {
                        window.location.href = "/tai-lieu/danh-sach-tai-lieu-da-duyet/";
                    } else {
                        location.reload();
                    }
                } else {
                    alert(res.message);
                }
            }
        });
    }

    $(document).on("click", ".btnApprove", function () {
        let id = $(this).data("id");
        updateTrangThai(id, "1");
    });

    $(document).on("click", ".btnReject", function () {
        let id = $(this).data("id");
        updateTrangThai(id, "2");
    });

    // Tooltip
    $('[data-toggle="tooltip"]').tooltip();

    // Search
    $("#searchInput").on("keyup", function () {
        let keyword = $(this).val().toLowerCase();
        $(".document-item").each(function () {
            let title = $(this).data("title");
            $(this).toggle(title.includes(keyword));
        });
    });

    // Select all
    $("#cbSelectAll").change(function () {
        $(".cbRemove").prop("checked", $(this).prop("checked"));
    });

});
