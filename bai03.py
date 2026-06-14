import logging
import sys
from pathlib import Path

curr_file = Path(__file__).resolve()
log_dir = curr_file.parent
log_path = log_dir / "tournament_app.log"

logging.basicConfig(
    filename = str(log_path),
    filemode = "a",
    level = logging.INFO,
    format = "[%(asctime)s] - [%(levelname)s] - %(message)s",
    encoding = "utf-8"
)

def validate_input(prompt: str, input_type: str = "str") -> str | int:
    """
    Điều hướng nhập liệu, bẫy chuỗi rỗng và ép kiểu số nguyên dương.
    """
    while True:
        user_input = input(prompt).strip()
        if not user_input:
            if input_type == "int":
                print("Điểm số phải là số nguyên. Vui lòng nhập lại.")
            else:
                print("Mã trận đấu không được để trống.")
            continue
            
        if input_type == "int":
            try:
                value = int(user_input)
                if value < 0:
                    print("Điểm số phải lớn hơn hoặc bằng 0.")
                    logging.error(f"Negative score input detected: {value}")
                    continue
                return value
            except ValueError as e:
                print("Điểm số phải là số nguyên. Vui lòng nhập lại.")
                logging.error(f"Invalid score input. Error: {e}")
                continue
        return user_input

def display_matches(match_list: list):
    """
    Hiển thị lịch thi đấu và kết quả các trận đấu hiện có.
    """
    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    if not match_list:
        print("Hiện chưa có trận đấu nào trong hệ thống.")
        return

    print(f"{'Mã trận':<10} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | Trạng thái")
    print("-" * 70)
    for match in match_list:
        try:
            score = f"{match['score_a']}-{match['score_b']}"
            print(f"{match['match_id']:<10} | {match['team_a']:<15} | {match['team_b']:<15} | {score:<7} | {match['status']}")
        except KeyError as e:
            logging.error(f"Missing key while displaying match: {e}")
            continue
            
    logging.info("User viewed the match list.")

def sign_match(match_list: list):
    """
    Thêm một trận đấu mới vào hệ thống giải đấu.
    """
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    while True:
        match_id = input("Nhập mã trận đấu: ").strip()
        if not match_id:
            print("Mã trận đấu không được để trống.")
            logging.warning("User tried to add a match with empty match ID.")
            return
            
        for match in match_list:
            if match.get("match_id") == match_id:
                print(f"Lỗi: Mã trận đấu {match_id} đã tồn tại.")
                logging.warning(f"Match ID {match_id} already exists.")
                return
        else:
            break

    team_a = input("Nhập tên Đội A: ").strip()
    if not team_a:
        print("Tên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    team_b = input("Nhập tên Đội B: ").strip()
    if not team_b:
        print("Tên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"\nThành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")

def update_score(match_list: list):
    """
    Cập nhật điểm số bàn thắng và chuyển trạng thái trận đấu.
    """
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    update_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
    found_match = None
    for match in match_list:
        if match.get("match_id") == update_id:
            found_match = match
            break
            
    if not found_match:
        print(f"Không tìm thấy trận đấu mang mã {update_id}.")
        logging.warning(f"User tried to update non-existing match {update_id}")
        return

    print(f"\nTrận đấu: {found_match['team_a']} vs {found_match['team_b']} ({found_match['status']})")
    score_a = validate_input("Nhập điểm Đội A: ", "int")
    score_b = validate_input("Nhập điểm Đội B: ", "int")

    if score_a == 0 and score_b == 0:
        confirm = input("Tỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
        if confirm == 'y':
            found_match["status"] = "Completed"
        else:
            found_match["status"] = "Pending"
    else:
        found_match["status"] = "Completed"

    found_match["score_a"] = score_a
    found_match["score_b"] = score_b
    print(f"\nThành công: Đã cập nhật tỷ số trận đấu {update_id}.")
    logging.info(f"Match {update_id} score updated successfully")

def determine_winner(match: dict) -> str:
    """
    Hàm phụ trợ phân định kết quả chung cuộc của một trận đấu.
    """
    if match.get("status") == "Pending":
        return "Not Started"
        
    try:
        if match["score_a"] > match["score_b"]:
            return match["team_a"]
        elif match["score_b"] > match["score_a"]:
            return match["team_b"]
        else:
            return "Draw"
    except KeyError as e:
        logging.error(f"Missing key in determine_winner: {e}")
        return "Error"

def generate_report(match_list: list):
    """
    Tổng hợp kết quả các trận đấu đã hoàn thành và lập thống kê.
    """
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    completed_count = 0
    
    for match in match_list:
        if match.get("status") == "Completed":
            winner = determine_winner(match)
            try:
                print(f"{match['match_id']}: {match['team_a']} {match['score_a']}-{match['score_b']} {match['team_b']} | Kết quả: {winner}")
                completed_count += 1
            except KeyError as e:
                logging.error(f"Missing score key in report: {e}")
                continue
                
    if completed_count == 0:
        print("Chưa có trận đấu nào hoàn thành.")
        
    print(f"\nTổng số trận đã hoàn thành: {completed_count}")
    logging.info("User generated tournament report.")

def main():
    matches = [
        {
            "match_id": "M01",
            "team_a": "T1",
            "team_b": "GenG",
            "score_a": 2,
            "score_b": 1,
            "status": "Completed"
        },
        {
            "match_id": "M02",
            "team_a": "JDG",
            "team_b": "BLG",
            "score_a": 0,
            "score_b": 0,
            "status": "Pending"
        }
    ]

    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("====================================================")
        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                display_matches(matches)
            case "2":
                sign_match(matches)
            case "3":
                update_score(matches)
            case "4":
                generate_report(matches)
            case "5":
                print("Đã thoát hệ thống quản lý đội hình!")
                logging.info("System closed and exited.")
                break
            case _:
                print("Lựa chọn chức năng không hợp lệ. Vui lòng chọn lại!")
                logging.warning("Invalid menu choice selected")

if __name__ == "__main__":
    main()