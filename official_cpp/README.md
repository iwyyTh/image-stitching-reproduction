# Biên dịch GSP và GES-GSP chính thức trên Linux

Gói này tái tạo hai bản C++ cùng nguồn của Peng Du và cộng sự, *Geometric Structure Preserving Warp for Natural Image Stitching* (CVPR 2022). Bản vá dùng các đường dẫn bắt đầu bằng `Code/`, tính từ gốc kho chính thức tại commit `21e5e8889abce3872e97baf1310382e3d3306cf8`. [Bài báo và phụ lục](https://openaccess.thecvf.com/content/CVPR2022/html/Du_Geometric_Structure_Preserving_Warp_for_Natural_Image_Stitching_CVPR_2022_paper.html) · [Mã nguồn tại commit đã chọn](https://github.com/flowerDuo/GES-GSP-Stitching/tree/21e5e8889abce3872e97baf1310382e3d3306cf8/Code)

## Cài đặt và biên dịch

Môi trường đối chiếu gồm Ubuntu 26.04, GCC 15.2 với C++17 và OpenMP, CMake 4.2.3 (cấu hình yêu cầu từ 3.16), OpenCV 4.10 với DNN và ximgproc, Eigen 3.4 và VLFeat 0.9.21. Trên Ubuntu có thể cài các gói phát triển bằng lệnh sau.

```sh
sudo apt update
sudo apt install build-essential cmake git tar libopencv-dev libopencv-contrib-dev libeigen3-dev libvlfeat-dev python3-opencv
```

Trong clone mới, chạy từ thư mục gốc của dự án tái hiện để lấy mã, ảnh và mô hình từ kho chính thức. Nếu đã có kho này tại đúng commit, có thể liên kết nó vào `data/raw/official` và bỏ qua bước tải.

```sh
mkdir -p data/raw
git clone https://github.com/flowerDuo/GES-GSP-Stitching.git data/raw/official
git -C data/raw/official checkout --detach 21e5e8889abce3872e97baf1310382e3d3306cf8
```

Script chuẩn bị đọc trực tiếp các tệp từ commit cố định bằng `git archive`, kiểm tra rồi áp dụng bản vá vào thư mục mới `official_cpp/source`. Tệp `model/CropLayer.h` là mã C++ cần khi biên dịch. Ảnh và trọng số HED không thuộc bản xuất.

```sh
official_cpp/scripts/prepare_source.sh
official_cpp/scripts/build.sh 0
official_cpp/scripts/build.sh 1
```

| RUN_TYPE | Nhánh xử lý trong mã chính thức | Tệp thực thi mặc định |
| --- | --- | --- |
| 0 | GSP gọi `solve` với phép trộn tuyến tính | `official_cpp/build/gsp/ges_stitching` |
| 1 (mặc định) | GES-GSP gọi `solve_content`, bổ sung hạng bảo toàn cấu trúc với trọng số gốc 1,5 | `official_cpp/build/ges-gsp/ges_stitching` |

Hai bản Linux đã thử chỉ khác nhau ở giá trị hằng `RUN_TYPE` trong phần mã được biên dịch. Gói truyền giá trị này qua CMake lúc biên dịch để dùng chung một cây nguồn. Mỗi lần gọi `build.sh` dùng một tác vụ biên dịch và cấu hình Release `-O1 -DNDEBUG` của hai bản Linux.

Để kiểm chứng ở một vị trí tạm, dùng thư mục nguồn đích chưa tồn tại và hai thư mục build riêng. Có thể thay đối số `data/raw/official` bằng đường dẫn đến một kho Git khác có chứa commit đã chọn.

```sh
work=$(mktemp -d)
official_cpp/scripts/prepare_source.sh data/raw/official "$work/source"
official_cpp/scripts/build.sh 0 "$work/source" "$work/gsp"
official_cpp/scripts/build.sh 1 "$work/source" "$work/ges-gsp"
```

## Các thay đổi tương thích

| Tệp | Thay đổi so với commit chính thức |
| --- | --- |
| `Configure.h` | Bỏ BOM và tiêu đề Windows `direct.h`. Khai báo tường minh `filesystem`, `cmath`, `cstring`, `limits`, `iomanip` và `numeric`. Khi đóng gói, thêm macro chọn `RUN_TYPE`, giữ mặc định 1. |
| `Stitching/Parameter.cpp` | Bỏ BOM, thay `_mkdir` bằng `std::filesystem::create_directories` cho kết quả và ảnh gỡ lỗi. Sau khi đọc thư mục, sắp xếp và in chỉ số từng ảnh để đối chiếu với đồ thị ghép. |
| `Feature/ImageData.h`, `Util/Thin.h` | Dùng đường dẫn tiêu đề OpenCV cài trên Linux là `opencv2/imgproc/types_c.h`. |
| `Feature/MultiImage.cpp` | Thêm trực tiếp tiêu đề `Eigen/Geometry`. |
| `Util/Thin.cpp` | Bỏ dấu chấm phẩy thừa sau chỉ thị include. |
| `Util/EdgeDetection.cpp` | Bỏ BOM và `#pragma once` ở tệp triển khai. Đọc cấu hình và trọng số HED từ `./model/` thay cho đường dẫn ổ đĩa Windows. |

CMake dùng danh sách đơn vị biên dịch của hai bản Linux, tìm OpenCV, Eigen, OpenMP và VLFeat trong môi trường cài đặt. Bản vá giữ nguyên tiền xử lý HED, ngưỡng phát hiện, công thức năng lượng, siêu tham số và các bộ giải của tác giả.

## Giới hạn khi sử dụng

- Chỉ số ảnh của đồ thị phụ thuộc vào thứ tự tên tệp. Nếu mọi tên trước phần mở rộng đều là chữ số, bản Linux sắp theo giá trị số rồi theo tên đầy đủ khi bằng nhau. Giá trị số phải nằm trong miền của `std::stoull`. Nếu có tên khác dạng số, toàn bộ danh sách được sắp theo thứ tự từ điển.
- Khi thực thi, chương trình tìm `input-data/<tên cảnh>/<tên cảnh>-STITCH-GRAPH.txt` và ảnh theo thư mục làm việc hiện hành. HED đọc `model/deploy.prototxt` và `model/hed_pretrained_bsds.caffemodel` từ cùng vị trí đó. Dữ liệu và mô hình phải được chuẩn bị riêng theo quyền sử dụng tương ứng.
- Chương trình ghi vào `input-data/0_results` và `input-data/1_debugs` dưới thư mục làm việc. Dùng thư mục chạy riêng nếu cần bảo toàn kết quả cũ.
- Phạm vi kiểm chứng của Task 01 là khả năng áp dụng bản vá và biên dịch trên môi trường nêu trên. Chất lượng panorama, độ trùng khớp từng điểm ảnh và các cấu hình Linux khác chưa được kiểm chứng trong nhiệm vụ này.

## Chạy một cảnh và đọc kết quả

Từ thư mục gốc của dự án, chạy từng lệnh sau. Script dùng Python từ `.venv` của dự án nếu có, hoặc `python3` trên PATH. Trình điều phối cần Python từ 3.9 với mô-đun `cv2` để kiểm tra ảnh. Chương trình ghép ảnh là tệp thực thi C++ của Task 01. Nếu thiếu tệp thực thi của phương pháp đã chọn, script gọi lại các bước chuẩn bị và biên dịch của Task 01 khi cần.

```sh
bash official_cpp/scripts/run_scene.sh --method gsp --scene GES-01_Building-1
bash official_cpp/scripts/run_scene.sh --method ges-gsp --scene GES-01_Building-1
```

Trình điều phối kiểm tra khả năng giải mã ảnh màu, số ảnh, ảnh tâm, góc quay, chỉ số cạnh và tính liên thông của đồ thị. Mỗi lượt dùng một thư mục làm việc tạm với các liên kết đến ảnh, đồ thị và hai tệp HED chính thức. Chương trình mặc định dùng `OMP_NUM_THREADS=2` và giữ giá trị do người chạy đặt nếu có. Thứ tự tên ảnh thực tế trong log phải khớp quy tắc sắp xếp của bản vá.

Kết quả nằm trong `official_cpp/results/<cảnh>/<phương pháp>/`. Thư mục này chứa `panorama.png`, hai ảnh phủ toàn cảnh `mesh.png` và `border.png`, `execution.log`, `metrics.json` và toàn bộ thư mục `debug/` với tên tệp gốc. Để chạy lại, chuyển thư mục kết quả của phương pháp sang vị trí lưu trữ khác trước. Git bỏ qua toàn bộ kết quả sinh ra.

### Nguồn và ý nghĩa các chỉ số

- `metrics.json` đọc từ log của chính lượt chạy. Số ảnh lấy từ `images_count`; dòng `[#Images : 1]` trong chương trình đếm đối số cảnh. Giá trị thiếu được ghi là `null`, kể cả số mẫu hình học của GSP.
- `solver_runtime_s` lấy từ dòng `Solve Ax = b`. `wall_runtime_s` đo bằng đồng hồ đơn điệu từ lúc gọi tiến trình C++ đến khi tiến trình kết thúc, bao gồm ghi ảnh và đánh giá. Dòng `Time:` của tác giả dùng đồng hồ CPU và kết thúc trước phần đánh giá.
- C++ ghi các chỉ số đánh giá vào hai tệp văn bản trong `debug/`. Trình điều phối nối nội dung hai tệp vào cuối `execution.log`. Với khoảng cách Euclid giữa cặp điểm sau biến dạng là *d*, mã của tác giả ghi `author_reported_rmse` bằng `sqrt(mean(d))`. Công thức RMSE theo định nghĩa thông dụng là `sqrt(mean(d²))`.
- `mean_warping_residual` dùng RMS khoảng cách của các đỉnh lưới tới đường thẳng khớp cho từng hàng hoặc cột, rồi lấy trung bình các đường trong từng ảnh và trung bình các ảnh. `author_reported_residual_sd` dùng RMS quanh giá trị RMS của từng đường, rồi tổng hợp tương tự. Độ lệch chuẩn thông thường lấy tâm là trung bình số học. Hai số trong JSON lấy từ dòng tổng kết cuối của tệp W_Residual; các dòng mang nhãn chỉ số ảnh là tổng tích lũy.

### Đối chiếu trên ảnh thật GES-01_Building-1

Đã chạy hai tệp thực thi được biên dịch ở Task 01, với hai luồng OpenMP và thứ tự `0.jpg`, `1.jpg`, `2.jpg`. Bảng ghi giá trị của lần chạy mới. Các đại lượng ngoài thời gian khớp với log và tệp đánh giá trong bộ kết quả thủ công của cùng cảnh ở độ chính xác được ghi.

| Đại lượng | GSP | GES-GSP |
| --- | ---: | ---: |
| Số ảnh | 3 | 3 |
| Mẫu hình học | null | 1134 |
| Ma trận (hàng × cột) | 9090 × 2100 | 11358 × 2100 |
| Số vòng lặp | 429 | 349 |
| Sai số ước lượng của bộ giải | 2.19939e-16 | 1.91573e-16 |
| RMSE do tác giả báo cáo | 0.920326 | 0.933322 |
| Phần dư biến dạng trung bình | 1.37549 | 1.25765 |
| SD phần dư do tác giả báo cáo | 0.726634 | 0.685556 |
| Thời gian giải mới / thủ công (s) | 0.2620 / 0.0578 | 0.2231 / 0.0493 |
| Thời gian thực toàn tiến trình mới (s) | 5.187018 | 14.628751 |

So sánh ảnh PNG sau giải mã ở độ sâu gốc, kể cả kênh alpha. Cả panorama, mesh và border có kích thước 968 × 1113 (rộng × cao) với GSP và 965 × 1109 với GES-GSP. Cả sáu phép đối chiếu đều cho 0 pixel khác và sai lệch tuyệt đối lớn nhất bằng 0 trên bốn kênh 8 bit. Log thủ công thiếu thời gian thực toàn tiến trình tương ứng. Kết quả kiểm chứng giới hạn ở cảnh thật này trên môi trường đã mô tả.
