# Kiểm chứng độc lập từ GitHub

Đối tượng là [checkpoint 69935673118f278f6c0f66cef6f2eecabf9883db](https://github.com/iwyyTh/image-stitching-reproduction/tree/69935673118f278f6c0f66cef6f2eecabf9883db). Kho ban đầu không có commit. Bản chụp reference.tsv ghi đường dẫn, byte và SHA-256 của 813 tệp trước khi tạo checkpoint, trừ nội bộ Git. original_packages.txt ghi Python và thư viện có sẵn, không dùng để cài thử. Không đưa dữ liệu, môi trường hay ảnh thật lên Git.

## Tái lập bằng README gốc

Clone từ nhánh main khi đang ở checkpoint trên. Phiên thử đầu không dùng script mới. Các lệnh dưới đây chạy trong Bash từ thư mục tạm trống. Tên đầu ra results/new thay cho tên có dấu thời gian. Tách nbconvert theo từng notebook để đo thời gian sau khi xóa đầu ra trong bản tạm.

~~~bash
git clone -b main https://github.com/iwyyTh/image-stitching-reproduction.git firstrepo
cd firstrepo
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m pytest -q
cache=$(mktemp -d)
export XDG_CACHE_HOME="$cache" MPLCONFIGDIR="$cache/mpl" JUPYTER_CONFIG_DIR="$cache/config"
export JUPYTER_RUNTIME_DIR="$cache/runtime" IPYTHONDIR="$cache/ipython"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python scripts/prepare_dataset.py --fetch
python scripts/stitch.py global data/samples/perspective/{0,1}.png --out results/example
python scripts/stitch.py mesh data/samples/perspective/{0,1}.png --out results/example
export STITCH_RUN=results/new
python scripts/run_experiments.py --out "$STITCH_RUN"
python scripts/generate_figures.py --run "$STITCH_RUN"
jupyter nbconvert --clear-output --inplace notebooks/*.ipynb
for file in notebooks/*.ipynb; do
  jupyter nbconvert --to notebook --execute "$file" --output-dir="$STITCH_RUN/notebooks" --ExecutePreprocessor.kernel_name=python3
done
~~~

Chạy lại đúng mã gốc về sau bằng git checkout --detach 6993567 trong bản clone mới trước khi tạo venv. Cần pyproject.toml, requirements.txt, src, configs, scripts, tests, notebooks và mạng tới PyPI và GitHub. Ảnh đầu vào và manifest sinh từ đầu. Không cần CSV tham chiếu khi chạy thí nghiệm. STITCH_RUN trỏ tới số liệu mới cho notebook phân tích. Không gặp lỗi cài, thiếu thư viện hay đường dẫn khi làm theo README. Có 13 cảnh báo API cũ của pyparsing trong Matplotlib. Các phụ thuộc trực tiếp được ghim, phụ thuộc bắc cầu vẫn có thể thay đổi.

## Bằng chứng và quy tắc

Tất cả tên tệp sau thuộc [results/reproducibility](../results/reproducibility). Kiểm tra manifest mới trùng byte bản gốc, gồm cả SHA-256 ảnh, danh sách cặp, graph và thứ tự. Nguồn GES-50 ở 21e5e8889abce3872e97baf1310382e3d3306cf8. Dữ liệu tổng hợp dùng seed 42, OpenCV đặt lại seed 42 mỗi lượt. Giữ nguyên cấu hình. Cạnh vượt biên ở GES-05 vẫn bị loại đúng như gốc.

Trước khi so sánh đặt ngưỡng |mới − gốc| ≤ 10⁻⁹ + 10⁻⁹ |gốc|. Đếm, nhãn, lỗi và pixel phải bằng nhau. Chỉ chấp nhận thiếu khi cả hai thiếu. Khớp khóa loại dữ liệu, cảnh, cạnh, phương pháp, biến thể, chiều rộng, lần lặp. So 119 hàng trước rồi lấy trung bình theo nhóm. metrics_comparison.csv chứa giá trị gốc, mới, chênh tuyệt đối, tương đối (trống nếu mẫu số 0 hoặc không áp dụng), trạng thái. Các dòng MEAN gồm cả no_ges, main, stronger và uniform. reproduced_raw.csv là kết quả mới, độc lập với results/metrics/raw.csv.

Trên sáu cặp thật, cả gốc và lần mới cùng cho các giá trị dưới đây. Mọi độ lệch tuyệt đối ở bảng bằng 0.

|Nhánh|fit px|SSIM|bow px|anisotropy|
|---|---:|---:|---:|---:|
|Global|0.704917|0.706703|5.45e-14|1.147448|
|Mesh|1.171542|0.603125|1.387702|1.024396|

Trong 119 lượt, 116 tạo kết quả, ba lỗi giống gốc gồm blank hai nhánh thiếu đặc trưng và low_overlap global cắt đường chân trời. Không tính lỗi thành điểm 0. Đối chiếu trực tiếp 25 ảnh chính với ảnh lưu trong workspace. Kích thước, pixel BGR giải mã và SHA-256 PNG đều trùng, cực đại, trung bình và phần trăm pixel đổi đều 0. Không có sai khác để vẽ. Git chỉ lưu dấu vân tay ảnh nên khi có sai khác cần bản gốc để định vị.

runtime.csv tách thời gian khỏi kiểm tra số học. Ví dụ GES-01 tại 500 px, global từ 0.455 lên 0.497 giây, mesh từ 0.543 lên 2.094 giây. Máy có tải đồng thời khi kiểm tra môi trường thứ hai. Không suy ra thay đổi tốc độ thuật toán. RSS là đỉnh tiến trình chạy thí nghiệm, không đo đỉnh toàn hệ thống. Dung lượng là kích thước biểu kiến của clone sau khi hoàn tất, chưa gồm cache hệ thống.

## Nghiệm thu

| ID | Kiểm chứng | Trạng thái | Bằng chứng | Vấn đề |
|---|---|---|---|---|
| R01 | Clone GitHub | PASS | 6993567 | Không có lịch sử trước checkpoint |
| R02 | Cài đặt | PASS | venv 2,891 s và pip 49,237 s | Debian 13 |
| R03 | Dữ liệu | PASS | 50 cảnh, 340 ảnh, 370 cạnh, 8 cặp tổng hợp | Cạnh 2→3 GES-05 ngoài giới hạn |
| R04 | pytest | PASS | 23 đạt, 0 lỗi, 0 bỏ qua, 9,27 s | 13 cảnh báo |
| R05 | Global | PASS | 345 inlier trên perspective | low_overlap và blank thất bại như gốc |
| R06 | Mesh + GES | PASS | 345 inlier trên perspective | blank thất bại như gốc |
| R07 | Notebook | PASS | 4 kernel mới, lần lượt 2,577 / 8,809 / 6,429 / 3,944 s | Phải đặt STITCH_RUN |
| R08 | Giao thức đầy đủ | PASS | 28 + 55 + 36 = 119, 112,187 s | Ba lỗi dự kiến |
| R09 | Số học | PASS | 2484 đối chiếu, 0 sai lệch ngoài ngưỡng | Không áp ngưỡng lên thời gian |
| R10 | Dựng hình | PASS | 21 tệp PNG/PDF, 46,586 s | Không so byte biểu đồ thời gian |
| R11 | Chỉ dùng README | PASS | Clone mới chạy độc lập, chọn --fetch | Cần mạng và Python có venv |

Thời gian từ bắt đầu clone tới hết notebook là 332 giây, gồm thời gian điều phối, không cộng lượt xác minh công cụ thứ hai. Debian 13, CPython 3.12.14, Xeon Platinum 8573C, 5 CPU logic. Tổng 2.252.154.027 byte, trong đó venv 692.900.310 byte, dữ liệu 1.510.612.029 byte. RSS 297596 KiB. Các phần tử steps của environment.json lần lượt là venv, pip, pytest, dữ liệu, CLI global, CLI mesh, thí nghiệm, hình. Xem test_results.json để biết số ô và thời gian.

Thay đổi sau checkpoint gồm .gitignore, README.md, PROGRESS.md, scripts/reproduce.py, ba tài liệu reproducibility_report.md, ubuntu_setup.md, troubleshooting.md trong docs, cùng các tệp trong results/reproducibility. Không sửa src, cấu hình, test, notebook gốc hay số liệu gốc. Đã kiểm tra SHA-256 của các tệp kết quả cũ. Chưa thử Ubuntu 26.04 và GPU tích hợp Intel. Xem [cài đặt Ubuntu](ubuntu_setup.md) và [xử lý sự cố](troubleshooting.md).

## Kiểm chứng công cụ bổ sung

Bản clone Git cục bộ độc lập ở 25a2c4d4a03d15d690927874889b0135d8cdc5ff dùng venv thứ hai, không sao chép tệp ngoài Git. Cài lại venv 5,519 s và pip 54,346 s. Smoke chạy trong 34,746 s, gồm 23 test đạt trong 8,31 s, 13 cảnh báo và hai panorama mẫu. Full dùng đối số Dataset trỏ đến dữ liệu gốc vừa tải thành công ở lần đầu, tạo lại toàn bộ mẫu và kết quả trong 230,206 s. Verify dùng CSV và hash trong Git, đạt 2484 phép đối chiếu và 25 ảnh. Thống kê báo cáo chính chỉ lấy lần chạy README. Lệnh từ gốc clone thứ hai sau khi cài editable và kích hoạt venv như trên:

~~~bash
python scripts/reproduce.py --mode smoke
python scripts/reproduce.py --mode full --dataset ../firstrepo/data/raw/official/Dataset
python scripts/reproduce.py --mode verify
~~~
