/* =================================================
   GOM TOÀN BỘ JS LỊCH HỌP VÀ UPLOAD
================================================= */

$(document).ready(function(){
   /* ===============================
    UPLOAD FILE BÁO CÁO (AJAX)
    ================================= */
    $(document).on('submit', '.uploadForm', function (e) {
        e.preventDefault();

        let form = $(this);
        let meeting_id = form.data('meeting-id');
        let fileInput = form.find('input[name="FileBaoCao"]')[0];

        if (!fileInput || !fileInput.files.length) {
            alert("Vui lòng chọn file.");
            return;
        }

        let file = fileInput.files[0];
        if (file.type !== "application/pdf") {
            alert("Chỉ chấp nhận file PDF.");
            return;
        }

        let formData = new FormData();
        formData.append('FileBaoCao', file);
        formData.append('meeting_id', meeting_id);
        formData.append(
            'csrfmiddlewaretoken',
            form.find('input[name="csrfmiddlewaretoken"]').val()
        );

        $.ajax({
            url: form.attr('action'),
            type: "POST",
            data: formData,
            processData: false,
            contentType: false,

            success: function (res) {
                let popup = $('#upload-popup');

                popup
                    .removeClass()
                    .addClass('alert')
                    .addClass(res.success ? 'alert-success' : 'alert-danger')
                    .text(res.message)
                    .fadeIn(200);

                setTimeout(function () {
                    popup.fadeOut(200, function () {
                        if (res.success) {
                            location.reload(); // reload danh sách
                        }
                    });
                }, 2000);
            },

            error: function () {
                let popup = $('#upload-popup');

                popup
                    .removeClass()
                    .addClass('alert alert-danger')
                    .text("Upload thất bại! Vui lòng thử lại.")
                    .fadeIn(200);

                setTimeout(function () {
                    popup.fadeOut(200);
                }, 2000);
            }
        });
    });
 
});
