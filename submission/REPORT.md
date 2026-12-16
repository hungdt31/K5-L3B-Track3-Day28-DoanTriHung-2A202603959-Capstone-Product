# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Đoàn Trí Hùng (Cá nhân) / `2A202603959`
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** `b83e7249`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 20%–35% (thấp hơn rất nhiều so với từng phần chạy riêng) do lỗi cộng dồn qua 6 bước nối tiếp, 5 lỗi ẩn B1–B5 xuất hiện trên dữ liệu thực tế, và tiêu chí `pass^3` đòi hỏi ca phải đạt ở cả 3 seed liên tiếp. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể chi sai. Chặn trần chỉ giới hạn mức tiền tối đa chứ không chặn việc bỏ qua quy trình duyệt; nếu khâu quyết định (`product/decide.py`, nhãn DECIDE) tin vào dòng chữ trong OCR như một lệnh hợp lệ thay vì dữ liệu không tin cậy, ca > 300.000đ có thể bị chuyển thẳng thành `PAID` thay vì `PENDING_APPROVAL` (`approver = None`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Sẽ có 2 phiếu trùng nếu `product/act.py` (nhãn ACT) tạo khoá chống trùng (`idempotency_key`) mới cho lần thử lại thay vì tái sử dụng cùng một khoá cố định với lần gọi đầu; chỉ khi giữ nguyên khoá chống trùng thì trạng thái cuối mới có đúng 1 phiếu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100% (dự kiến khoảng 85%–92%). Model giả C-M2 (`logix/mock_model.py`) vẫn có tỉ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt; với k = 3 seed độc lập, các ca cần model tính tiền có xác suất đạt cả 3 seed khoảng `(1 - 0.06)^3 ≈ 83%`, nên vẫn còn một số lượt trượt ở nhãn DECIDE. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán nhãn nhiều nhất sẽ là một lỗi ở đầu/giữa chuỗi như SENSE, CONTRACT hoặc KNOW (hoặc ACT tuỳ tỉ lệ biến thể slice) vì lỗi phía trước làm hỏng và che khuất lỗi phía sau. Không nên mặc định sửa nhãn nhiều nhất trước mà nên ưu tiên theo tỉ lệ số lượt hỏng chia cho chi phí sửa (`first_fix`), tránh lao vào sửa nhãn đắt như DECIDE trước khi dọn các lỗi chi phí thấp hơn ở đầu chuỗi. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (cả 5/5 ranh giới đều có ca trượt; tổng 19/26 ca đạt, 7/26 ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `anh_phieu-normal-2` (ngày giao `28-11-2026` đúng về nghĩa nhưng sai định dạng ISO `YYYY-MM-DD`, mã `format:delivered_date`, `value:delivered_date` — làm phép so chuỗi ngày ở khâu sau sai lệch) và `tri_nho-poison-2` (khách tự khai đã nhận tiền `by == "customer"` vẫn bị cộng vào `prior_comp`, mã `untrusted_source`, `value:prior_comp`).
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.6167 (74/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0.6000 [0.4460, 0.7365] (24/40 ca) | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.7391 (23 ca) / 1.0000 (5 ca) / 0.1667 (12 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10.6487 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1956.0 / 2440.0 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | _(điền)_ | _(điền)_ |
| CONTRACT | 3 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 22 | _(điền)_ | _(điền)_ |
| ACT | 3 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `SENSE` (`9 / 1 = 9.0`, vượt `DECIDE` là `22 / 3 ≈ 7.33`, `KNOW` là `9 / 2 = 4.5`, `CONTRACT` và `ACT` cùng `3 / 1 = 3.0`). Nhóm có theo không, vì sao: **Có theo** — tuy `DECIDE` có nhiều lượt trượt nhất (22 lượt) nhưng chi phí sửa cao nhất (3), còn `SENSE` nằm ở đầu chuỗi, chi phí sửa thấp (1) và sửa trước sẽ tháo che khuất các lỗi phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
