# Xử lý sự cố

- **Không có reproduce.py**. Kiểm tra git log -1. Checkpoint gốc chỉ có các script từng bước. Lấy phiên bản chứa công cụ kiểm chứng.
- **Không tìm thấy stitching hoặc configs**. Vào thư mục chứa pyproject.toml, kích hoạt .venv, chạy python -m pip install -e . và python -m pip check. Không chạy từ scripts/.
- **Không có wheel**. Kiểm tra Python 3.12 x86-64 và quyền truy cập PyPI. Không thay phiên bản NumPy để ép cài. Cảnh báo PyparsingDeprecationWarning khi import Matplotlib không phải lỗi kiểm thử.
- **Không có dữ liệu**. Clone dự án không chứa ảnh. Lệnh prepare_dataset.py không đối số chỉ sinh mẫu tổng hợp. Chọn --fetch cho toàn bộ giao thức. Nếu không truy cập GitHub, cung cấp Dataset chứa thư mục cảnh và tệp STITCH-GRAPH.txt. Ghi rõ khi chỉ thử với bản cục bộ. Đối chiếu mã commit nguồn trong third_party/README.md.
- **Không ghi được cấu hình Jupyter**. Dùng các biến trỏ tới thư mục tạm trong README. Khi chạy notebook thủ công, đặt STITCH_RUN đúng đường dẫn thư mục vừa tạo. Nếu bỏ biến, notebook 04 có thể đọc CSV đã công bố. Không chuyển sang kernel Python hệ thống.
- **FileExistsError**. Dùng --out mới, giữ nguyên thư mục trước. Không dùng --full của run_experiments.py cho giao thức 119 lượt.
- **Thiếu panorama**. Blank thất bại cả hai nhánh, low_overlap thất bại global. Đối chiếu cột error, không tự thay ảnh. Hash PNG khác có thể do bộ mã hóa. Nếu hash pixel khác, cung cấp thư mục gốc chứa panoramas qua --reference để xuất bản đồ sai khác. So sánh nhạy với kiến trúc CPU, phiên bản và số luồng.
