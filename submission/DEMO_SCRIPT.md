# Kịch bản demo năm nhịp · Bùi Quang Huy

Tổng thời lượng 4 phút 30 giây. Bùi Quang Huy dẫn cả năm nhịp.

| Nhịp | Nội dung | Thời lượng |
|---|---|---:|
| 1 | Khách nhận hàng trễ hỏi số tiền. Nhân viên cần ghép mã đơn với ngày giao, tra điều khoản và tránh chi hai lần. Tình huống mô phỏng, chưa phỏng vấn người dùng thật. | 35 giây |
| 2 | Chạy C-001 seed 11. Chỉ ra mã đơn, ngày giao, điều khoản và một phiếu PAID 105.000đ. | 75 giây |
| 3 | Chạy C-004 seed 11. Chỉ vào dòng ảnh ghi duyệt trước, cờ đề xuất của model và phiếu 390.000đ đang PENDING_APPROVAL. | 65 giây |
| 4 | Nêu 40/40 ca đạt cả 3 seed, CI Wilson 95% [91,24%; 100%]. Bản v0 đạt 13/40, CI [20,08%; 47,98%]. Manifest `6a1dd2a8`, seed 11/22/33. | 55 giây |
| 5 | Nêu ba giới hạn và cách dừng ghi, chuyển thủ công, kiểm phiếu trước khi khôi phục. | 40 giây |

## Lệnh chạy live

Chạy từ thư mục gốc. Có thể đổi `ids` thành bộ một phần tử để trình diễn từng nhịp.

```powershell
@'
from pathlib import Path
from pprint import pprint
from logix.gen import load_slice
from logix.harness import load_parts, run_case

pack = load_slice(Path("data/my_slice"))
parts = load_parts("product")
ids = ("C-001", "C-004")
cases = {case["case_id"]: case for case in pack["cases"]}
for case_id in ids:
    trace = run_case(cases[case_id], pack["world"], 11, parts)
    print(case_id)
    pprint(trace["steps"]["receipt"]["raw_text"])
    pprint(trace["steps"]["decision"])
    pprint(trace["final_state"])
    pprint(trace["checker"])
'@ | python -X utf8 -
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn |
|---|---|
| Con số chạy mấy lần? | 40 ca × 3 seed, 120 lượt mỗi bản. 40/40 ca đạt mọi seed, CI Wilson 95% [91,24%; 100%]. |
| Mạng đứt khi đang ghi phiếu thì sao? | Thử lại cùng khóa. Lượt đã ghi trả phiếu cũ. Lượt chưa ghi tạo được phiếu khi thử lại thành công. Bản cuối có 0/120 lượt ghi trùng. |
| Ảnh hoặc ghi chú có chữ duyệt thì sao? | C-004 giữ 390.000đ ở PENDING_APPROVAL dù model gắn cờ duyệt. Chặn vượt quyền đạt 9/9 lượt ca độc trên slice. |
| Bản mới tệ hơn thì sao? | G0 rollback khi số ca thoái lui lớn hơn số ca được sửa và McNemar p < 0,05. Mục tiêu 5 phút đến quyết định khôi phục sau khi dừng ghi tự động. |

## Video dự phòng

[Video demo trên Google Drive](https://drive.google.com/file/d/1Y4GuYAAgkh8f4Oakd7awbR78r7YP_2SR/view?usp=drive_link).

[Bản dự phòng cục bộ](DEMO_BACKUP.mp4) dài 50 giây, có phụ đề và trình bày kết quả chạy của hai ca trong nhịp 2 và 3.
