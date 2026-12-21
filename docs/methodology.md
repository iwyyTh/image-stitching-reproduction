# Chương 3. Phương pháp

## 3.1 Tổng quan
Cố định ảnh B. Điểm ảnh A có tọa độ cột x, hàng y được đưa sang hệ B. So sánh ánh xạ projective toàn cục với lưới song tuyến tính có ràng buộc tam giác GES. Lưới có thể điều chỉnh biến dạng theo vị trí nhưng cần dữ liệu đủ phủ và điều hòa. Đây là biến thể hai ảnh, khác mô hình nhiều ảnh của Du và cộng sự.

## 3.2 Sơ đồ
~~~mermaid
flowchart LR
 A[Hai ảnh] --> S[SIFT và KNN]
 S --> R[Lowe và RANSAC]
 R --> D[DLT chuẩn hóa]
 D --> H[Warp phối cảnh]
 D --> W[Ước lượng vùng chồng]
 A --> C[Canny và LSD]
 C --> T[Mẫu tam giác]
 T --> L[LSMR]
 W --> L
 R --> L
 L --> M[Nghịch đảo lưới]
 M --> F[Mặt nạ và feather]
 H --> F
 F --> P[Cắt panorama]
~~~

## 3.3 Trích xuất và đối sánh
Đổi kích thước theo chiều rộng, giữ tỷ lệ, chuyển xám. SIFT mô tả phân bố hướng gradient quanh cực trị không gian tỷ lệ. BF tìm hai descriptor gần nhất bằng chuẩn Euclid. Giữ $d_1<0.75d_2$ để loại cặp mơ hồ. RANSAC lấy mẫu tối thiểu bốn cặp, kiểm tra đồng thuận 3 px. Cả hai nhánh dùng cùng inlier. Điều này cô lập ảnh hưởng warp nhưng có thể loại mặt phẳng phụ ngay từ đầu.

## 3.4 Hình học toàn cục
Với điểm thuần nhất $x=(x,y,1)^T$ và đích $(u,v)$, quan hệ $x'\sim Hx$ cho hai hàng $[x^T,0,-ux^T]$ và $[0,x^T,-vx^T]$. Đưa mỗi tập về tâm 0, khoảng cách trung bình $\sqrt 2$ bằng $T_A,T_B$. Nghiệm $\min_{\|h\|=1}\|Ah\|^2$ là vector phải cuối SVD. Dùng SVD đầy đủ khi ma trận 8×9 để giữ hướng null. Khôi phục $H=T_B^{-1}\tilde H T_A$, chia cho $H_{33}$. Loại thiếu hạng, điểm trùng toàn bộ, ma trận điều kiện quá lớn hoặc đường chân trời cắt ảnh khi warp toàn cục.

## 3.5 Lưới
Chia mỗi chiều thành $\lceil (n-1)/40\rceil$ khoảng đều. Với tọa độ ô $(s,t)$, hàng $B(p)$ có bốn hệ số $((1-s)(1-t),s(1-t),(1-s)t,st)$. Gọi $Z$ là vector đỉnh mới dạng số phức $x+iy$. Khi đó $F(p)=B(p)Z$. Nghịch đảo từng ô lồi bằng Newton tối đa bảy bước cho $P=A+se+tf+stk$, với $e,f$ là hai cạnh từ đỉnh A và $k=D-B-C+A$. Bỏ pixel ngoài ô hoặc sai dư trên 0.001 px. Từ chối Jacobian không dương ở góc.

## 3.6 Bảo toàn hình học
Theo §3.2–3.3, thay HED bằng Canny 60/150, tách contour ngoài tại điểm xa điểm đầu nhất, bổ sung đoạn LSD. Lấy $n=\lfloor L/40\rfloor$ khoảng đều theo độ dài cung L, cần ít nhất hai khoảng và dây cung dài ít nhất 40 px. Với hai đầu $a,b$ và mẫu $p$, đặt $r=(p-a)/(b-a)$ trong mặt phẳng phức. Trong (2), (5), ma trận quay theo chiều kim đồng hồ tương ứng $-i$, nên $r=u-ih$. Phép chia cho dây cung chuẩn hóa cả độ cao và hình chiếu dọc dây. Cách này bảo đảm tái tạo tọa độ gốc, tránh nhập nhằng dấu và đơn vị khi đọc (3–4). Với đường thẳng, phần ảo bằng 0.

Theo (5–7), $E_p=|F(p)-F(a)-r(F(b)-F(a))|^2$. Nếu mọi mẫu có sai số 0 và hai neo khác nhau thì toàn bộ mẫu cùng chịu một phép đồng dạng. Theo (8), đặt
$$w=\max(0.01,(1+\cos(\pi d_o/(d_o+d_b)))/2).$$
Chiếu tâm ô bằng H để phân loại vùng chồng. $d_o$ là khoảng cách Euclid tới tâm ô không chồng gần nhất, $d_b$ tới biên ảnh nguồn. Ngoài vùng chồng đặt 1. Khi toàn bộ ô chồng, chọn trọng số đều 1 vì không có ô ngoài làm mốc. Bên trong vùng chồng, ưu tiên căn chỉnh khi ở gần biên ảnh nguồn nhưng xa vùng không chồng.

## 3.7 Tối ưu hóa
Bài báo (1), (9) kết hợp alignment, local similarity, global similarity và GES. Dưới đây là **hệ của đồ án**. Gọi $A,B,C,D$ là bốn đỉnh mới theo thứ tự từng hàng, $\rho$ là chiều cao chia chiều rộng ô gốc. Đặt
$$L_c=|C-A-i\rho(B-A)|^2+|D-B-i\rho(B-A)|^2.$$
Hai cạnh đứng phải là bản quay và co giãn của cạnh ngang. Với cặp khớp $(p_j,q_j)$, đặt $\alpha=\sum\overline{(p_j-\bar p)}(q_j-\bar q)/\sum|p_j-\bar p|^2$ (thanh trên p, q riêng lẻ là trung bình, trên hiệu là liên hợp). Tối thiểu hóa
$$\sum_j|F(p_j)-q_j|^2+0.75\sum_c L_c+0.05\sum_{c,e}|e'-\alpha e|^2+1.5\sum_{\text{cấu trúc}}\sum_p w_p E_p.$$
$e,e'$ là cạnh trước và sau warp, cạnh chung tính cho cả hai ô. Hệ số 0.05 do đồ án chọn. Xếp hàng thưa nhân căn bậc hai trọng số, giải bằng SciPy LSMR với dung sai $10^{-10}$, giới hạn 2000 vòng. Không tạo nghịch đảo ma trận chuẩn.

## 3.8 Ghép ảnh
Tịnh tiến hộp bao của các đỉnh và ảnh B về canvas không âm. Dùng nội suy tuyến tính và mặt nạ riêng để giữ pixel đen. Với khoảng cách tới nền $d_A,d_B$, lấy $(d_A I_A+d_B I_B)/(d_A+d_B)$ tại pixel hợp lệ. Cắt hộp bao hợp hai mặt nạ, có thể còn góc đen. Feather không xử lý vật di động.

## 3.9 Giả mã
~~~text
Đọc cặp, chuẩn hóa kích thước, tìm SIFT và lọc KNN
Ước lượng inlier, khớp lại H bằng DLT
Nếu global → chiếu A bằng H
Nếu mesh → lấy mẫu biên, tính r và w, lập hệ, giải Z, kiểm tra và đảo ô
Ghép với B qua hai mặt nạ, trả panorama và dữ liệu chẩn đoán
~~~

## 3.10 Minh họa
Sau khi chạy generate_figures.py, đọc results/figures theo thứ tự stages.png (tối đa 60 liên kết mỗi bước), perspective_Homo.png, mesh.png, perspective_Mesh.png, perspective_compare.png và errors.pdf. Màu cam chỉ vùng chung trong hình hai lớp. Hai bản đồ sai số sử dụng chung thang màu.
