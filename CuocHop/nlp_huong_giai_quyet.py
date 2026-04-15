import re
import unicodedata
from collections import Counter


class OpinionNLP:

    # ─────────────────────────────────────────────
    # KEYWORD SETS
    # ─────────────────────────────────────────────
    _STRONG_ACTION = {
        "đề xuất","yêu cầu","kiến nghị","cần","phải","triển khai","thực hiện",
        "nâng cấp","cải thiện","đào tạo","đánh giá","kiểm tra","hoàn thành",
        "nghiên cứu","áp dụng","đề nghị","xây dựng","tăng cường","nâng cao",
        "phát triển","cải tiến","đẩy mạnh","rà soát","cập nhật",
    }
    _PRIORITY   = {"ưu tiên","khẩn cấp","gấp","ngay","trước mắt","đặc biệt","quan trọng"}
    _PROBLEM    = {"sự cố","rủi ro","nguy cơ","lỗi","quá tải","thiếu hụt","chậm trễ","khó khăn","tiềm ẩn"}
    _DECISION   = {"kết luận","quyết định","thống nhất","phê duyệt","chấp thuận"}

    _POS_WORDS  = {"hiệu quả","tốt","tích cực","bền vững","nhanh chóng","chính xác","kịp thời","đồng bộ"}
    _NEG_WORDS  = {"nghiêm trọng","khó khăn","chậm trễ","thiếu hụt","sự cố","rủi ro","nguy cơ","tiềm ẩn"}

    DOMAIN_WORDS = [
        "hệ thống","quy trình","dự án","tiến độ","ngân sách","chất lượng",
        "vận hành","áp lực","lưu lượng","truyền thông","phối hợp","cơ sở hạ tầng",
        "thiết bị","nền tảng","dữ liệu","năng lượng","chi phí","hiệu quả",
    ]

    _NUM_RE = re.compile(
        r'\b\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?\s*'
        r'(?:%|triệu|tỷ|nghìn|km|m²|m³|ha|tấn|lít|kg|kw|usd|vnd|đồng)?',
        re.IGNORECASE
    )

    _TITLE_PAT  = r"(?:ông|bà|anh|chị|ts\.?|ths\.?|gs\.?|ks\.?|cn\.?)"
    _SPEAKER_RE = re.compile(
        rf'(?m)^[ \t]*(?P<title>(?:ông|bà|anh|chị|ts\.?|ths\.?|gs\.?|ks\.?|cn\.?))\s+(?P<name>[^\n:{{}}]{{2,40}}?)\s*:',
        re.IGNORECASE
    )

    # ─────────────────────────────────────────────
    # 1. TEXT NORMALIZATION
    # ─────────────────────────────────────────────
    def normalize_text(self, text: str) -> str:
        text = unicodedata.normalize("NFC", text)
        text = re.sub(r'\r\n|\r', '\n', text)
        # CHỈ strip bullet/quote ở đầu dòng, KHÔNG xoá speaker prefix
        text = re.sub(r'^[ \t]*[>•\-\+]+[ \t]+', '', text, flags=re.MULTILINE)
        text = re.sub(r'[ \t]+', ' ', text)
        return text.strip()

    # ─────────────────────────────────────────────
    # 2. ENTITY EXTRACTION
    # ─────────────────────────────────────────────
    def extract_entities(self, s: str) -> dict:
        return {
            "numbers": self._NUM_RE.findall(s),
            "dates":   re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', s),
        }

    # ─────────────────────────────────────────────
    # 3. KEYWORD HELPERS
    # ─────────────────────────────────────────────
    def has_kw(self, s: str, kw: str) -> bool:
        return bool(re.search(r'(?<!\w)' + re.escape(kw) + r'(?!\w)', s, re.IGNORECASE))

    def is_negation(self, s: str) -> bool:
        return bool(re.search(r'\b(không|chưa|không cần|chưa cần)\b', s, re.IGNORECASE))

    # ─────────────────────────────────────────────
    # 4. CLASSIFY OPINION
    # ─────────────────────────────────────────────
    def classify_opinion(self, sentence: str):
        s = sentence.lower()
        if self.is_negation(s):
            return "info", 0.1

        scores = {}
        def count_hits(kws):
            return sum(1 for kw in kws if self.has_kw(s, kw))

        if (h := count_hits(self._STRONG_ACTION)):
            scores["action"]   = 0.62 * (1 + 0.12 * (h - 1))
        if (h := count_hits(self._PRIORITY)):
            scores["priority"] = 0.48 * (1 + 0.10 * (h - 1))
        if (h := count_hits(self._PROBLEM)):
            scores["problem"]  = 0.38 * (1 + 0.10 * (h - 1))
        if count_hits(self._DECISION):
            scores["decision"] = 0.52

        if not scores:
            return "info", 0.1

        # action beats problem
        if "action" in scores:
            scores.pop("problem", None)

        # boost action khi có mệnh đề mục đích
        if re.search(r'\b(để|nhằm|giúp|tránh|từ đó|đồng thời)\b', s):
            if "action" in scores:
                scores["action"] += 0.18

        best = max(scores, key=scores.get)
        return best, round(scores[best], 3)

    # ─────────────────────────────────────────────
    # 5. SPEAKER PARSING
    # ─────────────────────────────────────────────
    def normalize_name(self, title: str, name: str):
        # Bỏ title lẫn trong name (nếu có)
        name = re.sub(self._TITLE_PAT, '', name, flags=re.IGNORECASE).strip()
        name = re.sub(r'\s+', ' ', name)
        return title.strip().title(), name.title()

    def parse_opinion_block(self, text: str) -> list[dict]:
        text = self.normalize_text(text)
        matches = list(self._SPEAKER_RE.finditer(text))

        if not matches:
            # Debug hint
            print("[DEBUG] Không tìm thấy speaker nào. Kiểm tra định dạng 'Ông/Bà Tên: ...'")
            return []

        results = []
        for i, m in enumerate(matches):
            title, name = self.normalize_name(m.group("title"), m.group("name"))
            start = m.end()
            end   = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            utterance = text[start:end].strip()
            if len(utterance) > 15:
                results.append({
                    "speaker":   name,
                    "title":     title,
                    "utterance": utterance,
                })
        return results

    # ─────────────────────────────────────────────
    # 6. CLAUSE SPLITTING & SCORING
    # ─────────────────────────────────────────────
    def split_clauses(self, text: str) -> list[str]:
        # Tách tại dấu chấm, chấm phẩy, xuống dòng — giữ mệnh đề đủ dài
        text = re.sub(
            r',\s*(?=(và\s+)?(để|nhằm|giúp|tránh|từ đó|đồng thời))',
            '; ', text, flags=re.IGNORECASE
        )
        parts = re.split(r'(?<=[.!?;])\s+|\n+', text)
        clauses = [p.strip() for p in parts if len(p.split()) >= 5]
        return clauses if clauses else [text.strip()]

    def score_clause(self, clause: str):
        label, base = self.classify_opinion(clause)
        ents  = self.extract_entities(clause)
        score = base
        lower = clause.lower()

        if re.search(r'^(cần|đề xuất|yêu cầu|kiến nghị|phải|đề nghị|nghiên cứu|xây dựng|tăng cường|nâng cao)', lower):
            score += 0.22
        if re.match(r'^(để|nhằm|giúp)', lower):
            score -= 0.15
        if any(self.has_kw(lower, w) for w in self.DOMAIN_WORDS):
            score += 0.08
        if ents["numbers"]:
            score += 0.12

        return label, round(max(score, 0.1), 3), ents

    def normalize_compare(self, text: str) -> str:
        return re.sub(r'\W+', ' ', text.lower()).strip()

    # ─────────────────────────────────────────────
    # 7. SENTIMENT SCORING
    # ─────────────────────────────────────────────
    def sentiment_score(self, text: str) -> float:
        lower = text.lower()
        pos = sum(1 for w in self._POS_WORDS if self.has_kw(lower, w))
        neg = sum(1 for w in self._NEG_WORDS if self.has_kw(lower, w))
        raw = (pos - neg) / max(pos + neg, 1)
        return round(raw, 2)

    # ─────────────────────────────────────────────
    # 8. MAIN SUMMARIZE
    # ─────────────────────────────────────────────
    def summarize(self, text: str) -> dict:
        entries = self.parse_opinion_block(text)
        if not entries:
            return {"results": [], "top_actions": [], "top_priorities": [], "stats": Counter()}

        results    = []
        all_points = []

        for e in entries:
            clauses = self.split_clauses(e["utterance"])
            scored  = []
            for c in clauses:
                label, sc, ents = self.score_clause(c)
                scored.append({
                    "text":      c,
                    "label":     label,
                    "score":     sc,
                    "sentiment": self.sentiment_score(c),
                    "entities":  ents,
                })
            scored.sort(key=lambda x: -x["score"])
            results.append({**e, "points": scored[:3]})
            all_points.extend(scored)

        def top(label: str, n: int = 5) -> list[str]:
            seen = set()
            out  = []
            for p in sorted(all_points, key=lambda x: -x["score"]):
                key = self.normalize_compare(p["text"])
                if p["label"] == label and key not in seen:
                    seen.add(key)
                    out.append(p["text"])
                    if len(out) >= n:
                        break
            return out

        return {
            "results":         results,
            "top_actions":     top("action"),
            "top_priorities":  top("priority"),
            "top_problems":    top("problem"),
            "top_decisions":   top("decision"),
            "stats":           Counter(p["label"] for p in all_points),
            "sentiment_avg":   round(
                sum(p["sentiment"] for p in all_points) / len(all_points), 3
            ) if all_points else 0,
        }