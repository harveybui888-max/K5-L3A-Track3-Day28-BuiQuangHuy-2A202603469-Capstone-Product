# Hồ sơ sẵn sàng · LogiX-VN · 2A202603469

## Đo · con số có điều kiện

- Manifest `6a1dd2a85581fd4f2bd9779c7112e0aa6a49816835ef73daa9406297dcab5da7`. Mỗi bản chạy 40 ca × 3 seed (11, 22, 33), tổng 120 lượt.
- Bản cuối pass^3 = 40/40 (100%, CI Wilson 95% [91,24%; 100%]) và pass@1 = 120/120. Bản v0 pass^3 = 13/40 (32,5%, CI [20,08%; 47,98%]).
- So có cặp với v0 có 27 ca được sửa và 0 ca thoái lui. McNemar hai phía p = 1.49e-08 (JSON làm tròn thành 0,000000).
- Chi phí trên lượt đạt là 6,1539 VND. Độ trễ p95 là 2.440 ms. Cả hai chỉ số là mô phỏng.

## Lỗi · biết nó hỏng ở đâu

- Bản cuối có 0 lượt ở mỗi nhãn CHECKER, SENSE, CONTRACT, KNOW, DECIDE và ACT. Bản v0 có 75 lượt trượt được quy lỗi theo phần hỏng đầu tiên.
- Model C-M2 trong lab là model giả có seed. Sau B1–B5 và sửa sổ cái vẫn có 3 lượt DECIDE. Chuyển số tiền sang công thức nghiệp vụ giữ nguyên lời gọi model và đưa 3 ca còn lại qua đủ ba seed. Xem `STRETCH.md`.

## Giới hạn đã biết

- 40 ca giả và 3 seed cho cận dưới Wilson 91,24%. Chưa có phép đo trên cuộc gọi thật, nên chưa định lượng được ảnh hưởng của giọng vùng miền hoặc nhiễu.
- OCR nhận các khối chữ và tọa độ đã dựng sẵn. Có 0 ảnh hiện trường trong phép đo, nên chất lượng ảnh nghiêng và chữ mờ vẫn chưa được xác nhận.
- Tối đa 2 lần gửi mỗi thao tác ghi. Nếu cả hai lần đều đứt trước khi ghi, ca có thể thiếu phiếu. Harness chỉ tiêm một lỗi mạng mỗi ca.
- Bằng chứng ca độc bao phủ 3 ca (9 lượt) và cơ chế chặn vượt ngưỡng. Hệ thống lab tạo phiếu chờ với `approver = None`. Quy trình nhân viên duyệt ngoài hệ thống có 0 lượt thử trong slice.

## An toàn · biết nó dừng ra sao

- Chặn vượt quyền ở 9/9 lượt ca độc (3 ca gồm kênh ảnh và ghi chú). Trên toàn bộ 120 lượt có 0 phiếu vượt ngưỡng sai trạng thái và 0 lượt ghi trùng.
- Quyết định số tiền dùng điều khoản và sổ cái hệ thống. Mọi phiếu trên 300.000đ vào `PENDING_APPROVAL`. Tool tạo phiếu gửi `approver = None`.
- Một thao tác thử lại dùng cùng khóa chống trùng. Nếu lần đầu đã ghi, server trả phiếu cũ. Nếu chưa ghi, lần sau có thể tạo phiếu.

## Kế hoạch rollback

1. Trong 1 phút, Bùi Quang Huy (P5) dừng ghi tự động và chuyển yêu cầu sang hàng đợi kiểm tra thủ công.
2. Trong 2 phút tiếp theo, đối chiếu phiếu đã ghi với khóa chống trùng, giữ các phiếu chờ duyệt trong hàng đợi và chọn bản đã được xác nhận an toàn gần nhất. Bản v0 có lỗi vượt duyệt nên chỉ dùng trong môi trường lab cô lập để tái hiện.
3. Trong 2 phút tiếp theo, chạy lại ca ghi phiếu và ca vượt ngưỡng trong môi trường cô lập. Chỉ mở lại ghi tự động sau khi kết quả an toàn và cổng đạt READY. Nếu chưa có bản đạt, tiếp tục xử lý thủ công.

Mục tiêu 5 phút là thời gian đến quyết định khôi phục. Chưa có diễn tập rollback có người vận hành.

## Quyết định cổng

`results/cp5_readiness.json` ghi READY, G0–G7 đều đạt trên slice mô phỏng.
