from django.shortcuts import render
from Admin.utils import login_required_custom
from Admin.utils import role_required, require_permission
from LichHop.M_lich_hop import M_lich_hop
# Create your views here.

@login_required_custom
def trangchu(request):
    nguoi_dung = request.session.get('HoTen', None)
    ma_nhan_su = request.session.get('MaSoNhanSu', None)
    ma_phong_ban = request.session.get('MaSoPhongBan', None)

    ds_lich_hop = []

    if ma_nhan_su and ma_phong_ban:
        m_lich = M_lich_hop()
        ds_lich_hop = m_lich.dsLichHopTheoNguoiDung(
            ma_nhan_su=ma_nhan_su,
            ma_phong_ban=ma_phong_ban,
            chi_lay_da_duyet=True
        )

    return render(
        request,
        'index.html',
        {
            'nguoi_dung': nguoi_dung,
            'ds_lich_hop': ds_lich_hop
        }
    )
