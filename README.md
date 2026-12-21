# Ghép ảnh cổ điển | VNU-HCM

Đồ án Xử lý ảnh và video số, Trường ĐH Khoa học Tự nhiên, ĐHQG-HCM.
Dùng Python 3.12 trên Linux, CPU. Từ thư mục gốc sau khi tải kho mã

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m pytest -q
```

## Phạm vi
Tái hiện **một phần** [Geometric Structure Preserving Warp for Natural Image Stitching, CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/html/Du_Geometric_Structure_Preserving_Warp_for_Natural_Image_Stitching_CVPR_2022_paper.html). Nhánh global dùng DLT tự viết. Nhánh mesh dùng lấy mẫu tam giác, trọng số cosin và LSMR. Canny và LSD thay cho quy trình HED và LSD. B cố định, prior GSP giản lược. Chỉ dùng CPU.

## Chạy từ gốc dự án
Trên máy đã thiết lập có thể kích hoạt môi trường bằng `source ../stitching-venv/bin/activate`. Các bước sau dùng Bash. Nếu thư mục nhà chỉ đọc, đặt thêm các biến này trong phiên hiện tại.

```bash
cache=$(mktemp -d)
export XDG_CACHE_HOME="$cache" MPLCONFIGDIR="$cache/mpl" JUPYTER_CONFIG_DIR="$cache/config"
export JUPYTER_RUNTIME_DIR="$cache/runtime" IPYTHONDIR="$cache/ipython"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
```

Máy hiện tại đã có manifest thật và tổng hợp. Bỏ qua bước chuẩn bị khi dùng lại. Trên máy mới chọn **một** lệnh. Mỗi lần chuẩn bị thay manifest và tạo lại ảnh tổng hợp. Xem [quyền sử dụng](third_party/README.md) trước khi tải.

```bash
python scripts/prepare_dataset.py                         # chỉ tổng hợp
python scripts/prepare_dataset.py --ges /path/to/Dataset  # thêm GES-50 có sẵn
python scripts/prepare_dataset.py --fetch                 # thêm GES-50 từ GitHub
```

Ghép một cặp. Tham số lần lượt là nguồn và ảnh tham chiếu. Thay hai đường dẫn để chạy với ảnh khác. Mỗi nhánh cần một thư mục đích chưa có.

```bash
python scripts/stitch.py global data/samples/perspective/{0,1}.png --out results/example
python scripts/stitch.py mesh data/samples/perspective/{0,1}.png --out results/example
```

Thực nghiệm và hình minh họa. Tên thư mục mới tránh ghi đè bộ số liệu báo cáo. Trong cùng phiên Bash, dùng biến STITCH_RUN để notebook 04 đọc kết quả mới. Nếu bỏ biến này, notebook đọc CSV báo cáo.

```bash
export STITCH_RUN="results/run-$(date +%Y%m%d-%H%M%S)"
python scripts/run_experiments.py --out "$STITCH_RUN"
python scripts/generate_figures.py --run "$STITCH_RUN"
jupyter nbconvert --to notebook --execute notebooks/*.ipynb --output-dir="$STITCH_RUN/notebooks" --ExecutePreprocessor.kernel_name=python3
```

Thư mục mới có metrics, logs, panoramas và figures. Khi chỉ có dữ liệu tổng hợp, biểu đồ thời gian chỉ có một cảnh. Thêm `--full` vào run_experiments.py với một đích mới để đo toàn bộ cạnh trong manifest. Chế độ này chỉ tạo bảng đo chính và log, không dùng với lệnh sinh hình hoặc notebook 04.

Để kiểm tra lại số liệu báo cáo mà không ghi kết quả mới, dùng `python scripts/verify_results.py --scenes perspective low_overlap blank`. Thêm `GES-01_Building-1` khi có GES-50. Có thể truyền `--run "$STITCH_RUN"` cho bộ đo mới. Mã so sánh điểm số với CSV và so từng pixel nếu có ảnh lưu. Cần cùng phiên bản thư viện để so khớp chính xác.

## Tài liệu và bằng chứng
- [Phân tích bài báo](docs/paper_analysis.md) · [Đối chiếu mã nguồn](docs/reproduction_status.md) · [Tài liệu trích dẫn](docs/references.bib)
- [Chương 3](docs/methodology.md) · [Cài đặt](docs/implementation.md) · [Dữ liệu](data/README.md)
- [Chương 4](docs/experiments.md) · [Phân tích](docs/results_analysis.md) · [Chương 5](docs/limitations.md)
- [119 lượt chạy](results/metrics/raw.csv) · [Thống kê](results/metrics/summary.csv) · [Tiến độ](PROGRESS.md)
- [Thời gian](results/figures/runtime.pdf) · [Ablation](results/figures/ablation.pdf) · [Sai số](results/figures/errors.pdf)
- [Phối cảnh tổng hợp](results/figures/perspective_compare.png) · [Parallax](results/figures/parallax_compare.png)

## Gợi ý vấn đáp
1. Vì sao DLT cần bốn cặp không suy biến và phải giữ vector null thứ chín ở hệ 8×9?
2. Vì sao tịnh tiến camera qua hai mặt phẳng làm một H mất hiệu lực? Dùng sai số fit và GT ở parallax để minh họa.
3. Chứng minh tỷ số phức bất biến khi quay, co giãn đều và tịnh tiến. Giải thích vì sao nhân căn trọng số vào hàng bình phương tối thiểu.
4. Vì sao homography có bow bằng 0 nhưng vẫn kéo giãn hình? Phân biệt bảo toàn đường thẳng với bảo toàn góc.
5. Vì sao SSIM giảm khi thay đổi phơi sáng? Giải thích vai trò mặt nạ và trường hợp mesh xuất ảnh sai ở low_overlap.

## Kiểm chứng độc lập

Từ gốc bản clone mới, dùng Python 3.12 và môi trường ảo như phần cài đặt. Với máy mới, bỏ qua hướng dẫn kích hoạt môi trường có sẵn trên Cloud. Lệnh smoke tạo ảnh tổng hợp riêng. Full tải GES-50 từ nguồn công khai, chạy đúng 119 lượt, dựng hình và chạy bốn notebook. Đây là giao thức báo cáo, khác tùy chọn --full của run_experiments.py.

```bash
python scripts/reproduce.py --mode smoke
python scripts/reproduce.py --mode full
python scripts/reproduce.py --mode verify
```

Dùng cùng `--out /đường/dẫn/mới` cho cả ba bước nếu muốn đổi thư mục mặc định results/independent. Mỗi bước từ chối ghi đè thư mục đích của nó. Full nhận thêm `--dataset /đường/dẫn/Dataset` để đọc GES-50 có sẵn. Verify nhận `--reference /đường/dẫn/results` chứa metrics/raw.csv và panoramas hoặc reproducibility/image_hashes.json. Không đưa ảnh thật lên Git. Nếu hash điểm ảnh khác, cần cấp ảnh gốc để tính độ lệch và dựng bản đồ sai khác. Full dùng thư mục tạm cho dữ liệu tải về, chỉ giữ manifest và kết quả. Các đường dẫn tương đối trong manifest thuộc phiên chạy đó.

[Báo cáo kiểm chứng độc lập](docs/reproducibility_report.md) · [Cài đặt Ubuntu](docs/ubuntu_setup.md) · [Xử lý sự cố](docs/troubleshooting.md) · [Kết quả kiểm chứng](results/reproducibility/verification_summary.json)
