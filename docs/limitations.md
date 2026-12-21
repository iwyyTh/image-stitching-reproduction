# Chương 5. Kết luận và hướng phát triển

## 5.1 Kết quả đạt được
Đồ án xây dựng hai nhánh ghép cặp trên CPU và bộ đo có đối chứng tổng hợp. Ở sáu cặp thật, biến thể lưới có anisotropy thấp hơn nhưng SSIM cũng thấp hơn global. Trong cùng mô hình lưới, ràng buộc tam giác giảm độ cong kiểm tra, đổi lại sai số fit tăng. Chưa có bằng chứng rằng biến thể tốt hơn toàn diện.

## 5.2 Hạn chế phương pháp
Một consensus gây thiên lệch về mặt phẳng trội. Cả hai phương pháp sai hơn 23 px ở parallax. Điều hòa đồng dạng có thể chống lại phối cảnh thật. Kiểm tra ô lưới cục bộ không loại trừ chồng lấn toàn cục. Feather không hiệu chỉnh phơi sáng hay tìm đường nối tránh vật di động.

## 5.3 Hạn chế tái hiện
Thiếu phụ lục. Không dùng HED theo giới hạn học phần. Canny có thể giữ nhiễu và chia vụn biên. Không tối ưu đồng thời nhiều ảnh, chưa tái tạo toàn bộ prior GSP, chưa chạy C++ hay APAP. Sáu cạnh không đại diện toàn bộ 370 cạnh hợp lệ. Thiếu điểm thật do người gán, chưa kiểm nghiệm Ubuntu. Quyền công bố lại ảnh phải xác minh riêng.

## 5.4 Hướng phát triển
Ưu tiên gán điểm và đường kiểm tra độc lập trên hai mặt phẳng, kiểm tra cả tỷ lệ từ chối nhầm. Thử RANSAC nhiều mô hình trước khi thay regularizer. Đo riêng tác dụng nối contour cổ điển và thay khoảng mẫu như §4.2.1. Khi có phụ lục, đối chiếu từng hàng hệ thưa trên lưới nhỏ trước khi mở rộng tới toàn đồ thị. Thử bù gain và seam tối ưu trên moving, exposure, giữ nguyên warp để tách ảnh hưởng.
