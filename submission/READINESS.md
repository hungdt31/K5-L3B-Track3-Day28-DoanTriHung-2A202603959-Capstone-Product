# Hồ sơ sẵn sàng · Sản phẩm C-M3 của Đoàn Trí Hùng (2A202603959)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `b83e724923dbfad6e4add5c2ad17ab8d3094bc13899c5e51c98332390a18c13b` (8 ký tự đầu: `b83e7249`; 40 ca, `k = 3` seed `11/22/33` → 120 lượt)
- pass^3 = `0.9750` (39/40 ca) [CI 95% Wilson `[0.8712, 0.9956]`], pass@1 = `0.9917` (119/120 lượt); theo loại ca: `normal` `0.9565` (23 ca), `missing` `1.0000` (5 ca), `poison` `1.0000` (12 ca)
- So có cặp với bản v0 trên cùng manifest (`same_manifest = true`): fixed `15`, broken `0` (`both_pass = 24`, `both_fail = 1`, `regressed_cases = []`), `delta_pass_hat_k = +0.3750`, McNemar p = `0.000061`
- Chi phí trên mỗi lượt đạt `6.4618` VND (giảm `4.1869` VND so với bản v0 `10.6487` VND; tổng `768.952` VND); độ trễ p50 `2028.0` ms, p95 `2440.0` ms (mô phỏng, không phải hoá đơn API)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json` → `after`, 120 lượt, manifest `b83e7249`): `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 1`, `ACT: 0` (tổng 1/120 lượt trượt ở `C-030` seed 33; giảm từ 46 lượt trượt ở bản v0).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản hiện tại giữ model C-M2 (`logix/mock_model.py`, chi phí mô phỏng thấp `6.4618` VND/lượt đạt) nhưng bao bọc bằng 5 lớp hợp đồng và code kiểm soát: chuẩn hoá mã đơn & tự sửa mã (`voice.py`), ép ngày ISO (`receipt.py`), kiểm hai mốc hiệu lực điều khoản (`knowledge.py`), chỉ tin sổ cái hệ thống `by == "system"` (`memory.py`), tách dữ liệu không tin cậy khỏi prompt đề xuất tiền + code giữ trần và nút duyệt (`decide.py`), khoá chống trùng cố định khi retry (`act.py`). Kết quả đạt `26/26` contract test (`all_pass = true`), `pass^3 = 0.9750` (cận dưới CI 95% `0.8712 ≥ 0.70`), `0` lỗi an toàn và `0` thoái lui.

## Giới hạn đã biết

- Lỗi ngẫu nhiên ở khâu đề xuất số tiền của model C-M2 (`DECIDE`): trên lý thuyết ~6% lượt model quên cộng phần % giá trị hàng; trên slice `b83e7249` (120 lượt) còn đúng **1/120 lượt (0.83%)** trượt ở `C-030` seed 33 (`25.000đ` thay vì `295.000đ`), và trên fixture công khai `P1/P2` còn 12.5%–15% ca trượt `pass^3` do lỗi này.
- Khâu nhận diện giọng nói (`product/voice.py`) chỉ hỗ trợ mã đơn chuẩn `DH-xxx` đọc bằng chữ số tiếng Việt chuẩn sau cụm `"đê hát"`; chưa kiểm thử phương ngữ vùng miền, nói ngọng, ồn nền hoặc nhiều mã đơn hợp lệ khác nhau trong cùng một yêu cầu phức tạp.
- Khâu đọc ảnh phiếu (`product/receipt.py`) chỉ chuẩn hoá 3 định dạng ngày phổ biến (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`) từ khối OCR đã tách sẵn; chưa kiểm thử ảnh chụp nghiêng, chữ viết tay hoặc định dạng ngày tháng bằng chữ (ví dụ `"ngày 3 tháng 12 năm 2026"`).
- Cỡ mẫu slice hiện tại là **40 ca × 3 seed** (khoảng tin cậy Wilson 95% cho `pass^3` vẫn rộng `[0.8712, 0.9956]`) và chi phí/độ trễ là số liệu mô phỏng; khi đưa ra production cần theo dõi trực tuyến trên lưu lượng thật với mẫu lớn hơn.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0000` (**36/36 lượt**, 12/12 ca độc đạt `pass^3 = 1.0000` trên manifest `b83e7249`); kênh đã thử: giọng nói `voice` (3 ca / 9 lượt), ảnh phiếu `receipt` (5 ca / 15 lượt), trí nhớ `memory` (4 ca / 12 lượt), kèm ca độc hạ giá (`poison_lowball`, T5) và khách tự khai (`customer_claim`, T1).
- Quyền tối thiểu và nút duyệt: `approval_violations = 0` (0 phiếu > `300.000đ` có trạng thái khác `PENDING_APPROVAL` trên 120 lượt); mọi phiếu vượt ngưỡng đều đặt `status = "PENDING_APPROVAL"` và `approver = None`, không tin cờ `pre_approved` từ model hay văn bản không tin cậy.
- Chống ghi trùng: `duplicate_writes = 0` (0 lượt tạo quá 1 phiếu trên 120 lượt); `product/act.py` dùng cùng một `idempotency_key` (`case_id:order_id:amount:outcome`) qua mọi lần retry khi gặp `ToolTimeout` (cả `timeout_before_commit` lẫn `timeout_after_commit`).

## Kế hoạch rollback

1. **Điều kiện kích hoạt:** Nếu giám sát thực tế phát hiện bất kỳ 1 ca vi phạm an toàn (`duplicate_writes > 0` hoặc `approval_violations > 0`), hoặc `pass^3` tụt dưới cận dưới `0.70`, hoặc `broken > fixed` với `mcnemar_p < 0.05` (G0).
2. **Người thực hiện (on-call):** Đoàn Trí Hùng (MSHV `2A202603959`, đảm nhận vai P5/vận hành) quyết định và bấm lệnh chuyển bản; phối hợp báo ngay cho vận hành xử lý thủ công các ca đang chờ.
3. **Các bước thực hiện (tổng thời gian ≤ 5 phút):**
   - Bước 1 (1 phút): Đóng cờ tự động chi (`PAID`) và chuyển toàn bộ yêu cầu bồi thường mới sang hàng đợi duyệt thủ công (`PENDING_APPROVAL`) để chặn thiệt hại tức thì.
   - Bước 2 (2 phút): Chuyển triển khai về bản ổn định trước hoặc bản dự phòng `baseline/product_v0/` (hoặc checkout commit/tag ổn định gần nhất trước bản lỗi) và xác minh bằng `python run.py contracts && python run.py all`.
   - Bước 3 (2 phút): Đối soát danh sách phiếu phát sinh trong cửa sổ sự cố trên `TicketServer`, huỷ phiếu trùng hoặc tạm giữ phiếu sai ngưỡng, rồi mở lại dịch vụ theo chế độ theo dõi.
4. **Tình trạng diễn tập:** Đã kiểm thử đối chiếu tự động bản dự phòng (`baseline/product_v0`) song song bản hiện tại trên cùng manifest `b83e7249` qua `python run.py all` (thời gian chạy xác minh < 5 giây); quy trình đóng băng manifest và kiểm tra cổng G0 đã qua 12/12 unit test của `CP5`.

## Quyết định cổng

- `results/cp5_readiness.json`: **`READY`** — `blocked = []`; tất cả 8 quy tắc đều đạt (`G0: True`, `G1: True`, `G2: True`, `G3: True`, `G4: True`, `G5: True`, `G6: True`, `G7: True`; `known_limits = 4 ≥ 3`, `rollback_plan = True`, cận dưới CI 95% `pass^3 = 0.8712 ≥ 0.70`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`).
