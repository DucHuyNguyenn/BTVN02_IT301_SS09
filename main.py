"""Agribank Pending Transfers command-line application."""

import sys
import time

from lenh_cho import Node, TransferLine, make_line, money


MIN_AMOUNT = 10_000
MAX_AMOUNT = 500_000_000


def _show_pending(line):
    total_amount = 0
    for transfer in line:
        print(
            f"{transfer.ma_lenh} | {transfer.tai_khoan_nhan} | "
            f"{money(transfer.so_tien)}"
        )
        total_amount += transfer.so_tien
    print(f"Tổng: {len(line)} lệnh, {money(total_amount)}")


def _read_transfer_details():
    account_number = input("Tài khoản nhận: ").strip()
    if len(account_number) != 13 or not account_number.isascii() or not account_number.isdigit():
        print("Lỗi: Số tài khoản phải gồm 13 chữ số")
        return None

    raw_amount = input("Số tiền: ").strip()
    try:
        amount = int(raw_amount)
    except ValueError:
        print("Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
        return None
    if amount < MIN_AMOUNT or amount > MAX_AMOUNT:
        print("Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
        return None
    return account_number, amount


def _enter_transfer(line, used_ids, next_id):
    details = _read_transfer_details()
    if details is None:
        return next_id
    account_number, amount = details
    transfer_id = f"LC{next_id:04d}"
    transfer = Node(transfer_id, account_number, amount)
    line.add_last(transfer)
    used_ids.add(transfer_id)
    print(f"Đã nhập {transfer_id}: {money(amount)}. Còn {line.size} lệnh chờ.")
    return next_id + 1


def _read_positive_integer(prompt, error_message):
    raw_value = input(prompt).strip()
    try:
        value = int(raw_value)
    except ValueError:
        print(error_message)
        return None
    if value <= 0:
        print(error_message)
        return None
    return value


def _process_transfers(line):
    if line.size == 0:
        print("Không còn lệnh chờ xử lý.")
        return
    count = _read_positive_integer(
        "Số lệnh cần xử lý: ",
        "Lỗi: Số lượng phải là số nguyên dương",
    )
    if count is None:
        return
    processed_count = 0
    while processed_count < count:
        transfer = line.remove_first()
        if transfer is None:
            break
        print(f"Đã xử lý {transfer.ma_lenh}.")
        processed_count += 1
    print(f"Đã xử lý {processed_count} lệnh. Còn {line.size} lệnh chờ.")


def _benchmark_drain(size):
    """Time only the removal operation; all node creation is outside timing."""
    list_data = list(range(size))
    linked_line = TransferLine()
    for number in range(size):
        linked_line.add_last(Node(str(number), "0" * 13, 1))

    start = time.perf_counter()
    while list_data:
        list_data.pop(0)
    list_elapsed = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    while linked_line.remove_first() is not None:
        pass
    linked_elapsed = (time.perf_counter() - start) * 1000
    return list_elapsed, linked_elapsed


def _memory_per_item():
    list_slot_bytes = sys.getsizeof([None]) - sys.getsizeof([])
    sample_node = Node("LC0001", "0" * 13, 1)
    node_bytes = sys.getsizeof(sample_node) + sys.getsizeof(sample_node.__dict__)
    return list_slot_bytes, node_bytes


def _measure_performance():
    print("n | pop(0) (ms) | remove_first (ms)")
    for size in (10_000, 20_000, 40_000):
        list_ms, linked_ms = _benchmark_drain(size)
        print(f"{size} | {list_ms:.1f} | {linked_ms:.1f}")
    list_slot_bytes, node_bytes = _memory_per_item()
    print(
        f"Bộ nhớ mỗi phần tử: list {list_slot_bytes} byte, "
        f"node {node_bytes} byte"
    )


def main():
    line = make_line()
    used_ids = {transfer.ma_lenh for transfer in line}
    next_id = 5

    while True:
        print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
        print("1. Xem lệnh chờ")
        print("2. Nhập lệnh")
        print("3. Xử lý lệnh")
        print("4. Đo so sánh với list")
        print("5. Thoát")
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            _show_pending(line)
        elif choice == "2":
            next_id = _enter_transfer(line, used_ids, next_id)
        elif choice == "3":
            _process_transfers(line)
        elif choice == "4":
            _measure_performance()
        elif choice == "5":
            print("Đã thoát chương trình.")
            return
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()
