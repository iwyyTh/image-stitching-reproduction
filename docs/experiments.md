# Chương 4. Cài đặt và thực nghiệm

## 4.1 Mục tiêu
Kiểm tra nghiệm DLT, so sánh hai phép warp, định lượng méo cấu trúc, tách tác động từng hệ số, đo chi phí và tìm tình huống thất bại. Đơn vị phân tích là cặp ảnh, không coi các lần đo thời gian lặp lại là cảnh độc lập.

## 4.2 Môi trường
Debian 13, Python 3.12.14, NumPy 2.2.6, OpenCV headless 4.12, SciPy 1.15.3. CPU, OpenCV một luồng, OPENBLAS_NUM_THREADS=1. Không chạy GPU, HED hay bản C++. Xem requirements.txt và README để tái lập. Seed OpenCV và bộ sinh ảnh bằng 42.

## 4.3 Dữ liệu
Theo [manifest](../data/README.md) có 50 cảnh GES-50, 340 ảnh, 370 cạnh dùng được. Tập phát triển lấy cạnh hợp lệ đầu tiên của mỗi cảnh trong configs/experiments.yaml. Sáu cảnh chọn theo tên để phủ kiến trúc, cây cối và nội thất. Tám cặp tổng hợp có ánh xạ biết trước. Không gộp hai nguồn khi tính trung bình. Chưa đánh giá hết đồ thị.

## 4.4 Đối chứng
Nhánh global dùng SIFT, KNN, RANSAC, DLT, warp phối cảnh. So sánh thêm H OpenCV trả về tại bước RANSAC. Nhánh mesh dùng cùng cặp đã lọc, bổ sung cấu trúc và LSMR. Mặt nạ và quy tắc feather chung. APAP-01 là tên dữ liệu. Không có lượt chạy thuật toán APAP.

## 4.5 Độ đo
Bài báo §4 trình bày so sánh hình ảnh, thời gian và ảnh hưởng cách lấy mẫu, trọng số. Các chỉ số sau do đồ án chọn, không phải điểm công bố của Du và cộng sự.
- Với $e_i=\|F(p_i)-q_i\|_2$, báo cáo trung bình, trung vị và $\sqrt{\sum e_i^2/n}$. fit dùng inlier nên thiên lệch. gt dùng tọa độ đã biết trên lưới bước 15 px trong miền chung, bắt đầu ở (5,10), hiệu chỉnh tâm pixel khi resize. Loại miếng bị thay trong moving. Ảnh thật chưa có điểm chuẩn độc lập.
- Inlier ratio bằng số RANSAC giữ chia số qua Lowe. Success là hoàn thành pipeline và đánh giá, kể cả khi ghép nhầm. Dòng lỗi có success=0 và trường error. Không thay số đo thiếu bằng 0. Số đếm trong summary phụ thuộc từng cột.
- Với 21 hàng và 21 cột thăm dò, mỗi đường 21 điểm, trừ tâm từng đường sau warp. $bow=\sqrt{\sum_l\sigma_{2,l}^2/(42\cdot21)}$ là RMS khoảng cách vuông góc đến đường thẳng bình phương tối thiểu. Đây là phép thử trường biến dạng, không đo trực tiếp độ cong vật thể. Homography giữ thẳng theo định nghĩa.
- Xấp xỉ Jacobian bằng sai phân tiến 1 px ở 441 điểm. Anisotropy là trung bình $\sigma_1/\sigma_2$, bằng 1 với đồng dạng. scale_cv là độ lệch chuẩn chia trung bình của $\sigma_1$. Hai chỉ số không đánh giá tính đúng của phối cảnh vật lý.
- SSIM xám trước trộn, dải 255, cửa sổ 7×7, chỉ tính trung tâm trong giao hai mặt nạ đã xói mòn 3 px. Phơi sáng, vùng chồng khác nhau và nội suy có thể làm đổi SSIM dù căn chỉnh giống nhau. Không tính PSNR hoặc SSIM toàn panorama.

## 4.6 Tham số
Rộng 500 px, SIFT tối đa mục tiêu 1800, Lowe 0.75, RANSAC 3 px. Ô danh định và khoảng lấy mẫu 40 px, local 0.75, prior 0.05, GES 1.5. Đo thời gian perf_counter gồm đọc, resize, đặc trưng, ghép, ước lượng, tối ưu, warp và blend. Không tính ghi ảnh và đánh giá. opt_s gồm cả phát hiện cấu trúc. Mỗi phương pháp chạy chính trước chuỗi ba lượt mỗi mức 320, 500, 720 px trên perspective và GES-01. Không xóa cache. Thứ tự cố định, tải máy có thể thay đổi.

## 4.7 Định lượng
[CSV thô](../results/metrics/raw.csv) có 28 lượt chính, 55 lượt thay một yếu tố và 36 lượt thời gian. [Bảng nhóm](../results/metrics/summary.csv) có trung bình, SD mẫu, trung vị và số đo hữu hiệu. SD bỏ trống nếu chỉ có một quan sát.

|Trung bình 6 cặp thật|Xuất ảnh|fit mean px|SSIM|bow px|Anisotropy|scale_cv|
|---|---:|---:|---:|---:|---:|---:|
|Global|6/6|0.705|0.707|0.000|1.147|0.146|
|Mesh + GES|6/6|1.172|0.603|1.388|1.024|0.030|

Trung bình mỗi ảnh A có 1616.8 keypoint (cũng là số truy vấn), B có 1540, còn 402 cặp sau Lowe và 338.2 inlier. Trung bình tỷ lệ inlier từng cảnh 83.74%. Trên cùng inlier, OpenCV đạt 0.711 px so với 0.705 px của DLT. Chênh lệch nhỏ này không chứng minh độ chính xác ngoài mẫu.

## 4.8 Định tính
Trong parallax_compare.png, vùng trên có chấm màu và đường kẻ bị nhân đôi ở cả hai nhánh, vùng dưới khớp tốt hơn. Trong perspective_compare.png, chấm tròn xanh gần giao điểm lưới ở vùng phóng to của mesh có bóng mờ. Với GES-18_RailStation-1_compare.png, biên mái và nền sân ga thay đổi theo warp. SSIM lần lượt 0.474 và 0.292. Vùng phóng to lấy cùng 170×130 px quanh tâm ảnh B, không chọn riêng điểm tốt cho từng nhánh.

## 4.9 Loại bỏ thành phần
Mỗi dòng thay một tham số so với mesh mặc định. Áp dụng sáu cặp thật và năm cặp tổng hợp, bỏ ba ca trống, lặp, ít chồng khỏi riêng ablation. Bảng dưới chỉ dùng sáu cặp thật.

|Thiết lập|fit px|SSIM|bow px|
|---|---:|---:|---:|
|Mặc định|1.172|0.603|1.388|
|GES 0|0.704|0.674|1.856|
|Trọng số đều|1.367|0.581|1.327|
|Ô 60 px, lấy mẫu vẫn 40|1.300|0.594|1.349|
|GES 3|1.340|0.583|1.326|
|Lowe 0.85|1.180|0.612|1.584|

## 4.10 Bàn luận
Bổ sung GES giảm bow 0.468 px đồng thời giảm SSIM 0.071. Tăng gấp đôi trọng số tiếp tục xu hướng này. So với trọng số đều, cosin tăng SSIM và tăng nhẹ bow. Các thay đổi nhất quán với việc phạt méo hình cạnh tranh với căn chỉnh. Đọc thêm [phân tích thời gian và GT](results_analysis.md).

## 4.11 Thất bại
Tổng hợp tạo được 6/8 ảnh global và 7/8 ảnh mesh. Blank thiếu keypoint. Low_overlap còn 10 px chung, chỉ 8 inlier ở nhánh mesh, H có đường chân trời cắt miền nguồn. Global dừng vì miền chiếu không bị chặn. Mesh vẫn tạo ảnh sai nghiêm trọng. Periodic có nhiều ứng viên cách nhau 50 px nên consensus có thể chọn nhầm. Parallax có hai chuyển động nên một RANSAC bỏ sót một lớp. Moving thay đổi nội dung mà feather không thể loại. Exposure làm giảm SSIM dù sai số hình học thấp.
