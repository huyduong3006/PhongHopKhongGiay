document.addEventListener("DOMContentLoaded", function () {
    const form = document.querySelector("form");
    const btnLuu = document.getElementById("btnLuu");
    const modal = new bootstrap.Modal(document.getElementById("exampleModalCenter"));
    const modalBody = document.getElementById("mTBThem");

    form.addEventListener("submit", function (e) {
        e.preventDefault();

        const formData = new FormData(form);

        fetch("", {
            method: "POST",
            body: formData,
            headers: {
                "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value
            }
        })
        .then(res => res.json())
        .then(data => {
            modalBody.innerText = data.message;
            modal.show();

            if (data.success) {
                form.reset();
            }
        })
        .catch(err => {
            modalBody.innerText = "Có lỗi xảy ra: " + err;
            modal.show();
        });
    });
});
