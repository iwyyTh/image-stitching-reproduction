# Tiến độ
- M0 đạt 1 smoke test sau cài đặt. Python 3.12, CPU, cài editable.
- M1 đọc C++, kiểm tra 50 graph. CVF 403. Chọn biến thể không HED, chưa đối chiếu PDF.
- M2 đạt 2 tests. 50 cảnh, 340 ảnh, 370 cạnh hợp lệ, loại cạnh 2→3 GES-05. 8 cặp tổng hợp.
- M3 đạt 11 tests. DLT chuẩn hóa sau RANSAC. Đã dựng hình perspective.
- Bổ sung M1 trước M4. Đọc PDF chính được tải lên, xác minh (1–9), chưa có phụ lục.
- M4 đạt 15 tests sau sửa ndindex. LSMR phức, một ảnh cố định, nghịch đảo song tuyến tính.
- M5 đạt 17 tests. Tách GT và fit, SSIM cửa sổ hợp lệ, thống kê theo nhóm.
- M6 chạy lại sau sửa probe chồng hẹp. 22 tests, SHA-256 tập chọn khớp. 119 lượt gồm 28 chính, 55 ablation, 36 timing. Thành công xuất ảnh thật 12/12, tổng hợp 13/16.
- M7 đã tạo hình, bảng, bốn notebook và tài liệu Chương 3–5. Notebook chạy được, đã chỉnh hiển thị inline và thư mục cấu hình Jupyter.
- M8 hiện tại. Đã cài editable từ môi trường Python 3.12 sạch, pip check đạt, thử hai CLI. Sau bổ sung cơ chế bảo vệ đầu ra, pytest đạt 23/23, 13 cảnh báo deprecation Matplotlib/pyparsing. Ruff check và format đạt trên 18 tệp. Kiểm tra bốn notebook đã thực thi, thử lại notebook 04 ở đích tạm sau bổ sung STITCH_RUN. Các liên kết tài liệu, PNG và bảng tổng hợp đối chiếu CSV đạt.
- Tiếp tục từ checkpoint M6–M7, không chạy lại chiến dịch. verify_results.py đối chiếu trong bộ nhớ perspective, GES-01_Building-1, low_overlap và blank với môi trường sạch. Khớp số đo ngoài thời gian và pixel của 5 panorama, tái hiện 3 lỗi. Cả 60 tệp kết quả trước khi tiếp tục giữ nguyên SHA-256.
- Trạng thái chung là tái hiện một phần. Còn thiếu phụ lục để đối chiếu hệ GSP và thiếu mốc độc lập cho ảnh thật. Chưa chạy toàn bộ 370 cạnh hoặc thử Ubuntu. HED không dùng theo yêu cầu. C++ gốc và APAP chưa chạy. Hướng tiếp theo là gán điểm kiểm tra độc lập, đối chiếu phụ lục khi có rồi đánh giá mở rộng với --full ở thư mục mới.
- Kiểm chứng độc lập sau M8. GitHub 6993567, hai venv mới, README gốc và ba chế độ reproduce.py đều đạt. Mỗi lượt 119 dòng, 2484 đối chiếu đạt, 25 ảnh khớp, 3 lỗi dự kiến. Xem docs/reproducibility_report.md. Ubuntu 26.04 chưa thử. Không đổi thuật toán.

## Task 01 — Đóng gói bản C++ chính thức cho Linux

- Đã đối chiếu hai bản Linux với commit chính thức `21e5e8889abce3872e97baf1310382e3d3306cf8`. Bản vá trong `official_cpp/` áp dụng sạch trên bảy tệp. Cả 44 tệp mã và tiêu đề được xuất khớp hai cây Linux sau khi quy đổi giá trị `RUN_TYPE` theo biến thể và bỏ qua khoảng trắng trên một dòng trống.
- Trên Ubuntu 26.04, GCC 15.2, OpenCV 4.10, Eigen 3.4 và VLFeat 0.9.21, đã biên dịch và liên kết thành công GSP (0) và GES-GSP (1) từ bản xuất sạch, ở hai thư mục tạm riêng, mỗi lần một tác vụ. Hướng dẫn tái lập nằm trong [README của gói C++](official_cpp/README.md).
- Pytest đạt 23/23, có 13 cảnh báo API cũ từ Matplotlib/pyparsing. Task 01 chỉ kiểm chứng đóng gói và biên dịch C++, không chạy benchmark hay tạo kết quả mới trên ảnh thật hoặc ảnh tổng hợp.

## Task 02 — Suy luận và kiểm chứng C++ trên một cảnh thật

- Đã bổ sung lệnh chạy một cảnh trong `official_cpp/scripts/run_scene.sh`, dùng lại hai tệp thực thi của Task 01. Đã chạy GSP và GES-GSP trên GES-01_Building-1 với hai luồng OpenMP. Log, chỉ số, ảnh ghép và toàn bộ tệp gỡ lỗi được lưu riêng theo phương pháp dưới `official_cpp/results/` và được Git bỏ qua.
- GSP đạt ma trận 9090 × 2100, 429 vòng lặp, RMSE do tác giả báo cáo 0.920326 và phần dư trung bình 1.37549. GES-GSP đạt 1134 mẫu, ma trận 11358 × 2100, 349 vòng lặp, RMSE 0.933322 và phần dư trung bình 1.25765. Tất cả số liệu ngoài thời gian khớp mốc thủ công ở độ chính xác đã ghi.
- Cả sáu ảnh panorama, mesh và border khớp từng pixel trên bốn kênh. Phép kiểm chứng chỉ dùng cảnh thật tham chiếu. Pytest đạt 23/23 với 13 cảnh báo Matplotlib/pyparsing. [Lệnh tái lập, thời gian và định nghĩa chỉ số](official_cpp/README.md#chạy-một-cảnh-và-đọc-kết-quả).

## Task 03 — Kiểm chứng từ clone sạch

- Đã clone độc lập checkpoint `4738ce0afec0e7c151611e18a056734f9fa6f6b3`. Clone ban đầu chỉ chứa tệp Git theo dõi. Kho chính thức được cung cấp riêng tại commit `21e5e8889abce3872e97baf1310382e3d3306cf8`. Đã áp dụng bản vá vào nguồn mới, dựng tuần tự hai biến thể với một tác vụ biên dịch mỗi lần và chạy bằng hai tệp thực thi vừa liên kết. Trình điều phối dùng môi trường Python 3.12 mới với các phụ thuộc từ requirements.txt.
- Chỉ kiểm chứng cảnh thật GES-01_Building-1, 3 ảnh, OMP_NUM_THREADS=2. Cả chín trường số liệu ngoài thời gian của mỗi phương pháp khớp log và báo cáo đánh giá thủ công ở độ chính xác đã ghi.

| Đại lượng | GSP | GES-GSP |
| --- | ---: | ---: |
| Ma trận (hàng × cột) | 9090 × 2100 | 11358 × 2100 |
| Số mẫu hình học | null | 1134 |
| Vòng lặp / sai số ước lượng | 429 / 2.19939e-16 | 349 / 1.91573e-16 |
| RMSE do tác giả báo cáo | 0.920326 | 0.933322 |
| Phần dư trung bình / SD do tác giả báo cáo | 1.37549 / 0.726634 | 1.25765 / 0.685556 |
| Kích thước ảnh (rộng × cao) | 968 × 1113 | 965 × 1109 |
| Thời gian giải / toàn tiến trình mới (s) | 0.0825 / 3.816329 | 0.1624 / 11.362287 |

- Cả sáu ảnh panorama, mesh và border khớp từng pixel với bản thủ công trên bốn kênh 8 bit, kể cả alpha. Sai lệch tuyệt đối lớn nhất bằng 0. Thời gian chỉ dùng để tham khảo. Pytest đạt 23/23 với 13 cảnh báo Matplotlib/pyparsing.
- Đã rà soát danh sách tệp Git, giữ nguyên mã Python và kết quả lịch sử. Tệp sinh ra, mã nguồn ngoài, dữ liệu ảnh và mô hình nằm ở các đường dẫn được bỏ qua. Đã bổ sung quy tắc bỏ qua tên tệp thông tin xác thực và tệp tạm thông dụng. [Hướng dẫn cho clone mới](official_cpp/README.md).
