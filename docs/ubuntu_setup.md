# Cài trên Ubuntu 26.04 (chưa thử trực tiếp)

Máy đo thực tế chạy Debian 13 x86-64 với Python 3.12.14. Dùng CPU và OpenCV headless. Không cần CUDA, NVIDIA hoặc màn hình X. Chưa kiểm chứng trên đồ họa tích hợp Intel.

Chuẩn bị Git, chứng chỉ CA và Python 3.12 có venv. Nếu kho Ubuntu không cung cấp Python 3.12, dùng CPython 3.12 do người dùng cài riêng. Không thay Python hệ thống. Không mặc định Python mới hơn có wheel tương thích các phiên bản đã ghim. Dự phòng 4 GiB trống cho một lượt gồm tải kho dữ liệu và tệp tạm.

~~~bash
git clone -b main https://github.com/iwyyTh/image-stitching-reproduction.git
cd image-stitching-reproduction
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m pip check
python scripts/reproduce.py --mode smoke
python scripts/reproduce.py --mode full
python scripts/reproduce.py --mode verify
~~~

Các lệnh reproduce.py cần phiên bản bổ sung sau checkpoint 6993567. Với riêng checkpoint, dùng quy trình từng bước trong README. Nếu đã có Dataset, truyền --dataset /đường/dẫn/Dataset cho full. Xem [xử lý sự cố](troubleshooting.md).
