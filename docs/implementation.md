# Ghi chú triển khai

- data.py quản lý BGR uint8, manifest và phép sinh. Đường dẫn tương đối tính từ gốc kho. Đọc bỏ EXIF rotation để có cùng hệ tọa độ giữa lần kiểm và lần đo.
- pipeline.run nhận hai đường dẫn, method, width và tham số ghi đè. Trả images, keys, initial, matches, keep, src, dst, H, mesh, layers, pano, stats. Thứ tự điểm luôn x,y, chỉ số NumPy y,x. H ánh xạ sang hệ ảnh B trước khi cộng độ lệch canvas.
- geometry.py tự lập DLT. OpenCV chỉ cung cấp consensus, nghiệm so sánh và thao tác raster trong nhánh này. Lấy điểm từ keypoint dạng float64 để hạn chế sai số. Ngưỡng điều kiện H là 10¹². Giới hạn canvas 8 triệu pixel và 10000 px một chiều.
- mesh.py xây ma trận CSR. Chia số phức tránh chia cho thành phần x bằng 0 khi dây thẳng đứng. Mỗi hệ số phức tương ứng một khối 2×2. Cùng một hàm basis cho mẫu biên, khớp đặc trưng và đo sai số.
- evaluation.py đo trước khi trộn. scripts/run_experiments.py ghi lỗi ước lượng theo dòng. Một tiến trình chạy tuần tự. Dữ liệu mới ghi đè CSV cùng tên. figures.py phục vụ CLI và generate_figures.py. Các notebook gọi lại cùng API.
- Cấu hình chung nằm ở baseline.yaml, phần riêng ở proposed.yaml, danh sách lượt thử ở experiments.yaml. Không thay nội dung dữ liệu gốc. Trước khi đổi cấu hình nên sao lưu CSV để tránh trộn kết quả hai lần chạy.
