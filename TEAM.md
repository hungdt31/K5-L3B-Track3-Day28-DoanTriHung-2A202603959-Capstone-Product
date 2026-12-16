# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: Đoàn Trí Hùng (Cá nhân)
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): 2A202603959

> **Ghi chú làm bài cá nhân:** Bài được thực hiện cá nhân bởi **Đoàn Trí Hùng** (MSHV chính thức: `2A202603959`, lớp `K5-L3B`). Do `run.py` (FROZEN) yêu cầu cột MSHV chỉ gồm chữ số (`\d{4,}`, khớp cách xử lý của `run.py slice --mshv 2A202603959` → `2202603959`) và tối thiểu 3 dòng vai `P1–P5`, bảng dưới liệt kê rõ từng vai P1–P5 do cùng một cá nhân đảm nhận.

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Đoàn Trí Hùng (2A202603959) | 2202603959 | P1 | CP1: `starter/contracts.py` (5 ranh giới × ca đúng, thiếu, độc) |
| Đoàn Trí Hùng (2A202603959) | 2202603959 | P2 | CP2, CP4 so cặp: `starter/full_chain.py`, `starter/compare.py` |
| Đoàn Trí Hùng (2A202603959) | 2202603959 | P3 | CP3: `starter/attribution.py` (quy lỗi, bảng nhãn, `first_fix`) |
| Đoàn Trí Hùng (2A202603959) | 2202603959 | P4 | CP4: sửa B1–B5 trong `product/*.py`, mỗi lỗi một commit |
| Đoàn Trí Hùng (2A202603959) | 2202603959 | P5 | CP0, CP5, CP6: `starter/readiness.py`, hồ sơ, demo, phân tích cá nhân |

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Nhóm 4 người: P2 kiêm P5. Nhóm 3 người: P1 kiêm P3, P2 kiêm P5. Ở CP4, cả nhóm cùng đọc bảng quy lỗi; P4 sửa, một người khác đọc lại diff trước khi commit.

Điền tệp này trước phút 15. Cột MSHV chỉ ghi chữ số: `submit-check` dùng nó để tìm `submission/INDIVIDUAL/<MSHV>.md` của từng người, và chữ số cuối chọn lát cắt phân tích cá nhân.
