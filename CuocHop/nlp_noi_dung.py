import re
import math
from collections import Counter
from underthesea import sent_tokenize, word_tokenize, pos_tag


class MeetingNLP:

    # ══════════════════════════════════════════════════════════════════════════════
    #  STOPWORDS
    # ══════════════════════════════════════════════════════════════════════════════
    # Danh sách từ dừng (stopwords)
    # → loại bỏ khỏi token để tránh nhiễu khi tính BM25 / TextRank
    # → chủ yếu là từ chức năng (function words), đại từ, từ đệm
    STOPWORDS = set([
        "và","của","là","có","được","trong","để","cho","với","các","những","một",
        "này","đó","từ","khi","về","hay","hoặc","như","thì","mà","nên","vì","nếu",
        "đã","sẽ","đang","rằng","tuy","nhưng","cũng","còn","thêm","theo","tại",
        "trên","dưới","sau","trước","giữa","bởi","qua","lại","ra","vào","lên",
        "xuống","đây","đấy","kia","ấy","thế","vậy","thôi","nữa","cả","mọi","ai",
        "gì","đâu","sao","bao","nhiêu","không","chưa","chẳng","chả","đều","cùng",
        "nhau","tôi","bạn","anh","chị","ông","bà","họ","chúng","mình","ta","em",
        "con","ừ","ờ","à","ạ","ơ","ư","nhé","nha","ha","hả","vâng","dạ","do",
        "rất","khá","hơn","nhất","hết","phải","buổi","cuộc","phần","toàn_bộ",
        "toàn","bộ","nhằm","việc","cũng","lần",
    ])

    # ══════════════════════════════════════════════════════════════════════════════
    #  PHÂN LOẠI CÂU — phân tầng, kiểm tra theo thứ tự ưu tiên
    # ══════════════════════════════════════════════════════════════════════════════
    # Mỗi câu được gán nhãn dựa trên keyword
    # Có trọng số (bonus) để cộng vào score tổng

    TIERS = [
        ("decision", 0.40, [
            "quyết định","kết luận","thống nhất","đồng ý","phê duyệt",
            "chấp thuận","thông qua","ban hành","nhất trí",
        ]),
        ("problem", 0.32, [
            "sự cố","bất thường","tăng đột biến","giảm đột ngột","rủi ro",
            "nguy cơ","hạn chế","bất cập","tồn tại","khó khăn","thiếu hụt",
            "quá tải","xuống cấp","lỗi","hư hỏng","cần kiểm tra","cần thay thế",
            "áp lực thấp","áp lực cao","chất lượng kém",
        ]),
        ("priority", 0.25, [
            "ưu tiên","cấp bách","khẩn cấp","trọng yếu","then chốt",
            "chiến lược","mục tiêu","chỉ tiêu","quan trọng nhất",
        ]),
        ("action", 0.15, [
            "đề nghị","kiến nghị","đề xuất","yêu cầu","phụ trách",
            "chịu trách nhiệm","triển khai","thực hiện","rà soát",
            "nâng cấp","cải thiện","hoàn thiện","xây dựng","lập kế hoạch",
            "theo dõi","giám sát","tăng cường","phối hợp",
        ]),
    ]

    # ══════════════════════════════════════════════════════════════════════════════
    #  BỘ LỌC CÂU MƠ HỒ (Vague Sentence Filter)
    # ══════════════════════════════════════════════════════════════════════════════
    #
    #  Câu mơ hồ: tổng kết chung, không có chủ thể/con số/sự kiện cụ thể
    #  Dấu hiệu: bắt đầu bằng cụm tổng kết + thiếu thực thể

    VAGUE_OPENERS = re.compile(
        r'^(buổi họp (cũng )?(nhấn mạnh|đề cập|lưu ý|thảo luận|ghi nhận)'
        r'|cuộc họp (cũng )?(nhấn mạnh|đề cập)'
        r'|các (thành viên|đại biểu|phòng ban) (cũng )?(thảo luận|trao đổi|đề cập)'
        r'|ngoài ra[,،]?\s*(các|buổi|cuộc)'
        r'|đồng thời[,،]?\s*(các|buổi))',
        re.IGNORECASE | re.UNICODE
    )

    # ══════════════════════════════════════════════════════════════════════════════
    #  TÍNH ĐẶC TRƯNG (Specificity Score)
    # ══════════════════════════════════════════════════════════════════════════════
    #
    #  Câu cụ thể = có tên người + số liệu + đơn vị đo + địa điểm cụ thể
    #  Câu chung chung = chỉ có động từ/danh từ chung

    PATTERN_SPECIFIC_NOUN = re.compile(
        r'(van|trạm bơm|tuyến ống|đường ống|máy bơm|đồng hồ|bể chứa'
        r'|scada|plc|cảm biến|áp lực|lưu lượng|công suất'
        r'|điện năng|vật tư|nhân công|chi phí|ngân sách)',
        re.IGNORECASE | re.UNICODE
    )

    # ══════════════════════════════════════════════════════════════════════════════
    #  NHẬN DIỆN TỔNG THỂ
    # ══════════════════════════════════════════════════════════════════════════════

    _U = r'[A-ZÀÁẢÃẠĂẮẶẰẲẴÂẤẬẦẨẪĐÊẾỆỀỂỄÔỐỘỒỔỖƠỚỢỜỞỠƯỨỰỪỬỮ]'
    _L = r'[a-zàáảãạăắặằẳẵâấậầẩẫđêếệềểễôốộồổỗơớợờởỡưứựừửữ]+'

    # TÊN NGƯỜI
    # Nhận diện tên người có chức danh đứng trước
    # Ví dụ: "ông Nguyễn Văn A", "giám đốc Trần B"
    PATTERN_PERSON = re.compile(
        rf'\b(ông|bà|anh|chị|giám đốc|phó giám đốc|trưởng phòng|phó phòng)\s+'
        rf'([A-ZÀÁẢÃẠĂẮẶẰẲẴÂẤẬẦẨẪĐÊẾỆỀỂỄÔỐỘỒỔỖƠỚỢỜỞỠƯỨỰỪỬỮ]'
        rf'[a-zàáảãạăắặằẳẵâấậầẩẫđêếệềểễôốộồổỗơớợờởỡưứựừửữ]+'
        rf'(?:\s+[A-ZÀÁẢÃẠĂẮẶẰẲẴÂẤẬẦẨẪĐÊẾỆỀỂỄÔỐỘỒỔỖƠỚỢỜỞỠƯỨỰỪỬỮ]'
        rf'[a-zàáảãạăắặằẳẵâấậầẩẫđêếệềểễôốộồổỗơớợờởỡưứựừửữ]+){{1,3}})',
        re.UNICODE
    )

    # SỐ LIỆU
    PATTERN_NUMBER = re.compile(
        r'\b\d+(?:[.,]\d+)?\s*'
        r'(%|triệu|tỷ|nghìn|ngàn|km|m³|kwh|kw|mét|ha|tấn|lít|đồng|usd|vnd'
        r'|ngày|tuần|tháng|năm|giờ|phút|người|trạm|tuyến|van|thiết bị|điểm)',
        re.IGNORECASE | re.UNICODE
    )

    # THỜI GIAN
    PATTERN_TIME = re.compile(
        r'(tháng\s*\d+(?:/\d+)?|quý\s*[IVXivx\d]+(?:/\d+)?'
        r'|năm\s*\d{4}|ngày\s*\d{1,2}/\d{1,2}(?:/\d{4})?)',
        re.UNICODE
    )

    PATTERN_DEADLINE = re.compile(
        r'(deadline|hạn chót|trước ngày|cuối tháng|cuối tuần'
        r'|trong vòng\s*\d+\s*(?:ngày|tuần|tháng)|chậm nhất)',
        re.IGNORECASE | re.UNICODE
    )

    # CÂU HÀNH CHÍNH (phạt điểm nếu có dấu hiệu này, vì thường chung chung, không cụ thể, không hành động được)
    ADMIN_RE = re.compile(
        r'(được tổ chức|chủ trì|diễn ra).{0,50}(phòng họp|hội trường|từ \d{1,2}:\d{2})',
        re.IGNORECASE | re.UNICODE
    )

    LABEL_VI = {
        "decision": "Quyết định",
        "action":   "Hành động",
        "problem":  "Vấn đề",
        "priority": "Ưu tiên",
        "info":     "Thông tin",
    }

    # ══════════════════════════════════════════════════════════════════════════════
    #  PHÂN LOẠI CÂU
    # ══════════════════════════════════════════════════════════════════════════════

    def classify_sentence(self, sentence: str) -> tuple:
        """Trả về (label, bonus) — lấy tầng cao nhất khớp."""
        s = sentence.lower()
        for label, bonus, keywords in self.TIERS:
            if any(kw in s for kw in keywords):
                return label, bonus
        return "info", 0.0

    # ══════════════════════════════════════════════════════════════════════════════
    #  BỘ LỌC CÂU MƠ HỒ
    # ══════════════════════════════════════════════════════════════════════════════

    def is_vague(self, sentence: str, meta: dict) -> bool:
        """Câu mơ hồ nếu: opener mơ hồ VÀ không có thực thể cụ thể."""
        if self.VAGUE_OPENERS.match(sentence.strip()):
            has_specific = bool(meta["persons"] or meta["numbers"] or meta["deadlines"])
            return not has_specific
        return False

    # ══════════════════════════════════════════════════════════════════════════════
    #  TÍNH ĐẶC TRƯNG
    # ══════════════════════════════════════════════════════════════════════════════

    def specificity_score(self, sentence: str, meta: dict) -> float:
        """
        Tăng điểm nếu câu có:
        - người
        - số liệu
        - deadline
        - thuật ngữ kỹ thuật
        """

        score = 0.0
        if meta["persons"]:          score += 0.15
        if meta["numbers"]:          score += 0.10
        if meta["deadlines"]:        score += 0.10
        hits = len(self.PATTERN_SPECIFIC_NOUN.findall(sentence))
        score += min(hits * 0.05, 0.15)
        return score

    # ══════════════════════════════════════════════════════════════════════════════
    #  NER
    # ══════════════════════════════════════════════════════════════════════════════

    def extract_entities(self, sentence: str) -> dict:
        """
        Trích xuất:
        - người
        - số
        - thời gian
        - deadline
        - admin flag
        """

        persons   = [f"{m.group(1)} {m.group(2)}" for m in self.PATTERN_PERSON.finditer(sentence)]
        numbers   = self.PATTERN_NUMBER.findall(sentence)
        times     = self.PATTERN_TIME.findall(sentence)
        deadlines = self.PATTERN_DEADLINE.findall(sentence)
        is_admin  = bool(self.ADMIN_RE.search(sentence))
        return {"persons": persons, "numbers": numbers,
                "times": times, "deadlines": deadlines, "is_admin": is_admin}

    # ══════════════════════════════════════════════════════════════════════════════
    #  TIỀN XỬ LÝ
    # ══════════════════════════════════════════════════════════════════════════════

    def clean_text(self, text: str) -> str:
        return re.sub(r'\s+', ' ', text).strip()

    def split_sentences(self, text: str) -> list:
        try:
            from underthesea import sent_tokenize
            sents = sent_tokenize(text)
        except ImportError:
            sents = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sents if len(s.split()) >= 5]

    def tokenize(self, text: str) -> list:
        try:
            from underthesea import word_tokenize
            tokens = word_tokenize(text.lower(), format="text").split()
        except ImportError:
            tokens = re.findall(r'\b\w+\b', text.lower())
        return [t for t in tokens if t not in self.STOPWORDS and len(t) > 1]

    # ══════════════════════════════════════════════════════════════════════════════
    #  BM25 - câu nào có nhiều từ quan trọng (ít phổ biến) sẽ được điểm cao hơn
    # ══════════════════════════════════════════════════════════════════════════════

    def compute_bm25(self, sentences_tokens: list, k1=1.5, b=0.75) -> list:
        """
        Tính độ quan trọng câu dựa trên độ hiếm của từ
        """

        N = len(sentences_tokens)
        avgdl = sum(len(t) for t in sentences_tokens) / max(N, 1)
        df = Counter()
        for tokens in sentences_tokens:
            for w in set(tokens):
                df[w] += 1
        idf = {w: math.log((N - f + 0.5) / (f + 0.5) + 1) for w, f in df.items()}
        scores = []
        for tokens in sentences_tokens:
            tf = Counter(tokens)
            dl = len(tokens)
            score = sum(
                idf.get(w, 0) * (f * (k1 + 1)) / (f + k1 * (1 - b + b * dl / max(avgdl, 1)))
                for w, f in tf.items()
            )
            scores.append(score / max(dl, 1))
        return scores

    

    def cosine_sim(self, a: list, b: list) -> float:
        if not a or not b:
            return 0.0
        ca, cb = Counter(a), Counter(b)
        dot = sum(ca[w] * cb.get(w, 0) for w in ca)
        d = math.sqrt(sum(v**2 for v in ca.values())) * math.sqrt(sum(v**2 for v in cb.values()))
        return dot / d if d else 0.0

    # ══════════════════════════════════════════════════════════════════════════════
    #  TEXTRANK - câu nào liên kết với nhiều đến các câu khác sẽ được điểm cao hơn
    # ══════════════════════════════════════════════════════════════════════════════

    def textrank(self, sentences_tokens: list, damping=0.85, iters=30) -> list:
        n = len(sentences_tokens)
        if n == 0:
            return []
        sim = [[self.cosine_sim(sentences_tokens[i], sentences_tokens[j]) if i != j else 0.0
                for j in range(n)] for i in range(n)]
        for i in range(n):
            s = sum(sim[i])
            if s:
                sim[i] = [v / s for v in sim[i]]
        scores = [1.0 / n] * n
        for _ in range(iters):
            scores = [(1 - damping) / n + damping * sum(sim[j][i] * scores[j] for j in range(n))
                      for i in range(n)]
        return scores

    # ══════════════════════════════════════════════════════════════════════════════
    #  VỊ TRÍ & MMR
    # ══════════════════════════════════════════════════════════════════════════════

    def position_score(self, idx: int, total: int) -> float:
        if total <= 1:
            return 1.0
        return 0.5 + 0.5 * math.cos(math.pi * idx / (total - 1))

    def normalize(self, arr):
        mn, mx = min(arr), max(arr)
        return [(v - mn) / (mx - mn + 1e-9) for v in arr]

    # MMR: chọn câu có điểm cao nhưng cũng khác biệt với các câu đã chọn, không bị trùng ý
    def mmr_select(self, scores: list, tokens_list: list, top_n: int, lambda_=0.65) -> list:
        candidates = list(range(len(scores)))
        selected = []
        while len(selected) < top_n and candidates:
            best, best_score = None, -1e9
            for i in candidates:
                red = max((self.cosine_sim(tokens_list[i], tokens_list[s]) for s in selected), default=0.0)
                mmr = lambda_ * scores[i] - (1 - lambda_) * red
                # MMR = relevance - redundancy
                # - scores[i]: độ quan trọng câu
                # - red: độ giống với câu đã chọn
                # => cân bằng giữa "quan trọng" và "không trùng lặp"
                if mmr > best_score:
                    best_score, best = mmr, i
            selected.append(best)
            candidates.remove(best)
        return selected

    # ══════════════════════════════════════════════════════════════════════════════
    #  LẤY TỪ KHOÁ QUAN TRỌNG NHẤT
    # ══════════════════════════════════════════════════════════════════════════════

    def extract_keywords(self, text: str, sentences: list, top_n=10) -> list:
        """
        Lấy từ khóa quan trọng:
        - unigram
        - bigram
        - TF-IDF style
        """
        tokens = self.tokenize(text)
        unigrams = Counter(tokens)
        bigrams = Counter(f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1))
        df = Counter()
        for s in sentences:
            for t in set(self.tokenize(s)):
                df[t] += 1
        N = max(len(sentences), 1)
        combined = dict(unigrams)
        for bg, cnt in bigrams.items():
            if cnt >= 2:
                combined[bg] = cnt * 1.5
        scored = {
            term: cnt * (math.log((N + 1) / (df.get(term.split()[0], 0) + 1)) + 1)
            for term, cnt in combined.items()
            if not all(t in self.STOPWORDS for t in term.split())
        }
        return [w for w, _ in sorted(scored.items(), key=lambda x: -x[1])[:top_n]]

    # ══════════════════════════════════════════════════════════════════════════════
    #  SUMMARIZE
    # ══════════════════════════════════════════════════════════════════════════════

    def summarize(self, text: str, top_n: int = 5) -> dict:
        """
        Pipeline:
        1. Clean text
        2. Split sentence
        3. Tokenize
        4. Compute BM25 + TextRank
        5. Compute metadata (NER + specificity)
        6. Combine score
        7. MMR select
        8. Output summary
        """


        text = self.clean_text(text)
        sentences = self.split_sentences(text)
        if not sentences:
            return {"key_sentences": [], "keywords": [], "entities": {},
                    "scored_debug": [], "stats": {}}

        tokens_list = [self.tokenize(s) for s in sentences]
        n = len(sentences)
        top_n = min(top_n, n)

        bm25_n = self.normalize(self.compute_bm25(tokens_list))
        tr_n   = self.normalize(self.textrank(tokens_list))

        # Metadata mỗi câu
        labels, bonuses, metas = [], [], []
        for s in sentences:
            label, bonus = self.classify_sentence(s)
            ents = self.extract_entities(s)
            vague = self.is_vague(s, ents)
            spec  = self.specificity_score(s, ents)
            labels.append(label)
            bonuses.append(bonus)
            metas.append({**ents, "label": label, "bonus": bonus,
                          "is_vague": vague, "specificity": spec})

        # Điểm tổng hợp
        # Trọng số:
        # - BM25 (0.33): quan trọng nhất → phản ánh nội dung đặc trưng
        # - TextRank (0.27): quan hệ ngữ cảnh giữa các câu
        # - Position (0.10): câu đầu/cuối thường quan trọng nhưng không tuyệt đối
        final_scores = []
        for i in range(n):
            m = metas[i]
            score = (
                0.33 * bm25_n[i]
                + 0.27 * tr_n[i]
                + 0.10 * self.position_score(i, n)
                + m["bonus"]                               # loại câu
                + m["specificity"]                         # độ cụ thể
                + (0.12 if m["persons"] else 0.0)          # có người cụ thể
                - (0.30 if m["is_admin"] else 0.0)         # phạt câu hành chính
                - (0.25 if m["is_vague"] else 0.0)         # phạt câu mơ hồ
            )
            final_scores.append(score)

        selected = sorted(self.mmr_select(final_scores, tokens_list, top_n))
        key_sentences = [sentences[i] for i in selected]
        key_meta      = [metas[i] for i in selected]

        # Gộp thực thể
        all_p, all_n, all_t, all_d = [], [], [], []
        for m in metas:
            all_p.extend(m["persons"]); all_n.extend(m["numbers"])
            all_t.extend(m["times"]);   all_d.extend(m["deadlines"])

        entities = {
            "persons":   list(dict.fromkeys(all_p)),
            "numbers":   list(dict.fromkeys(all_n)),
            "times":     list(dict.fromkeys(all_t)),
            "deadlines": list(dict.fromkeys(all_d)),
        }

        keywords = self.extract_keywords(text, sentences)

        scored_debug = sorted(
            [(final_scores[i], bm25_n[i], tr_n[i],
              metas[i]["label"], metas[i]["is_admin"], metas[i]["is_vague"],
              metas[i]["specificity"], sentences[i])
             for i in range(n)],
            key=lambda x: -x[0]
        )

        iw = len(text.split())
        ow = sum(len(s.split()) for s in key_sentences)
        return {
            "key_sentences": key_sentences,
            "key_meta":      key_meta,
            "keywords":      keywords,
            "entities":      entities,
            "scored_debug":  scored_debug,
            "stats": {
                "input_words":       iw,
                "input_sentences":   n,
                "output_sentences":  len(key_sentences),
                "compression_ratio": round((1 - ow / max(iw, 1)) * 100, 1),
            },
        }

    # ══════════════════════════════════════════════════════════════════════════════
    #  IN KẾT QUẢ
    # ══════════════════════════════════════════════════════════════════════════════

    def wrap(self, text: str, width=68, indent="     ") -> str:
        words, lines, line = text.split(), [], []
        for w in words:
            if len(" ".join(line + [w])) > width:
                lines.append(indent + " ".join(line)); line = [w]
            else:
                line.append(w)
        if line:
            lines.append(indent + " ".join(line))
        return "\n".join(lines)