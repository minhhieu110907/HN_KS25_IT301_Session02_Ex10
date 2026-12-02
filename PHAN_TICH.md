# Phân tích và thiết kế: bảng xếp hạng Liên Quân

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Xem top k)** | `k_text` (`str` chuyển thành `int > 0`). | Tối đa $k$ dòng (nếu $k > n$ thì in đủ $n$ dòng): `<hạng>. <tên> - <điểm> điểm` (bằng điểm: người đăng ký trước đứng trước). | - `k` không phải số nguyên dương (`0`, âm, thập phân, chữ): `Lỗi: Số người phải là số nguyên dương`<br>- Danh sách rỗng: không in dòng nào. |
| **2 (Cập nhật điểm)** | `name` (`str`, không phân biệt hoa/thường, bỏ khoảng trắng hai đầu), `delta_text` (`str` số nguyên trong `[-100, 100]`, chấp nhận `+25`, `-40`). | `<tên chuẩn> có <điểm mới> điểm, hạng <h>/<n>.` (nếu bị trừ quá điểm hiện có thì điểm về `0`). | - Tên không tồn tại: `Lỗi: Không có người chơi <tên>`<br>- Điểm trận ngoài `[-100, 100]` hoặc không phải số nguyên (`1.5`, chữ): `Lỗi: Điểm trận phải là số nguyên từ -100 đến 100` |
| **3 (Tra cứu hạng)** | `name` (`str`, không phân biệt hoa/thường, bỏ khoảng trắng hai đầu). | `Hạng của <tên chuẩn>: <h>/<n> (<điểm> điểm).` | - Không tìm thấy người chơi: `Không có người chơi <tên>.` |
| **4 (Đo so sánh)** | Không cần nhập thêm. | Bảng 3 dòng ứng với $n = 500, 1.000, 2.000$: $n$, thời gian bản cũ (ms), thời gian bản mới (ms) kèm hệ số tăng `(x...)`. | Không có bẫy nhập liệu. |
| **5 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"5"`). | Chọn `"5"`: in `Đã khóa bảng xếp hạng. GG!` và thoát. | Nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình

1. Khởi tạo `players = make_players()` (bản sao 6 người chơi mẫu theo thứ tự đăng ký).
2. Vào vòng lặp `while True`:
   - Gọi `show_menu()` hiển thị 5 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: gọi `top_menu(players)` — kiểm tra `k` nguyên dương, gọi `top_fast(players, k)` và in top $k$.
   - Nếu `choice == "2"`: gọi `match_menu(players)` — gọi `apply_match(players, name, delta_text)` cập nhật điểm (chặn dưới ở `0`), dùng `rank_fast` lấy hạng mới và in kết quả (hoặc bắt `ValueError` in `Lỗi: <thông báo>`).
   - Nếu `choice == "3"`: gọi `_lookup_menu(players)` — tìm bằng `find_player(players, name)`, tra hạng bằng `rank_fast(players, name)` và in hạng (hoặc báo không có người chơi).
   - Nếu `choice == "4"`: gọi `benchmark_menu()` — chạy `benchmark((500, 1000, 2000))` bằng `timeit` và in bảng so sánh.
   - Nếu `choice == "5"`: in `Đã khóa bảng xếp hạng. GG!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 2. Phân tích bản cũ

| Hàm | Việc làm | Số bước theo n | Big-O |
|---|---|---|---|
| `top_slow(players, k)` | Sao chép `players` sang `pool`. Lặp tối đa $\min(k, n)$ lần; mỗi lần quét toàn bộ phần tử còn lại trong `pool` tìm người có điểm cao nhất rồi `pop(best)` (lấy phần tử cuối danh sách ở mảng động còn tốn dịch chuyển phần tử). | Khi $k \approx n$: $\sum_{m=1}^{n} m = \frac{n(n+1)}{2}$ phép so sánh (cộng thêm chi phí `pop`). Với $k$ bất kỳ: $O(k \cdot n)$ (khi $k = n$ là $\approx n^2/2$ bước). | $O(n^2)$ khi $k = n$ (tổng quát $O(k \cdot n)$). |
| `rank_slow(players, name)` | Gọi `top_slow(players, len(players))` để dựng **toàn bộ** bảng xếp hạng dài $n$, sau đó mới duyệt tuyến tính để tìm vị trí của `name`. | $\frac{n(n+1)}{2}$ bước dựng bảng $+$ tối đa $n$ bước tìm tên $\approx \frac{n^2}{2}$ bước. | $O(n^2)$ |

**Vì sao tra hạng một người lại tốn như dựng cả bảng?**
Trong `rank_slow`, dù mục tiêu chỉ cần biết có bao nhiêu người đứng trước đúng 1 người chơi `name`, hàm lại chọn cách gọi `top_slow(players, len(players))` để sắp xếp chọn lại toàn bộ $n$ người chơi từ đầu đến cuối trước khi tìm tên. Vì vậy chi phí để trả lời hạng cho 1 người bị đẩy lên bằng chi phí dựng cả bảng xếp hạng ($O(n^2)$).

## 3. Thiết kế bản mới; bằng điểm

### `top_fast(players, k)`
- **Cách làm**: Nếu $k \le 0$ hoặc `players` rỗng thì trả về `[]`. Ngược lại, dùng hàm dựng sẵn `sorted(players, key=lambda player: player[1], reverse=True)[:k]`. Không làm thay đổi danh sách `players` ban đầu.
- **Giải thích bằng điểm vẫn đúng thứ tự**: Thuật toán sắp xếp của Python (Timsort) đảm bảo **tính ổn định (stable)** ngay cả khi truyền `reverse=True`. Khi hai người chơi có cùng giá trị khóa `player[1]` (bằng điểm nhau), Timsort bảo toàn đúng thứ tự tương đối ban đầu của họ trong `players` — tức người đăng ký trước luôn đứng trước người đăng ký sau (ví dụ `ShadowFox` đứng trước `KiraVN` dù cả hai đều `2350` điểm).

### `rank_fast(players, name)`
- **Cách làm** (không gọi bản cũ, không sắp xếp):
  1. Duyệt qua `players` một lượt để tìm vị trí đăng ký `target_index` và điểm `target_score` của `name` (so khớp không phân biệt hoa/thường, bỏ khoảng trắng hai đầu). Nếu không thấy thì trả về `None`.
  2. Duyệt lại `players` đúng một lượt: đếm số người `ahead` thỏa điều kiện đứng trước người cần tìm — tức người có điểm cao hơn hẳn (`score > target_score`), **hoặc** bằng điểm nhưng đăng ký trước (`score == target_score and index < target_index`).
  3. Trả về `ahead + 1`.
- **Giải thích bằng điểm vẫn đúng thứ tự**: Điều kiện `score > target_score or (score == target_score and index < target_index)` biểu diễn chính xác quan hệ đứng trước của `top_slow` (vì `top_slow` dùng phép so sánh ngặt `>` nên chỉ đổi vị trí khi điểm lớn hơn hẳn, còn bằng điểm sẽ lấy người có chỉ số nhỏ hơn trước). Do đó hạng trả về luôn trùng khớp tuyệt đối với `rank_slow`.

## 4. Big-O và số đo

- **Big-O hai bản**:
  - `top_slow`: $O(k \cdot n)$ ($O(n^2)$ khi $k = n$); `top_fast`: $O(n \log n)$ (với 200.000 người chơi chạy trong vài chục ms, dưới ngưỡng 2 giây).
  - `rank_slow`: $O(n^2)$ thời gian, $O(n)$ bộ nhớ phụ; `rank_fast`: $O(n)$ thời gian, $O(1)$ bộ nhớ phụ.

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `xep_hang.benchmark((500, 1000, 2000))`:

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 8.8 | 0.05 |
| 1.000 | 16.8 (x1.9) | 0.10 (x2.0) |
| 2.000 | 64.6 (x3.8) | 0.20 (x2.0) |

Khi $n$ tăng gấp đôi từ $1.000$ lên $2.000$, bản cũ `rank_slow` tăng gần gấp 4 lần ($16.8 \to 64.6$ ms, đặc trưng của $O(n^2)$), trong khi bản mới `rank_fast` chỉ tăng đúng gấp 2 lần ($0.10 \to 0.20$ ms, đặc trưng của $O(n)$) và nhanh hơn hàng trăm lần.

## Nghiên cứu mở rộng

Kết quả đo trực tiếp bằng `nghien_cuu.py` trên Python 3.14.2 (AMD64):

| Dữ liệu 200.000 số | Thời gian sorted (ms) |
|---|---|
| Ngẫu nhiên | 26.89 |
| Đã xếp | 1.43 |
| Xếp ngược | 1.67 |
| Đã xếp, đảo 1% | 3.50 |

### Tính ổn định và Timsort

- **Tính ổn định (stability) là gì?** Một thuật toán sắp xếp được gọi là ổn định nếu khi hai phần tử có **khóa sắp xếp bằng nhau**, thứ tự tương đối ban đầu của chúng trong danh sách đầu vào được giữ nguyên ở đầu ra.
- **Vì sao `top_fast` cần tính ổn định?** Đề bài quy định khi hai người chơi bằng điểm thì ai đăng ký trước (đứng trước trong `players`) phải xếp hạng cao hơn. Nhờ `sorted()` dùng Timsort có tính ổn định (kể cả với `reverse=True`), ta chỉ cần sắp theo một khóa duy nhất là điểm số (`key=lambda player: player[1], reverse=True`) mà không cần tạo khóa ghép gồm chỉ số đăng ký.
- **Vì sao Timsort chạy rất nhanh trên dữ liệu gần như đã xếp?**
  Timsort là thuật toán lai giữa **Merge Sort** và **Insertion Sort**, được thiết kế để tận dụng trật tự có sẵn trong dữ liệu thực tế:
  1. **Phát hiện các đoạn có sẵn thứ tự (*natural runs*)**: Thay vì chia nhỏ toàn bộ mảng thành từng phần tử lẻ như Merge Sort cổ điển, Timsort duyệt một lượt để nhận diện các đoạn tăng dần hoặc giảm dần ngặt sẵn có (đoạn giảm dần sẽ được đảo ngược lại tại chỗ thành tăng dần). Với mảng đã xếp sẵn hoặc xếp ngược, chỉ có **1 run** duy nhất dài $n$ nên không phải trộn gì cả ($O(n)$).
  2. **Dùng Binary Insertion Sort cho run ngắn và Galloping mode khi trộn**: Với mảng đã xếp nhưng đảo 1% vị trí, phần lớn các phần tử vẫn tạo thành ít run dài; các run ngắn được nối bằng Binary Insertion Sort đến kích thước tối thiểu `minrun`, và quá trình trộn tận dụng chế độ *gallop* (tìm kiếm nhị phân để bỏ qua nhanh các dãy liên tiếp nhỏ hơn/lớn hơn hẳn). Nhờ đó thời gian chạy trên mảng đảo 1% chỉ khoảng **3.50 ms** so với **26.89 ms** trên dữ liệu ngẫu nhiên hoàn toàn.

### Nguồn đã đọc

1. Python Software Foundation — *Sorting Techniques (Sorting HOW TO)*: [https://docs.python.org/3/howto/sorting.html](https://docs.python.org/3/howto/sorting.html) (phần *Sort Stability and Complex Sorts*).
2. Python Software Foundation — *CPython `listsort.txt` (Tim Peters' Timsort description)*: [https://github.com/python/cpython/blob/main/Objects/listsort.txt](https://github.com/python/cpython/blob/main/Objects/listsort.txt).
