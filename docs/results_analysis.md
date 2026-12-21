# Đọc kết quả

RMSE ở lưới GT độc lập, đơn vị px, chiều rộng 500. Gạch ngang là không tạo được kết quả.

|Cảnh tổng hợp|Global|Mesh + GES|
|---|---:|---:|
|translation|0.003|0.007|
|parallax|23.604|23.583|
|moving (ngoài miếng thay)|0.006|0.016|
|exposure|0.007|0.021|
|low_overlap|—|454.636|
|periodic|144.687|95.462|
|blank|—|—|
|perspective|0.128|3.749|

Với parallax, sai số fit chỉ khoảng 0.01 px nhưng GT trên 23 px. Đồng thuận tốt trên một mặt phẳng vẫn có thể bỏ qua phần lớn miền ảnh. Khi chỉ còn một cột probe ở low_overlap, RMSE mô tả một dải rất hẹp. Ở exposure, SSIM khoảng 0.772 cho cả hai dù GT dưới 0.03 px. Trường hợp perspective được sinh bằng một H nên global có lợi thế mô hình.

### Hiệu năng
Thời gian trung bình ± SD mẫu (giây), ba lượt mỗi ô trên GES-01_Building-1.

|Chiều rộng|Global|Mesh + GES|
|---|---:|---:|
|320|0.296 ± 0.037|0.323 ± 0.003|
|500|0.455 ± 0.044|0.543 ± 0.015|
|720|0.579 ± 0.008|0.774 ± 0.022|

Trên sáu cặp thật trong lượt chính, thời gian trung bình global/mesh là 0.497/0.694 s. Trích đặc trưng 0.268/0.301, matching 0.039/0.039, tối ưu riêng gần 0/0.077, warp 0.017/0.113, blend 0.021/0.016 s. Các mục này chưa gồm đọc ảnh và ước lượng H. Đỉnh RSS tiến trình Linux 303824 KiB bao gồm cả đánh giá và thư viện. Không thể dùng đỉnh tích lũy để so sánh bộ nhớ riêng từng phương pháp.
