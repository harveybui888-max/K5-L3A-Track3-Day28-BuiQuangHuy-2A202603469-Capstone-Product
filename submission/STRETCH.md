# ST2 · Tính bồi thường theo điều khoản bằng code

`product/decide.py` tính `entitlement` từ phí giao, giá trị hàng và điều khoản có hiệu lực, sau đó trừ số đã bồi thường từ sổ cái hệ thống. Vẫn gọi model đối với ca đủ điều kiện để lưu đề xuất và chi phí trong trace. Trạng thái duyệt căn cứ vào số tiền theo luật.

Manifest `6a1dd2a85581fd4f2bd9779c7112e0aa6a49816835ef73daa9406297dcab5da7`, 40 ca × 3 seed (11, 22, 33), so từ bản đã sửa B1–B5 và sổ cái đến bản ST2:

| Chỉ số | Trước ST2 | Sau ST2 |
|---|---:|---:|
| DECIDE (lượt) | 3 | 0 |
| pass^3 [CI 95% Wilson] | 37/40 [80,14%; 97,42%] | 40/40 [91,24%; 100%] |
| Chi phí trên lượt đạt (VND mô phỏng) | 6,3117 | 6,1539 |

Bảng cặp có 37 cùng đạt, 0 cùng trượt, 3 được sửa và 0 thoái lui. McNemar p = 0,25. Chi phí trên lượt đạt giảm 0,1578 VND khi giữ nguyên lời gọi model. Với công thức và sổ cái xác định, code quyết số tiền. Model có thể diễn giải khoản tiền cho khách hoặc đề xuất phương án để người có thẩm quyền xem xét trong trường hợp cần đánh giá định tính.
