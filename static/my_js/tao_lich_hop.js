document.addEventListener("DOMContentLoaded", function () {

    document.getElementById("btnSubmit").addEventListener("click", function () {

        const TieuDe = document.querySelector('[name="TieuDe"]').value
        const NgayHop = document.querySelector('[name="NgayHop"]').value
        const GioBatDau = document.querySelector('[name="GioBatDau"]').value
        const GioKetThuc = document.querySelector('[name="GioKetThuc"]').value
        const NoiDung = document.querySelector('[name="NoiDung"]').value
        const PhongHop = document.querySelector('[name="PhongHop"]').selectedOptions[0]?.text || ""

        const KhachMoi = document.querySelector('[name="KhachMoiThamDu"]').value

        const ChuTri = Array.from(document.querySelector('[name="ChuTriCuocHop"]').selectedOptions)
            .map(o => o.text).join(", ")

        const PhongBan = Array.from(document.querySelector('#PhongBanThamDu').selectedOptions)
            .map(o => o.text).join(", ")

        const NhanSu = Array.from(document.querySelector('#NhanSu').selectedOptions)
            .map(o => o.text).join(", ")

        Swal.fire({
            title: "XÁC NHẬN THÔNG TIN LỊCH HỌP",
            icon: "info",
            width: 650,
            html: `
                <div style="font-size:14px;text-align:left">

                <table style="width:100%;border-collapse:collapse">

                    <tr>
                        <td style="width:150px;padding:6px 0"><b>Tiêu đề</b></td>
                        <td>${TieuDe}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Ngày họp</b></td>
                        <td>${NgayHop}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Thời gian</b></td>
                        <td>${GioBatDau} → ${GioKetThuc}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Phòng họp</b></td>
                        <td>${PhongHop}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Chủ trì</b></td>
                        <td>${ChuTri || "Chưa chọn"}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Phòng ban</b></td>
                        <td>${PhongBan || "Không có"}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Nhân sự</b></td>
                        <td>${NhanSu || "Không có"}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0"><b>Khách mời</b></td>
                        <td>${KhachMoi || "Không có"}</td>
                    </tr>

                    <tr>
                        <td style="padding:6px 0;vertical-align:top"><b>Nội dung</b></td>
                        <td>${NoiDung || "Không có"}</td>
                    </tr>

                </table>

                </div>
            `,
            showCancelButton: true,
            confirmButtonText: "Xác nhận tạo lịch",
            cancelButtonText: "Quay lại chỉnh sửa",
            confirmButtonColor: "#3085d6",
            cancelButtonColor: "#6c757d"
        }).then((result) => {

            if (result.isConfirmed) {
                document.querySelector("form").submit()
            }

        })

    })

})