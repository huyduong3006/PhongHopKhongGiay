$(document).ready(function () {

    /** Chọn tất cả */
    $(document).on("change", "#cbSelectAll", function () {
        const isChecked = $(this).is(":checked");
        $(".cbRemove").prop("checked", isChecked);
    });

    /** Đồng bộ chọn từng dòng */
    $(document).on("change", ".cbRemove", function () {
        const total = $(".cbRemove").length;
        const checked = $(".cbRemove:checked").length;
        $("#cbSelectAll").prop("checked", total === checked);
    });

    /** Xóa nhiều */
    $(document).on("click", ".btnRemove", function () {
        let checked = $(".cbRemove:checked");

        if (checked.length === 0) {
            alert("Vui lòng chọn ít nhất 1 tài liệu để xóa!");
            return;
        }

        if (!confirm(`Bạn có chắc muốn xóa ${checked.length} tài liệu đã chọn không?`)) return;

        let ids = [];
        checked.each(function () {
            ids.push($(this).data("id"));
        });

        $.ajax({
            url: "/tai-lieu/xoa-tai-lieu/",
            type: "POST",
            data: {
                ids: ids.join(","),
                csrfmiddlewaretoken: csrf_token
            },
            success: function (res) {
                if (res.success) {
                    alert(res.message);
                    checked.closest(".document-item").fadeOut(300, function () {
                        $(this).remove();
                    });
                    $("#cbSelectAll").prop("checked", false);
                } else alert(res.message);
            }
        });
    });

    /** Xóa vĩnh viễn */
    $(document).on("click", ".btnRemovePermanent", function () {
        let checked = $(".cbRemove:checked");

        if (checked.length === 0) {
            alert("Vui lòng chọn ít nhất 1 tài liệu để xóa vĩnh viễn!");
            return;
        }

        if (!confirm(`Bạn có chắc muốn xóa vĩnh viễn ${checked.length} tài liệu không?`)) return;

        let ids = [];
        checked.each(function () {
            ids.push($(this).data("id"));
        });

        $.ajax({
            url: "/tai-lieu/xoa-tai-lieu-vinh-vien/",
            type: "POST",
            data: {
                ids: ids.join(","),
                csrfmiddlewaretoken: csrf_token
            },
            success: function (res) {
                if (res.success) {
                    alert(res.message);
                    checked.closest(".document-item").fadeOut(300, function () {
                        $(this).remove();
                    });
                } else alert(res.message);
            }
        });
    });

    /** Xóa đơn */
    $(document).on("click", ".btnTrashSingle", function () {
        const id = $(this).data("id");

        if (!confirm("Bạn có chắc muốn xóa tài liệu này không?")) return;

        $.ajax({
            url: "/tai-lieu/xoa-tai-lieu/",
            type: "POST",
            data: {
                ids: id,
                csrfmiddlewaretoken: csrf_token
            },
            success: function (res) {
                if (res.success) {
                    alert(res.message);
                    $(this).closest(".document-item").fadeOut(300, function () {
                        $(this).remove();
                    });
                } else alert(res.message);
            }.bind(this)
        });
    });

});
