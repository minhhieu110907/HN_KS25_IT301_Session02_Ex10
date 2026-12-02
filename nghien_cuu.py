"""Nghiên cứu mở rộng về Timsort trong Python:
1. Đo thời gian sorted() trên 200.000 số với 4 phân bố dữ liệu.
2. Minh họa tính ổn định (stability) với trường hợp người chơi bằng điểm.
"""
import random
import timeit

SIZE = 200_000


def build_datasets(n=SIZE, seed=42):
    """Tạo 4 bộ dữ liệu kích thước n để khảo sát hiệu năng Timsort."""
    rng = random.Random(seed)

    already_sorted = list(range(n))
    reversed_sorted = list(range(n - 1, -1, -1))

    random_data = already_sorted[:]
    rng.shuffle(random_data)

    # Đảo ngẫu nhiên 1% số vị trí trên mảng đã xếp sẵn
    nearly_sorted = already_sorted[:]
    swap_count = max(1, int(n * 0.01))
    for _ in range(swap_count):
        i = rng.randrange(n)
        j = rng.randrange(n)
        nearly_sorted[i], nearly_sorted[j] = nearly_sorted[j], nearly_sorted[i]

    return [
        ("Ngẫu nhiên", random_data),
        ("Đã xếp", already_sorted),
        ("Xếp ngược", reversed_sorted),
        ("Đã xếp, đảo 1%", nearly_sorted),
    ]


def measure_sorted(datasets, number=5):
    """Đo thời gian trung bình (ms) của sorted() trên từng bộ dữ liệu."""
    results = []
    for label, data in datasets:
        elapsed = timeit.timeit(lambda d=data: sorted(d), number=number)
        avg_ms = (elapsed / number) * 1000
        results.append((label, avg_ms))
    return results


def demo_stability():
    """Minh họa tính ổn định của Timsort khi có nhiều người chơi bằng điểm."""
    players = [
        ["ShadowFox", 2350],
        ["Bông", 1980],
        ["KiraVN", 2350],
        ["MèoMun", 1520],
        ["Tí Nị", 2100],
        ["Zed99", 1980],
    ]
    ranked = sorted(players, key=lambda player: player[1], reverse=True)
    print("Minh họa tính ổn định (bằng điểm giữ thứ tự đăng ký trước):")
    for idx, (name, score) in enumerate(ranked, start=1):
        print(f"  {idx}. {name} - {score} điểm")


def main():
    datasets = build_datasets()
    print(f"Đo sorted() trên {SIZE:,} số nguyên:")
    print("Dữ liệu 200.000 số | Thời gian sorted (ms)")
    for label, avg_ms in measure_sorted(datasets):
        print(f"{label:18s} | {avg_ms:.2f}")
    print()
    demo_stability()


if __name__ == "__main__":
    main()
