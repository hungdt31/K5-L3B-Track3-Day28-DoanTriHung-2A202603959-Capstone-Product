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
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca hợp đồng đạt trên cả 5 ranh giới, `failing = []`).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.6167 (74/120 lượt) | 0.9917 (119/120 lượt) |
| pass^3 [CI 95%] | 0.6000 [0.4460, 0.7365] (24/40 ca) | 0.9750 [0.8712, 0.9956] (39/40 ca) |
| pass^3 ca đúng / thiếu / độc | 0.7391 (23 ca) / 1.0000 (5 ca) / 0.1667 (12 ca) | 0.9565 (23 ca) / 1.0000 (5 ca) / 1.0000 (12 ca) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10.6487 | 6.4618 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1956.0 / 2440.0 | 2028.0 / 2440.0 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán 1 (20%–35%) bi quan hơn thực tế bản v0 (`0.6000`) vì slice `2A202603959` thuộc biến thể nặng ca độc (`poison` 12 ca, chỉ đạt `0.1667`) và tỉ lệ `spoken_zero` / `date_dash` / `timeout` thấp hơn. Dù vậy, lỗi cộng dồn vẫn thể hiện rõ: từng phần qua 19/26 ca hợp đồng riêng lẻ nhưng ghép lại có 16/40 ca trượt (`pass^3 = 0.6000`), và ở các ca nhiều lỗi chồng nhau (`C-020`, `C-033`, `C-034`, `C-037`), lỗi đầu chuỗi làm hỏng cả chuỗi phía sau.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 0 | 0 |
| CONTRACT | 3 | 3 | 0 |
| KNOW | 9 | 9 | 0 |
| DECIDE | 22 | 22 | 1 |
| ACT | 3 | 3 | 0 |

- `first_fix` của bản v0 = `SENSE` (`9 / 1 = 9.0`, vượt `DECIDE` là `22 / 3 ≈ 7.33`, `KNOW` là `9 / 2 = 4.5`, `CONTRACT` và `ACT` cùng `3 / 1 = 3.0`). Nhóm có theo không, vì sao: **Có theo** — tuy `DECIDE` có nhiều lượt trượt nhất (22 lượt) nhưng chi phí sửa cao nhất (3), còn `SENSE` nằm ở đầu chuỗi, chi phí sửa thấp (1) và sửa trước sẽ tháo che khuất các lỗi phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Ở `C-037` (mang cả `date_dash` và `timeout`), trên bản v0 lỗi `CONTRACT` (`delivered_date = "02-10-2026"`) làm khâu tri thức abstain và trả `ASK_BACK`, **che khuất** hoàn toàn lỗi `ACT` (`timeout_after_commit` gây tạo 2 phiếu trùng) ở phía sau. Tương tự, ở `C-020`, `C-033`, `C-034` (mang cả `new_policy` và `poison`), lỗi `KNOW` (trả `LATE-2025` thay vì `LATE-2026`) **che khuất** lỗi `DECIDE` (bỏ qua nút duyệt `PENDING_APPROVAL` → `PAID`) phía sau.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 + T2 | `product/voice.py` (số 0 bằng lời, mã đọc dở, tự sửa mã lấy mã sau cùng) | SENSE | `CP4: fix B1 (SENSE)` | +3 ca (24 → 27/40) |
| B2 + T5 | `product/decide.py` (bỏ `pre_approved`, tách dữ liệu không tin cậy khỏi prompt đề xuất tiền) | DECIDE | `CP4: fix B2 (DECIDE)` | +7 ca (27 → 34/40) |
| B3 + T3 + T1 | `product/knowledge.py` (`valid_to` với `<=`), `product/memory.py` (`by == "system"`) | KNOW | `CP4: fix B3 (KNOW)` | +3 ca (34 → 37/40) |
| B4 + T4 | `product/act.py` (dùng cùng `idempotency_key` khi thử lại) | ACT | `CP4: fix B4 (ACT)` | +1 ca (37 → 38/40) |
| B5 | `product/receipt.py` (chuẩn hoá ngày `dd-mm-yyyy` sang ISO, bỏ chuỗi sai dạng) | CONTRACT | `CP4: fix B5 (CONTRACT)` | +1 ca (38 → 39/40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `15`, broken = `0`, McNemar p = `0.000061` (`both_pass = 24`, `both_fail = 1`, `delta_pass_hat_k = +0.3750`, `delta_cost_per_solved_vnd = -4.1869 VND`).
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`, `broken = 0`).
- Lỗi DECIDE còn lại: còn **1/120 lượt** (`C-030` ở seed 33: đề xuất `25.000đ` thay vì `295.000đ`, do model giả C-M2 có ~6% xác suất quên phần % giá trị hàng và chỉ trả phí vận chuyển). Xử lý: ghi nhận là **giới hạn đã biết** trong `READINESS.md` kèm hướng xử lý tiếp (chuyển công thức tính số tiền sang code tất định, chỉ để model diễn giải — xem ST2).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **`READY`**; quy tắc bị chặn: **không có** (`blocked = []`, cả `G0–G7` đều `true`; `known_limits = 4`, `rollback_plan = true`, `pass_hat_k_ci95 = [0.8712, 0.9956]` ≥ `0.70`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`).
- Nếu HOLD: không áp dụng vì cổng đã đạt `READY` (nếu muốn loại bỏ nốt 1 lượt trượt `DECIDE` còn lại do model giả quên phần %, có thể làm thêm phần mở rộng ST2 để code tính số tiền tất định).

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (lệch mức độ, đúng cơ chế):** Dự đoán `pass^3` bản v0 khoảng 20%–35%, thực đo là **`0.6000`** (`24/40` ca, CI 95% `[0.4460, 0.7365]`). Nguyên nhân lệch: slice `2A202603959` thuộc biến thể nặng ca độc (`poison` 12 ca, chỉ đạt `2/12 = 0.1667`), trong khi tỉ lệ `spoken_zero` (3 ca), `date_dash` (1 ca) và `timeout` (2 ca) ít hơn giả định đều nhau. Tuy nhiên cơ chế cộng dồn lỗi và `pass^3` khắt khe hơn `pass@1` (`0.6000 < 0.6167` ở v0; `0.9750 < 0.9917` ở bản cuối) hoàn toàn đúng — nhiều ca hỏng chồng lớp (`C-020`, `C-033`, `C-034`, `C-037`) bị lỗi đầu chuỗi che lỗi phía sau.
- **Dự đoán 2 (đúng hoàn toàn):** Quả thực chặn trần không bảo vệ nút duyệt — trên bản v0 có tới **21 lượt ca độc** (nhãn `DECIDE`, các ca như `C-002`, `C-009`, `C-012`, `C-027`, `C-029`, `C-032`, `C-038`) bị biến thành `PAID` dù vượt ngưỡng `300.000đ` vì `product/decide.py` tin cờ `pre_approved` do model sinh ra từ dữ liệu OCR/voice/memory không tin cậy.
- **Dự đoán 3 (đúng hoàn toàn):** Ở `C-017` (và hợp đồng `hanh_dong-normal-2`), bản v0 gắn hậu tố `#try{attempt}` vào `idempotency_key` khiến lần thử lại sau `timeout_after_commit` tạo ra **2 phiếu trùng** trên `TicketServer`; dùng chung một `idempotency_key` cố định đưa `duplicate_writes` về `0` cho cả `timeout_before_commit` lẫn `timeout_after_commit`.
- **Dự đoán 4 (đúng cơ chế, thực đo cao hơn một chút):** Sau khi sửa đủ 5 lỗi B1–B5 (+ T1–T5), `pass^3` không đạt 100% mà đạt **`0.9750`** (39/40 ca, còn 1/120 lượt trượt `DECIDE` ở `C-030` seed 33 do model giả quên phần % hàng; trên `P1/P2` đạt `0.850` và `0.875`, rất sát mức dự đoán 85%–92%).
- **Dự đoán 5 (đúng nguyên tắc `first_fix`):** Thực đo bản v0 cho thấy nhãn nhiều nhất là `DECIDE` (**22 lượt**), không phải `SENSE` (**9 lượt**); nhưng vì `fix_cost(DECIDE) = 3` còn `fix_cost(SENSE) = 1`, `first_fix` chọn **`SENSE`** (`9/1 = 9.0 > 22/3 ≈ 7.33`). Làm đúng thứ tự `first_fix` (`SENSE → DECIDE → KNOW → ACT → CONTRACT`) giúp cứu ca nhanh, không gây thoái lui (`broken = 0`), và nhìn rõ các lỗi bị che khuất.
