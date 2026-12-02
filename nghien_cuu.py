"""Nghiên cứu cách đo thời gian đáng tin trong Python cho hàm report_fast.

Đo report_fast trên sổ 50.000 đơn bằng hai phương pháp:
1. 20 lần đo riêng lẻ bằng time.perf_counter().
2. timeit.repeat(repeat=5, number=10) quy đổi về thời gian mỗi lần gọi (ms).

Chạy: python nghien_cuu.py
"""
import statistics
import time
import timeit
from bao_cao_ca import make_big_orders, report_fast

ORDER_COUNT = 50000
TOP_COUNT = 3
PERF_RUNS = 20
REPEAT_COUNT = 5
NUMBER_PER_REPEAT = 10


def measure_perf_counter(orders, runs):
    """Đo thời gian thực thi của report_fast bằng runs lần gọi time.perf_counter() riêng lẻ (ms)."""
    samples_ms = []
    for _ in range(runs):
        start = time.perf_counter()
        report_fast(orders, TOP_COUNT)
        end = time.perf_counter()
        samples_ms.append((end - start) * 1000)
    return samples_ms


def measure_timeit_repeat(orders, repeat, number):
    """Đo bằng timeit.repeat(repeat, number) và trả về list thời gian trung bình mỗi lần gọi (ms)."""
    raw_totals = timeit.repeat(
        lambda: report_fast(orders, TOP_COUNT),
        repeat=repeat,
        number=number,
    )
    return [total_sec * 1000 / number for total_sec in raw_totals]


def summarize(samples_ms):
    """Trả về bộ (nhỏ nhất, lớn nhất, trung vị) từ danh sách số đo (ms)."""
    return min(samples_ms), max(samples_ms), statistics.median(samples_ms)


def main():
    """Chạy cả hai phép đo trên 50.000 đơn và in kết quả thống kê."""
    orders = make_big_orders(ORDER_COUNT)

    print(f"=== ĐO THỜI GIAN report_fast TRÊN {ORDER_COUNT:,} ĐƠN (top = {TOP_COUNT}) ===")
    print()

    # 1. Đo 20 lần riêng lẻ bằng time.perf_counter()
    perf_samples = measure_perf_counter(orders, PERF_RUNS)
    perf_min, perf_max, perf_med = summarize(perf_samples)
    print(f"1) {PERF_RUNS} lần đo bằng time.perf_counter() (ms):")
    print("   Các lần đo:", ", ".join(f"{value:.2f}" for value in perf_samples))
    print(f"   Nhỏ nhất : {perf_min:.2f} ms")
    print(f"   Lớn nhất : {perf_max:.2f} ms")
    print(f"   Trung vị : {perf_med:.2f} ms")
    print()

    # 2. Đo bằng timeit.repeat(repeat=5, number=10)
    timeit_samples = measure_timeit_repeat(orders, REPEAT_COUNT, NUMBER_PER_REPEAT)
    timeit_min, timeit_max, timeit_med = summarize(timeit_samples)
    print(f"2) timeit.repeat(repeat={REPEAT_COUNT}, number={NUMBER_PER_REPEAT}) (ms/lần gọi):")
    print("   Các đợt đo:", ", ".join(f"{value:.2f}" for value in timeit_samples))
    print(f"   Nhỏ nhất : {timeit_min:.2f} ms")
    print(f"   Lớn nhất : {timeit_max:.2f} ms")
    print(f"   Trung vị : {timeit_med:.2f} ms")
    print()

    # Bảng tổng hợp
    print("Bảng tổng hợp (ms/lần gọi):")
    print("Cách đo | Nhỏ nhất (ms) | Lớn nhất (ms) | Trung vị (ms)")
    print(f"20 lần perf_counter | {perf_min:.2f} | {perf_max:.2f} | {perf_med:.2f}")
    print(f"timeit.repeat(5, 10) | {timeit_min:.2f} | {timeit_max:.2f} | {timeit_med:.2f}")


if __name__ == "__main__":
    main()
