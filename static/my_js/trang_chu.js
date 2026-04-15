/* =================================================
   GOM TOÀN BỘ JS LỊCH HỌP VÀ UPLOAD
================================================= */

$(document).ready(function(){

    /* ===============================
       NAV TAB CONTROLLER
    ================================ */
    $('#meetingNav .nav-link').on('click', function () {

        if ($(this).hasClass('disabled')) return;

        // Active tab
        $('#meetingNav .nav-link').removeClass('active');
        $(this).addClass('active');

        // Hide all pages
        $('.tab-page').hide();

        // Show selected page
        const target = $(this).data('target');
        $('#' + target).fadeIn(150);

        if (target === 'tab-calendar') {
            $('#calendar').fullCalendar('render');
        }
    });

    /* ===============================
       MOMENT → TIẾNG VIỆT
    ================================= */
    moment.updateLocale('vi', {
        weekdays: [
            "Chủ nhật","Thứ hai","Thứ ba",
            "Thứ tư","Thứ năm","Thứ sáu","Thứ bảy"
        ],
        months: [
            "Tháng 1","Tháng 2","Tháng 3","Tháng 4","Tháng 5","Tháng 6",
            "Tháng 7","Tháng 8","Tháng 9","Tháng 10","Tháng 11","Tháng 12"
        ],
        week: { dow: 1 }
    });
    moment.locale('vi');

    /* ===============================
       XÁC ĐỊNH LOẠI HỌP
    ================================= */
    function detectLoaiHop(title) {
        title = title.toLowerCase();
        if (title.includes("giao ban")) return "giao_ban";
        if (title.includes("công đoàn")) return "cong_doan";
        if (title.includes("đào tạo")) return "dao_tao";
        if (title.includes("hội nghị")) return "hoi_nghi";
        return "khac";
    }

    function colorByLoai(loai) {
        switch (loai) {
            case "giao_ban": return "bg-danger";
            case "cong_doan": return "bg-success";
            case "dao_tao": return "bg-info";
            case "hoi_nghi": return "bg-warning";
            default: return "bg-primary";
        }
    }

    /* ===============================
       LẤY DỮ LIỆU DJANGO
    ================================= */
    let lichHopRaw = JSON.parse(
        document.getElementById("lichHopData").textContent
    );

    let calendarEvents = lichHopRaw.map(item => {
        let loai = detectLoaiHop(item.title);
        return {
            id: item.id,
            title: item.title,
            start: item.start,
            allDay: false,
            className: colorByLoai(loai),
            description: item.description,
            phong_hop: item.phong_hop
        };
    });

    /* ===============================
       TOOLTIP CHUNG
    ================================= */
    let tooltip = $('<div></div>').css({
        position: 'absolute',
        zIndex: 9999,
        background: '#000',
        color: '#fff',
        padding: '8px 10px',
        borderRadius: '6px',
        fontSize: '13px',
        display: 'none',
        maxWidth: '260px'
    }).appendTo('body');

    /* ===============================
       INIT FULLCALENDAR
    ================================= */
    $('#calendar').fullCalendar({
        locale: 'vi',
        firstDay: 1,
        defaultView: 'month',
        defaultDate: moment(),
        editable: false,
        eventLimit: true,
        events: calendarEvents,

        columnHeaderText: function(date) {
            const days = [
                'Chủ nhật',
                'Thứ hai',
                'Thứ ba',
                'Thứ tư',
                'Thứ năm',
                'Thứ sáu',
                'Thứ bảy'
            ];
            return days[date.day()];
        },
        
        header: {
            left: 'prev,next today',
            center: 'title',
            right: 'month,agendaWeek,agendaDay'
        },

        buttonText: {
            today: 'Hôm nay',
            month: 'Tháng',
            week: 'Tuần',
            day: 'Ngày'
        },

        timeFormat: 'HH:mm',
        axisFormat: 'HH:mm',
        allDayText: 'Cả ngày',

        eventMouseover: function (event, jsEvent) {
            tooltip.html(`
                <b>${event.title}</b><br>
                ${event.description || ""}<br>
                Phòng: ${event.phong_hop || '---'}<br>
                Thời gian: ${moment(event.start).format("HH:mm DD/MM/YYYY")}<br>
            `);

            tooltip.css({
                top: jsEvent.pageY + 10,
                left: jsEvent.pageX + 10
            }).fadeIn(200);
        },

        eventMouseout: function () {
            tooltip.fadeOut(100);
        },

        viewRender: function (view) {
            if (view.name === 'agendaWeek') {
                let start = view.start.clone();
                let end   = view.end.clone().subtract(1, 'day');
                $('.fc-center h2').html(
                    `Tuần từ ${start.format('DD/MM/YYYY')} đến ${end.format('DD/MM/YYYY')}`
                );
            }
            if (view.name === 'month') {
                $('.fc-center h2').html(view.start.format('MMMM YYYY'));
            }
        }
    });

    showNextMeeting(calendarEvents);
    setInterval(function () {
        showNextMeeting(calendarEvents);
    }, 60000);

    /* ===============================
       TOOLTIP CUSTOM CHO EVENT
    ================================= */
    $(document).on('mouseenter', '.event-box, .day-event', function (e) {
        tooltip.html(`
            <b>${$(this).data('title')}</b><br>
            ${$(this).data('desc')}<br>
            Phòng: ${$(this).data('phong')}<br>
            Thời gian: ${$(this).data('time')}<br>
        `);

        tooltip.css({
            top: e.pageY + 10,
            left: e.pageX + 10
        }).fadeIn(200);
    });

    $(document).on('mouseleave', '.event-box, .day-event', function () {
        tooltip.fadeOut(100);
    });

    /* ===============================
       CHUYỂN VIEW CUSTOM
    ================================= */
    $(document).on('click', '.fc-month-button', function () {
        $('#week-view, #day-view').hide();
        $('.fc-view-container').show();
    });

    $(document).on('click', '.fc-agendaWeek-button', function () {
        $('.fc-view-container, #day-view').hide();
        $('#week-view').show();
        renderWeekView(calendarEvents, moment().startOf('isoWeek'));
    });

    $(document).on('click', '.fc-agendaDay-button', function () {
        $('.fc-view-container, #week-view').hide();
        $('#day-view').show();
        renderDayView(calendarEvents);
    });

    /* ===============================
       UPLOAD FILE BÁO CÁO
    ================================= */
    $('.uploadForm').on('submit', function(e){
        e.preventDefault();

        let form = $(this);
        let meeting_id = form.data('meeting-id');
        let fileInput = form.find('input[name="FileBaoCao"]')[0];

        if (!fileInput.files.length) return alert("Vui lòng chọn file.");

        let formData = new FormData();
        formData.append('FileBaoCao', fileInput.files[0]);
        formData.append('meeting_id', meeting_id);
        formData.append('csrfmiddlewaretoken', form.find('input[name="csrfmiddlewaretoken"]').val());

        $.ajax({
            url: "{% url 'lich-hop:upload_report' %}",
            type: "POST",
            data: formData,
            processData: false,
            contentType: false,
            success: function(res){
                let popup = $('#upload-popup');
                popup.removeClass().addClass('alert')
                    .addClass(res.success ? 'alert-success' : 'alert-danger')
                    .text(res.message)
                    .fadeIn(200);

                setTimeout(function(){
                    popup.fadeOut(200, function(){
                        if(res.success){
                            history.back(); // quay về trang trước nếu thành công
                        }
                    });
                }, 3000);
            },
            error: function(){
                let popup = $('#upload-popup');
                popup.removeClass().addClass('alert alert-danger')
                    .text("Upload thất bại! Vui lòng thử lại.")
                    .fadeIn(200);

                setTimeout(function(){
                    popup.fadeOut(200, function(){
                        history.back(); // quay về trang trước
                    });
                }, 3000);
            }
        });
    });

});

/* ===============================
   SHOW NEXT MEETING
================================ */
function showNextMeeting(events) {

    const now = moment();

    let upcoming = events
        .map(e => ({ ...e, startMoment: moment(e.start) }))
        .filter(e => e.startMoment.isAfter(now))
        .sort((a, b) => a.startMoment - b.startMoment);

    if (!upcoming.length) {
        $('#next-meeting-alert').hide();
        return;
    }

    let next = upcoming[0];
    let diffMinutes = next.startMoment.diff(now, 'minutes');

    let diffText = diffMinutes < 60
        ? `còn ${diffMinutes} phút`
        : `còn ${Math.floor(diffMinutes / 60)} giờ ${diffMinutes % 60} phút`;

    $('#next-meeting-alert')
        .removeClass()
        .addClass(`alert alert-light ${next.className}`)
        .html(`
            <div class="title">
                <span class="bell-animate">🔔</span> Lịch họp sắp tới
            </div>
            <div><strong>${next.title}</strong></div>
            <div class="time">
                ${next.startMoment.format('HH:mm DD/MM/YYYY')} (${diffText})<br>
                Địa điểm họp: ${next.phong_hop || '---'}
            </div>
        `)
        .show();
}

/* ===============================
   RENDER WEEK VIEW
================================ */
function renderWeekView(events, startOfWeek) {

    const morningBody = $('#week-morning');
    const afternoonBody = $('#week-afternoon');

    morningBody.empty();
    afternoonBody.empty();

    function renderBlock(container, startHour, endHour) {
        for (let hour = startHour; hour <= endHour; hour++) {
            container.append(`
                <div class="hour-cell time-col">
                    <div class="hour-label">${hour.toString().padStart(2,'0')}:00</div>
                </div>
            `);
            for (let day = 0; day < 7; day++) {
                container.append(`
                    <div class="hour-cell" data-day="${day}" data-hour="${hour}"></div>
                `);
            }
        }
    }

    renderBlock(morningBody, 7, 11);
    renderBlock(afternoonBody, 13, 17);

    events.forEach(ev => {
        let start = moment(ev.start);
        if (!start.isBetween(startOfWeek, startOfWeek.clone().endOf('isoWeek'), null, '[]')) return;
        let dayIndex = start.isoWeekday() - 1;
        let hour = start.hour();
        let container = hour < 12 ? morningBody : afternoonBody;
        let cell = container.find(`.hour-cell[data-day="${dayIndex}"][data-hour="${hour}"]`);
        cell.append(`
            <div class="event-box ${ev.className}"
                data-title="${ev.title}"
                data-phong="${ev.phong_hop || ''}"
                data-time="${start.format('HH:mm DD/MM/YYYY')}"
                data-desc="${ev.description || ''}">
                ${ev.title}<br>${start.format('HH:mm')}
            </div>
        `);
    });
}

/* ===============================
   RENDER DAY VIEW
================================ */
function renderDayView(events) {

    const morningBody = $('#day-morning');
    const afternoonBody = $('#day-afternoon');

    morningBody.empty();
    afternoonBody.empty();

    const today = moment().startOf('day');

    $('#day-morning-date').text(today.format('DD/MM/YYYY'));
    $('#day-afternoon-date').text(today.format('DD/MM/YYYY'));

    events.forEach(ev => {
        let start = moment(ev.start);
        if (!start.isSame(today, 'day')) return;

        let hour = start.hour();
        let container = null;

        if (hour >= 7 && hour < 12) container = morningBody;
        else if (hour >= 13 && hour <= 17) container = afternoonBody;
        else return;

        container.append(`
            <div class="day-event ${ev.className}"
                data-title="${ev.title}"
                data-phong="${ev.phong_hop || ''}"
                data-time="${start.format('HH:mm DD/MM/YYYY')}"
                data-desc="${ev.description || ''}">
                <div class="day-event-title">${ev.title}</div>
                <div class="day-event-time">
                    ${start.format('HH:mm')} – Phòng: ${ev.phong_hop || '---'}
                </div>
            </div>
        `);
    });

    if (!morningBody.children().length) {
        morningBody.append(`<i>Không có lịch buổi sáng</i>`);
    }
    if (!afternoonBody.children().length) {
        afternoonBody.append(`<i>Không có lịch buổi chiều</i>`);
    }
}
