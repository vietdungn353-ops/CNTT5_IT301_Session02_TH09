"""Nghiên cứu mở rộng bài 9: đo thời gian report_fast bằng perf_counter và timeit.repeat."""
import statistics
import time
import timeit
from bao_cao_ca import make_big_orders, report_fast


if __name__ == "__main__":
    orders = make_big_orders(50000)

    # 20 lần đo riêng lẻ bằng time.perf_counter (đơn vị ms).
    times_perf = []
    for _ in range(20):
        t0 = time.perf_counter()
        report_fast(orders, 3)
        t1 = time.perf_counter()
        times_perf.append((t1 - t0) * 1000)

    # timeit.repeat(repeat=5, number=10), chia cho 10 để ra ms trung bình mỗi lần gọi.
    raw_repeat = timeit.repeat(lambda: report_fast(orders, 3), repeat=5, number=10)
    times_repeat = [(t / 10) * 1000 for t in raw_repeat]

    print(
        f"20 lần perf_counter (ms): min = {min(times_perf):.2f}, "
        f"max = {max(times_perf):.2f}, median = {statistics.median(times_perf):.2f}"
    )
    print(
        f"timeit.repeat(5, 10) (ms/lần): min = {min(times_repeat):.2f}, "
        f"max = {max(times_repeat):.2f}, median = {statistics.median(times_repeat):.2f}"
    )
