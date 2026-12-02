"""Chương trình menu dòng lệnh bảng xếp hạng Liên Quân. Chạy: python main.py"""
from xep_hang import make_players, top_fast, rank_fast, find_player, apply_match, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GARENA LIÊN QUÂN - BẢNG XẾP HẠNG MÙA 30 =====")
    print("1. Xem top k")
    print("2. Cập nhật điểm sau trận")
    print("3. Tra cứu hạng")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def top_menu(players):
    """Chức năng 1: hỏi k (số nguyên dương), in top k "<hạng>. <tên> - <điểm> điểm"."""
    raw_k = input("Số người: ").strip()
    if not (raw_k.isascii() and raw_k.isdigit()):
        print("Lỗi: Số người phải là số nguyên dương")
        return

    k = int(raw_k)
    if k <= 0:
        print("Lỗi: Số người phải là số nguyên dương")
        return

    top_players = top_fast(players, k)
    for rank, (name, score) in enumerate(top_players, start=1):
        print(f"{rank}. {name} - {score} điểm")


def match_menu(players):
    """Chức năng 2: hỏi tên và điểm trận; in điểm mới và hạng mới, hoặc "Lỗi: <thông báo>"."""
    name = input("Tên người chơi: ")
    delta_text = input("Điểm trận (+/-): ")
    try:
        player = apply_match(players, name, delta_text)
        rank = rank_fast(players, player[0])
        print(f"{player[0]} có {player[1]} điểm, hạng {rank}/{len(players)}.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _lookup_menu(players):
    """Chức năng 3: tra cứu hạng của một người chơi."""
    raw_name = input("Tên người chơi: ").strip()
    player = find_player(players, raw_name)
    if player is None:
        print(f"Không có người chơi {raw_name}.")
        return
    rank = rank_fast(players, player[0])
    print(f"Hạng của {player[0]}: {rank}/{len(players)} ({player[1]} điểm).")


def _format_ms(ms, prev_ms, decimals):
    """Định dạng thời gian (ms) kèm hệ số tăng so với kích thước trước."""
    base = f"{ms:.{decimals}f}"
    if prev_ms is None or prev_ms == 0:
        return base
    return f"{base} (x{ms / prev_ms:.1f})"


def benchmark_menu():
    """Chức năng 4: in bảng thời gian tra hạng của bản cũ và bản mới với n = 500, 1.000, 2.000."""
    rows = benchmark(SIZES)
    print("n | bản cũ (ms) | bản mới (ms)")
    prev_slow = None
    prev_fast = None
    for n, ms_slow, ms_fast in rows:
        col_slow = _format_ms(ms_slow, prev_slow, 1)
        col_fast = _format_ms(ms_fast, prev_fast, 2)
        print(f"{n} | {col_slow} | {col_fast}")
        prev_slow = ms_slow
        prev_fast = ms_fast


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    players = make_players()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            top_menu(players)
        elif choice == "2":
            match_menu(players)
        elif choice == "3":
            _lookup_menu(players)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã khóa bảng xếp hạng. GG!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
