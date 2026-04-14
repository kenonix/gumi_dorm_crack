import tkinter as tk
from tkinter import messagebox
import urllib.request
import urllib.parse
from datetime import datetime
import webbrowser
import json
import os

# 사용자 정보 저장 파일
DATA_FILE = "user_data.json"

# 구미대학교 생활관 점호 구글 폼 보기 URL (미리채우기용)
# '/formResponse' 대신 '/viewform'을 사용하여 브라우저로 띄웁니다.
FORM_VIEW_URL = "https://docs.google.com/forms/d/e/1FAIpQLScAq26ubtQa3S0RFR82rkOfiSENEXC7xNydjY3p6psOam0fKw/viewform"
FORM_SUBMIT_URL = "https://docs.google.com/forms/d/e/1FAIpQLScAq26ubtQa3S0RFR82rkOfiSENEXC7xNydjY3p6psOam0fKw/formResponse"

# 공지사항 동의 항목 (구글 폼의 체크박스 항목과 정확히 동일해야 인식됩니다)
NOTICES = [
    "호실내 음주, 흡연,취사 금지 Drinking, smoking, and cooking are prohibited inside the room.  Việc uống rượu, hút thuốc và nấu nướng đều bị cấm trong phòng.",
    "쓰레기 분리수거 철저히 하기 Strictly separate waste  Phân loại rác thải của bạn một cách triệt để",
    "세탁기 사용 시 액체세제만 가능(가루세제  금지) Only liquid detergent is allowed when using a washing machine (powder detergent is prohibited)  Khi sử dụng máy giặt, chỉ dùng nước giặt (không dùng bột giặt - sẽ làm hỏng máy giặt).",
    "배달음식 수령은 23::30까지만 가능 Delivery food pickup is only available until 23:30    Dịch vụ giao đồ ăn chỉ hoạt động đến 23:30",
    "세탁기 사용 후 세탁물 바로 회수하기 Retrieve laundry immediately after using the washing machine   Lấy quần áo ra ngay sau khi sử dụng máy giặt.",
    "QR 점호는  저녁 22:30분까지만 가능, 늦게 할 경우 벌점 부여, QR roll call is only permitted until 10:30 PM; late completion will result in penalty points.   Việc điểm danh bằng mã QR chỉ được phép đến 22:30; việc quay lại muộn sẽ bị trừ điểm.",
    "OR점호를 했는데 무단외박 문자를 받았다면  방문요청날 21시에 사감실 방문 요망. If you received a text message regarding unauthorized leave after OR roll call, please visit the Dormitory Supervisor's Office at 21:00 on the requested day.  Nếu bạn đã điểm danh nhưng nhận được tin nhắn về việc vắng mặt không lý do, vui lòng đến văn phòng công tác sinh viên lúc 9 giờ tối vào ngày được yêu cầu đến. If you attended but received a message about an unexcused absence, please come to the student office at 9 PM on the requested day."
]

def save_user_data(name, room, dorm, outing, outing_date, maintenance, consult):
    data = {
        "name": name,
        "room": room,
        "dorm": dorm,
        "outing": outing,
        "outing_date": outing_date,
        "maintenance": maintenance,
        "consult": consult
    }
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print("데이터 저장 실패:", e)

def load_user_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print("데이터 불러오기 실패:", e)
    return {}

def submit_form():
    """사용자가 입력한 데이터를 바탕으로 구글폼을 미리 채워서 웹 브라우저로 띄웁니다."""
    
    # 1. 입력데이터 가져오기
    name = entry_name.get().strip()
    room = entry_room.get().strip()
    dorm = dorm_var.get()
    outing = outing_var.get()
    outing_date = entry_outing_date.get().strip()
    maintenance = entry_maintenance.get().strip()
    consult = consult_var.get()

    # 필수값 검증 (이름, 호실)
    if not name or not room:
        messagebox.showwarning("입력 오류", "이름과 호실을 모두 입력해주세요.")
        return
        
    # 날짜 검증 (외박 선택 시)
    if outing == "외박  overnight today. Tôi sẽ ở ngoài":
        if len(outing_date) != 10 or outing_date.count('-') != 2:
            messagebox.showwarning("입력 오류", "외박 날짜를 올바른 형식(YYYY-MM-DD)으로 입력해주세요.")
            return

    # 2. 구글 폼에 전송할 Payload (데이터) 구성
    # 각 entry.XXXX 값은 폼의 실제 필드 ID를 파싱하여 매핑된 것입니다.
    payload = {
        'entry.1703343873': name,          # 1. 이름
        'entry.2051289048': NOTICES,      # 2. 공지사항 (전체 동의, 리스트 형태로 전달)
        'entry.1638067793': dorm,          # 3. 생활관 종류 (가/나/라 동)
        'entry.310942791': room,          # 4. 몇 호
        'entry.856315428': outing,       # 5. 외박 체크사항
        'entry.840305541': consult,      # 7. 사감 상담 희망여부
    }

    # 외박일 경우 날짜 필드 (Year/Month/Day) 분할 전송 (5-1번 항목)
    if outing == "외박  overnight today. Tôi sẽ ở ngoài":
        year, month, day = outing_date.split("-")
        payload['entry.23456374_year'] = year
        payload['entry.23456374_month'] = month
        payload['entry.23456374_day'] = day

    # 시설보수 요청 (6번 항목)
    if maintenance:
        # 입력사항이 있으면 기타(__other_option__) 선택 후 텍스트 전달
        payload['entry.1925435338'] = '__other_option__'
        payload['entry.1925435338.other_option_response'] = maintenance
    else:
        # 비어있으면 기본값 "없습니다"
        payload['entry.1925435338'] = "없습니다"

    # 데이터 자동 저장
    save_user_data(name, room, dorm, outing, outing_date, maintenance, consult)

    # 3. 미리채워진 구글 폼 URL 생성 및 웹 브라우저로 열기
    try:
        # doseq=True는 NOTICES 리스트가 개별 값으로 여러번 URL 파라미터로 나뉘게 해줍니다.
        # 즉, 7개의 체크박스가 전부 체크된 상태의 링크를 만들어냅니다.
        query_string = urllib.parse.urlencode(payload, doseq=True)
        final_url = f"{FORM_VIEW_URL}?{query_string}"
        
        # 시스템 기본 웹 브라우저로 해당 URL을 엽니다.
        webbrowser.open(final_url)
        
        # 제출 버튼을 잠시 비활성화하여 중복 제출 방지 및 진행 상태 알림
        submit_btn.config(text="3초 후 자동 제출이 진행됩니다...", state="disabled")
        
        def background_submit():
            try:
                # 실제 서버 제출용 데이터 인코딩 및 전송
                data = urllib.parse.urlencode(payload, doseq=True).encode('utf-8')
                req = urllib.request.Request(FORM_SUBMIT_URL, data=data, headers={'User-Agent': 'Mozilla/5.0'})
                response = urllib.request.urlopen(req)
                
                if response.getcode() == 200:
                    messagebox.showinfo("제출 완료!", "인터넷 창에서 확인하신 내용으로 폼이 3초 후 자동 제출되었습니다!\n이제 창을 닫고 편안한 밤 되세요!")
                else:
                    messagebox.showerror("오류", f"제출 처리는 되었으나 응답 코드가 이상합니다: {response.getcode()}")
            except Exception as e:
                messagebox.showerror("제출 오류", f"폼 백그라운드 제출 중 네트워크 오류가 발생했습니다.\n{str(e)}")
            finally:
                # 버튼 상태 원래대로 복구
                submit_btn.config(text="폼 띄워서 확인하고 3초 뒤 자동 제출하기", state="normal")
        
        # root.after를 이용해 3000ms(3초) 뒤에 background_submit 함수를 병렬 실행
        root.after(3000, background_submit)
            
    except Exception as e:
        messagebox.showerror("브라우저 오류", f"웹 브라우저를 여는 중 오류가 발생했습니다.\n{str(e)}")

# ==========================================
# GUI 그래픽 유저 인터페이스 설정 (Tkinter)
# ==========================================
root = tk.Tk()
root.title("구미대학교 생활관 빠른 점호기")
root.geometry("400x600")
root.resizable(True, True)

# 스크롤 지원을 위한 캔버스 및 스크롤바 설정
canvas_frame = tk.Frame(root)
canvas_frame.pack(fill=tk.BOTH, expand=True)

v_scroll = tk.Scrollbar(canvas_frame, orient="vertical")
v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

h_scroll = tk.Scrollbar(canvas_frame, orient="horizontal")
h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

# 캔버스 생성 및 스크롤바와 연결
canvas = tk.Canvas(canvas_frame, yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

v_scroll.config(command=canvas.yview)
h_scroll.config(command=canvas.xview)

# 메인 프레임 (모든 요소를 담을 프레임을 캔버스 안에 생성)
frame = tk.Frame(canvas, padx=20, pady=20)
canvas_window = canvas.create_window((0, 0), window=frame, anchor="nw")

def on_frame_configure(event):
    # 내용물 크기에 맞춰 스크롤 가능 구역(scrollregion) 새로고침
    canvas.configure(scrollregion=canvas.bbox("all"))

frame.bind("<Configure>", on_frame_configure)

def on_canvas_configure(event):
    # 윈도우 크기를 가로로 더 크게 늘렸을 때 내부 요소 크기도 캔버스 크기에 맞춰 꽉 차게 변경
    if canvas.winfo_width() > frame.winfo_reqwidth():
        canvas.itemconfig(canvas_window, width=canvas.winfo_width())

canvas.bind("<Configure>", on_canvas_configure)

tk.Label(frame, text="✅ 생활관 자동 점호 시스템", font=("맑은 고딕", 16, "bold")).pack(pady=(0, 15))

# --- 이름 입력 ---
tk.Label(frame, text="이름 / Name:").pack(anchor="w")
entry_name = tk.Entry(frame, width=40)
entry_name.pack(pady=(0, 10))

# --- 생활관 동 선택 ---
tk.Label(frame, text="현재 생활관 구분:").pack(anchor="w")
dorm_var = tk.StringVar(value="GA DONG (가동)")
tk.Radiobutton(frame, text="가동 (GA DONG)", variable=dorm_var, value="GA DONG (가동)").pack(anchor="w")
tk.Radiobutton(frame, text="나동 (NA DONG)", variable=dorm_var, value="NA DONG(나동)").pack(anchor="w")
tk.Radiobutton(frame, text="라동 (LA DONG)", variable=dorm_var, value="LA DONG(라동)").pack(anchor="w", pady=(0, 10))

# --- 호실 입력 ---
tk.Label(frame, text="몇 호 (예: 101):").pack(anchor="w")
entry_room = tk.Entry(frame, width=40)
entry_room.pack(pady=(0, 10))

# --- 외박 여부 ---
tk.Label(frame, text="외박 여부:").pack(anchor="w")
outing_var = tk.StringVar(value="외박 안함 I don't overnight. Tôi không ở ngoài")

def on_outing_change(*args):
    """외박 선택시에만 날짜 입력란을 활성화시킵니다."""
    if outing_var.get() == "외박  overnight today. Tôi sẽ ở ngoài":
        entry_outing_date.config(state="normal")
    else:
        entry_outing_date.config(state="disabled")

tk.Radiobutton(frame, text="외박 안 함", variable=outing_var, value="외박 안함 I don't overnight. Tôi không ở ngoài").pack(anchor="w")
tk.Radiobutton(frame, text="외박 함", variable=outing_var, value="외박  overnight today. Tôi sẽ ở ngoài").pack(anchor="w")
outing_var.trace_add("write", on_outing_change)

# --- 외박 날짜 ---
tk.Label(frame, text="언제까지 외박하나요? (예: 2026-04-15)").pack(anchor="w")
entry_outing_date = tk.Entry(frame, width=40)
today = datetime.now().strftime("%Y-%m-%d")
entry_outing_date.insert(0, today)
entry_outing_date.config(state="disabled") # 기본 비활성화
entry_outing_date.pack(pady=(0, 10))

# --- 시설보수 요청 ---
tk.Label(frame, text="시설보수 / 불편사항 (없으면 비워두세요):").pack(anchor="w")
entry_maintenance = tk.Entry(frame, width=40)
entry_maintenance.pack(pady=(0, 10))

# --- 사감 상담 ---
tk.Label(frame, text="사감선생님 상담 희망:").pack(anchor="w")
consult_var = tk.StringVar(value="상담 희망하지 않아요/  I don't want consultation / Tôi không muốn tham khảo ý kiến")
tk.Radiobutton(frame, text="희망하지 않음", variable=consult_var, value="상담 희망하지 않아요/  I don't want consultation / Tôi không muốn tham khảo ý kiến").pack(anchor="w")
tk.Radiobutton(frame, text="상담 희망", variable=consult_var, value="상담 희망합니다.  I would like a consultation/ Tôi muốn được tư vấn").pack(anchor="w", pady=(0, 15))

# --- 제출 버튼 ---
submit_btn = tk.Button(frame, text="폼 띄워서 확인하고 3초 뒤 자동 제출하기", command=submit_form, bg="#4CAF50", fg="black", font=("맑은 고딕", 12, "bold"), height=2)
submit_btn.pack(fill=tk.X, pady=10)

# 공지사항 안내문 내용 변경
tk.Label(frame, text="*버튼을 누르면 브라우저 창이 열리며, 내용 확인을 위해 3초 대기 후 자동으로 완전 제출됩니다.", fg="gray", font=("맑은 고딕", 9)).pack(anchor="c")

# 저장된 데이터 불러오기 및 적용
saved_data = load_user_data()
if saved_data:
    if "name" in saved_data and saved_data["name"]:
        entry_name.delete(0, tk.END)
        entry_name.insert(0, saved_data["name"])
    if "room" in saved_data and saved_data["room"]:
        entry_room.delete(0, tk.END)
        entry_room.insert(0, saved_data["room"])
    if "dorm" in saved_data and saved_data["dorm"]:
        dorm_var.set(saved_data["dorm"])
    if "outing" in saved_data and saved_data["outing"]:
        outing_var.set(saved_data["outing"])
        if saved_data["outing"] == "외박  overnight today. Tôi sẽ ở ngoài":
            entry_outing_date.config(state="normal")
        else:
            entry_outing_date.config(state="disabled")
    if "outing_date" in saved_data and saved_data["outing_date"]:
        entry_outing_date.config(state="normal")
        entry_outing_date.delete(0, tk.END)
        entry_outing_date.insert(0, saved_data["outing_date"])
        if outing_var.get() != "외박  overnight today. Tôi sẽ ở ngoài":
            entry_outing_date.config(state="disabled")
    if "maintenance" in saved_data and saved_data["maintenance"]:
        entry_maintenance.delete(0, tk.END)
        entry_maintenance.insert(0, saved_data["maintenance"])
    if "consult" in saved_data and saved_data["consult"]:
        consult_var.set(saved_data["consult"])

# GUI 실행
root.mainloop()
