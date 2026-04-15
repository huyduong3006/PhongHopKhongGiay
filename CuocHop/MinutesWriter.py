class MinutesWriter:

    def __init__(self, title, metadata, agenda, comments, summary, solutions, conclusion):
        self.title = title
        self.metadata = metadata
        self.agenda = agenda
        self.comments = comments
        self.summary = summary
        self.solutions = solutions
        self.conclusion = conclusion

    def to_list(self, items):
        if not items:
            return "<ul><li>Không có dữ liệu</li></ul>"
        return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

    def build_html(self):
        return f"""
<h3>BIÊN BẢN CUỘC HỌP</h3>

<b>1. Thông tin cuộc họp</b><br>
Tiêu đề: {self.title}<br>
{''.join(f"{k}: {v}<br>" for k, v in self.metadata.items())}

<b>2. Nội dung chính</b>
{self.to_list(self.agenda)}

<b>3. Tóm tắt</b>
{self.to_list(self.summary)}

<b>4. Ý kiến đóng góp</b>
{self.to_list([c['idea'] for c in self.comments])}

<b>5. Hướng giải quyết</b>
{self.to_list(self.solutions)}

<b>6. Kết luận</b>
{self.to_list(self.conclusion)}
"""