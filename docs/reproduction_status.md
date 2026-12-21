# Trạng thái tái hiện một phần

Đường dẫn C++ tính từ Code. Python tính từ src/stitching. A là ảnh nguồn, B cố định. Không dùng mã hay mô hình đã tải để thực thi.

|Thành phần, vào → ra|Du et al.|C++|Python và trạng thái|Nguồn gốc|Xác minh|Khác biệt và giới hạn|
|---|---|---|---|---|---|---|
|Ảnh → cặp SIFT|§4|Feature/MultiImage.cpp|pipeline.run, đã chạy|Reused from an external library|test_pipeline|OpenCV thay VLFeat, BF và Lowe, một consensus|
|Cặp → H|đối chứng riêng|không áp dụng|geometry.dlt, đủ|Independently implemented|test_dlt, test_degenerate|so với findHomography trên inlier|
|Ảnh → biên HED|§3.2|Util/EdgeDetection.cpp|bỏ HED|Not implemented|đọc readNet|cấm mạng|
|Ảnh → đoạn và cung|§3.2–3.3, §4.2.1|Feature/ImageData.cpp::getContentSamplesPoint|mesh.structures, một phần|Simplified approximation|mesh.png, đếm structures|Canny và LSD, thiếu nối nét và tách góc như gốc|
|Mẫu → tọa độ tương đối|§3.3 (2–4)|Feature/MultiImage.cpp::calcTriangleUV|mesh.triangles, đã làm|Independently implemented|test_triangle|chia phức thay cho kiểm tra dấu, chuẩn hóa theo dây|
|Mẫu và lưới → sai dư hình dạng|§3.3 (5–7)|Mesh/MeshOptimization.cpp::prepareContentPreservingTerm|mesh.basis, triangles, đã làm|Independently implemented|test_basis, test_triangle|hai hàng thực gộp thành một hàng phức|
|Tâm ô → trọng số|§3.4 (8)|Feature/MultiImage.cpp::getSamplesWeight|mesh.cosine, triangles, một phần|Simplified approximation|test_curve_weight, test_triangle|H thay mặt nạ từ matches, EDT thay lan truyền trên đồ thị|
|Inlier → alignment|§3.1 (1), §3.4 (9)|Mesh/MeshOptimization.cpp::prepareAlignmentTerm|mesh.fit, một phần|Simplified approximation|test_mesh_pipeline|B cố định, trọng số đều|
|Đỉnh → local và global|§3.1 (1), §3.4 (9)|Mesh/MeshOptimization.cpp::prepareSimilarityTerm|mesh.fit, một phần|Simplified approximation|tịnh tiến, thử coarse|đồng dạng ô và prior cạnh cố định, không ước lượng camera chung|
|Hệ → đỉnh mới|§3.4 (9)|Stitching/NISwGSP_Stitching.cpp::solve_content|mesh.fit, đã chạy|Reused from an external library|test_mesh_pipeline|SciPy LSMR, chưa đối chiếu phụ lục|
|Đỉnh → ảnh|sau (9)|Stitching/NISwGSP_Stitching.cpp|Mesh.warp, geometry.blend|Independently implemented|test_warp, test_fold, test_black_pixels|Newton, cv.remap, feather khoảng cách|
|APAP độc lập|tùy chọn|Stitching/APAP_Stitching.cpp|chưa làm|Not implemented|không đo|ưu tiên hai nhánh chính|

Công thức, ký hiệu và giả mã ở [Chương 3](methodology.md). Tên APAP-01_garden chỉ một cảnh dữ liệu.
