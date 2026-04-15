$(document).ready(function () {

    // =========================
    // SELECT CUỘC HỌP
    // =========================
    function renderCuocHop() {
        const s = $('#cuocHopSelect').find(':selected');

        const pdf = s.data('pdf');
        const tieude = s.data('tieude');
        const ngay = s.data('ngay');
        const batdau = s.data('giobatdau');
        const ketthuc = s.data('gioketthuc');
        const phong = s.data('phong');
        const chutri = s.data('chutri');
        const nhansu = s.data('nhansu');
        const noidung = s.data('noidung');

        $('#thongTinCuocHop').show();

        $('#tt_tieude').text(tieude || "");
        $('#tt_ngay').text(ngay || "");
        $('#tt_thoigian').text((batdau || "") + " - " + (ketthuc || ""));
        $('#tt_phong').text(phong || "");
        $('#tt_chutri').text(chutri || "");
        $('#tt_nhansu').text(nhansu || "");
        $('#tt_noidung').html(noidung || "");

        if (pdf) {
            $('#linkFilePdf')
                .attr('href', '/media/' + pdf)
                .attr('target', '_blank')
                .text('Xem file đính kèm');
        } else {
            $('#linkFilePdf').text('Không có file');
        }
    }

    // hỗ trợ cả bootstrap-select và select thường
    $('#cuocHopSelect').on('changed.bs.select', renderCuocHop);
    $('#cuocHopSelect').on('change', renderCuocHop);

    // =========================
    // CKEDITOR
    // =========================
    let editor = null;

    ClassicEditor.create(document.querySelector('#bienBanEditor'))
        .then(e => editor = e)
        .catch(err => console.error(err));

    // =========================
    // TẠO BIÊN BẢN
    // =========================
    $("#btnTaoBienBanAI").click(function () {

        if (!editor) {
            alert("Editor chưa sẵn sàng!");
            return;
        }

        const btn = $(this);
        const cuocHopId = $("#cuocHopSelect").val();

        if (!cuocHopId) {
            alert("Chọn cuộc họp!");
            return;
        }

        // disable button
        btn.prop("disabled", true).text("Đang xử lý...");

        // reset UI
        $("#nlpResult").hide();
        $("#tt_noidung_nlp").html('<span class="text-muted">Đang xử lý...</span>');
        $("#tt_ykien_nlp").html('<span class="text-muted">Đang xử lý...</span>');

        $.ajax({
            url: "/cuoc-hop/tao-bien-ban-nhap-ai/",
            type: "POST",
            data: $("#formBienBanAI").serialize(),

            success: function (res) {

                if (res.status === "success") {

                    // BIÊN BẢN
                    editor.setData(res.bien_ban_nhap || "");

                    // NLP nội dung
                    if (Array.isArray(res.nlp_noi_dung) && res.nlp_noi_dung.length) {
                        let html = "<ul>";
                        res.nlp_noi_dung.forEach(i => html += `<li>${i}</li>`);
                        html += "</ul>";
                        $("#tt_noidung_nlp").html(html);
                    } else {
                        $("#tt_noidung_nlp").html('<span class="text-muted">Không có dữ liệu</span>');
                    }

                    // NLP ý kiến
                    if (Array.isArray(res.nlp_tom_tat) && res.nlp_tom_tat.length) {
                        let html = "<ul>";
                        res.nlp_tom_tat.forEach(i => html += `<li>${i}</li>`);
                        html += "</ul>";
                        $("#tt_ykien_nlp").html(html);
                    } else {
                        $("#tt_ykien_nlp").html('<span class="text-muted">Không có dữ liệu</span>');
                    }

                    $("#nlpResult").fadeIn();

                } else {
                    alert(res.error || "Có lỗi xảy ra");
                    editor.setData("");
                }
            },

            error: function () {
                alert("Lỗi server");
                editor.setData("");
            },

            complete: function () {
                // enable lại button
                btn.prop("disabled", false).text("Tạo biên bản AI");
            }
        });
    });

    // =========================
    // XUẤT PDF
    // =========================
    $("#btnXuatPDF").click(function () {

        if (!editor) {
            alert("Editor chưa sẵn sàng!");
            return;
        }

        const content = editor.getData();

        if (!content.trim()) {
            alert("Chưa có nội dung");
            return;
        }

        $.ajax({
            url: "/cuoc-hop/tao-bien-ban-pdf-ai/",
            type: "POST",
            data: {
                content: content,
                csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()
            },
            xhrFields: { responseType: 'blob' },

            success: function (blob) {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = "bienban.pdf";
                a.click();
            }
        });
    });

});