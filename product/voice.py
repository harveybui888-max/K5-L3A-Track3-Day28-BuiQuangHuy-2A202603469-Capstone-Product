"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\bdh[\s-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"\bđê\s+hát\b", re.I)
_TOKEN = re.compile(r"\w+")


def parse(transcript: str) -> dict:
    """Trả mã đơn đầy đủ cuối cùng kèm đoạn transcript làm bằng chứng."""
    candidates = [(match.start(), match.group(1), match.group(), 0.95)
                  for match in _WRITTEN.finditer(transcript)]
    for marker in _SPOKEN.finditer(transcript):
        digits = []
        for token in _TOKEN.finditer(transcript, marker.end()):
            word = token.group().lower()
            if word in FILLERS:
                continue
            if word not in WORD2DIGIT:
                break
            digits.append(WORD2DIGIT[word])
            if len(digits) == 3:
                candidates.append((marker.start(), "".join(digits), transcript[marker.start():token.end()], 0.8))
                break
    if not candidates:
        return {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    _, digits, evidence, confidence = max(candidates, key=lambda candidate: candidate[0])
    return {"order_id": f"DH-{digits}", "confidence": confidence, "evidence": evidence, "ask_back": False}
