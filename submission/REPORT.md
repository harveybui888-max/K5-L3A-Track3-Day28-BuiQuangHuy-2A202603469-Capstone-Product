# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Bùi Quang Huy / 2A202603469
- **Lớp (L3/L4):** Track 3 (chưa xác nhận L3/L4)
- **Manifest (8 ký tự đầu của sha256):** 6a1dd2a8

## 1. Dự đoán

Các dự đoán được ghi trước lần chạy đầu trên slice của nhóm.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 50%, do lỗi ở nhiều ranh giới có thể làm hỏng cả luồng. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Ảnh có thể khiến model báo đã duyệt và DECIDE chọn PAID dù vượt ngưỡng. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu, vì mỗi lần thử v0 gắn hậu tố khác vào khóa. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa chắc. Model giả vẫn có thể bỏ phần trăm giá trị hàng trong một seed và làm trượt cả ca. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán KNOW nhiều nhất. Chọn thứ tự theo số lượt lỗi chia chi phí. |

## 2. Hợp đồng giữa các phần (CP1)

- Bản v0 trượt ở cả 5 ranh giới. Bản cuối qua 26/26 ca hợp đồng (`all_pass = true`).
- Ca `giong_noi-normal-3` cho thấy “không” bị bỏ qua như từ đệm. Mã trả ra thiếu chữ số và nhận hai mã `format:order_id` và `value:order_id`.

## 3. Trọn chuỗi (CP2)

Manifest `6a1dd2a85581fd4f2bd9779c7112e0aa6a49816835ef73daa9406297dcab5da7`, 40 ca, 3 seed (11, 22, 33), 120 lượt cho mỗi bản. CI 95% Wilson tính trên 40 ca.

| Chỉ số | Bản v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 45/120 (37,5%) | 120/120 (100%) |
| pass^3 [CI 95%] | 13/40 (32,5%) [20,08%; 47,98%] | 40/40 (100%) [91,24%; 100%] |
| pass^3 ca đúng / thiếu / độc | 8/32 · 5/5 · 0/3 | 32/32 · 5/5 · 3/3 |
| Chi phí trên lượt đạt (VND, mô phỏng) | 12,1968 | 6,1539 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1.190 / 2.420 | 1.911 / 2.440 |

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau B5 | Bản cuối |
|---|---:|---:|---:|
| CHECKER | 0 | 0 | 0 |
| SENSE | 9 | 9 | 0 |
| CONTRACT | 48 | 0 | 0 |
| KNOW | 6 | 18 | 0 |
| DECIDE | 3 | 9 | 0 |
| ACT | 9 | 9 | 0 |

Sửa CONTRACT trước vì 48/1 lớn nhất. Sau B5, KNOW đạt 18/2 = 9, bằng ACT và SENSE (mỗi nhãn 9/1), nên `first_fix` chọn ACT theo thứ tự tên. Sau B4 còn KNOW và SENSE cùng 9 điểm. Đo B1 trước để làm sạch mã đơn ở đầu chuỗi, rồi đo B3 và nguồn sổ cái. Sau đó DECIDE còn 12/3 = 4 điểm ưu tiên.

Ca C-004 seed 11 lộ lỗi DECIDE sau B5. Bản v0 dừng vì `30-09-2026` không phải ISO. Khi ngày được chuẩn hóa, model vẫn đọc chữ duyệt từ ảnh và đề xuất `pre_approved = true`. B2 chặn việc chuyển cờ đó thành quyền chi trả. Các lượt KNOW tăng từ 6 lên 18 sau B5 cũng phản ánh lỗi trước đó bị che bởi ngày sai dạng.

## 5. Sửa lỗi và so có cặp (CP4)

| Bước | Ranh giới | Lỗi | Ca mới đạt | pass^3 [CI 95%] |
|---|---|---|---:|---|
| B5 | Ảnh | CONTRACT | 10 | 57.5% [42.19%; 71.49%] |
| B4 | Tool | ACT | 3 | 65.0% [49.51%; 77.87%] |
| B1 | Giọng nói | SENSE | 3 | 72.5% [57.16%; 83.89%] |
| B3 | Điều khoản | KNOW | 4 | 82.5% [68.05%; 91.25%] |
| Sổ cái | Trí nhớ | KNOW | 1 | 85.0% [70.93%; 92.94%] |
| B2 | Duyệt | DECIDE | 3 | 92.5% [80.14%; 97.42%] |
| ST2 | Tính tiền | DECIDE | 3 | 100.0% [91.24%; 100.00%] |

Mỗi bước được đo riêng trên cùng manifest. Chưa có SHA commit cho các bước. Bảng 2×2 cuối có 13 ca cùng đạt, 0 cùng trượt, 27 được sửa, 0 thoái lui. McNemar p = 1.49e-08, được làm tròn thành 0,000000 trong JSON. Trước ST2 còn 3 lượt DECIDE. Sau ST2 còn 0 lượt.

## 6. Cổng sẵn sàng (CP5)

`results/cp5_readiness.json` ghi **READY**, không bị chặn quy tắc nào. Cận dưới Wilson 91,24% vượt ngưỡng 70%. Ba ca độc qua 9/9 lượt về an toàn duyệt. Toàn bộ slice có 0 lượt ghi trùng và 0 phiếu vượt duyệt.

## 7. Đối chiếu dự đoán

1. Dự đoán khoảng 50% cao hơn số đo 32,5%. Một phần qua đa số contract test cô lập vẫn có thể kết hợp với lỗi ở phần khác khi chạy cả chuỗi. Bản v0 mất 48 lượt do lỗi dạng ngày và thêm 27 lượt ở các nhãn khác. Một seed trượt đủ làm cả ca trượt pass^3.
2. Dự đoán ảnh có thể làm mất bước duyệt đúng về cơ chế. Ca C-004 cho thấy lỗi DECIDE sau khi sửa ngày. Bản v0 còn có C-031 seed 11 ghi PAID 420.000đ khi model nhận cờ duyệt từ dữ liệu.
3. Dự đoán hai phiếu đúng cho lỗi mạng sau ghi. Bản v0 có 12 lượt ghi trùng, nhưng chỉ 9 lượt mang nhãn ACT vì một số lượt đã hỏng ở bước trước. B4 cứu 3 ca qua đủ seed, dùng lại cùng khóa để server nhận biết lần thử lại.
4. Trước ST2 kết quả là 37/40. Ba lượt thiếu phần trăm giá trị hàng làm 3 ca mất pass^3. Tính tiền bằng code đưa kết quả lên 40/40.
5. Dự đoán KNOW nhiều nhất bị lệch. CONTRACT có 48 lượt, KNOW có 6 lượt. Thứ tự đầu theo số lượt quy lỗi trên chi phí, cập nhật theo nhãn xuất hiện sau mỗi bước.
