document.addEventListener("DOMContentLoaded", function () {

    const form = document.querySelector("form");

    form.addEventListener("submit", function (e) {
        e.preventDefault(); // chặn submit mặc định

        const formData = new FormData(form);

        fetch("", {
            method: "POST",
            headers: {
                "X-CSRFToken": document.querySelector(
                    "[name=csrfmiddlewaretoken]"
                ).value
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {

            // ===== THÀNH CÔNG =====
            if (data.status === "success") {
                Swal.fire({
                    icon: "success",
                    title: "Thành công",
                    text: data.message,
                    timer: 2000,
                    showConfirmButton: false
                }).then(() => {
                    window.location.href = "/"; // Trang chủ
                });
            }

            // ===== LỖI NGHIỆP VỤ =====
            else if (data.error) {
                Swal.fire({
                    icon: "error",
                    title: "Lỗi",
                    text: data.error,
                    timer: 3000,
                    showConfirmButton: false
                });
            }

        })
        .catch(err => {
            Swal.fire({
                icon: "error",
                title: "Lỗi hệ thống",
                text: "Không thể tạo cuộc họp",
                timer: 3000,
                showConfirmButton: false
            });
            console.error(err);
        });
    });

});
