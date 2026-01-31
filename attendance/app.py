import qrcode
import pandas as pd
import io
import os
import datetime
from flask import Flask, render_template, request, redirect, url_for, send_file, flash, send_from_directory

app = Flask(__name__)
app.secret_key = 'usth_secret_key_2024'

# --- CẤU HÌNH ---
HOST_IP = '172.16.10.31'  # IP từ máy của bạn
PORT = 5000
DATA_FILE = 'students.csv'
ATTENDANCE_FILE = 'attendance_log.csv'

# --- HÀM HỖ TRỢ ---
def load_students():
    """Đọc danh sách sinh viên"""
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame(columns=['ID', 'Name'])
    # Dùng dtype=str để giữ số 0 ở đầu ID nếu có
    return pd.read_csv(DATA_FILE, dtype={'ID': str}, encoding='utf-8')

def load_attendance():
    """Đọc log điểm danh"""
    if not os.path.exists(ATTENDANCE_FILE):
        return pd.DataFrame(columns=['ID', 'Name', 'Time', 'IP_Address', 'Status'])
    return pd.read_csv(ATTENDANCE_FILE, dtype={'ID': str}, encoding='utf-8')

# Khởi tạo file log nếu chưa có
if not os.path.exists(ATTENDANCE_FILE):
    pd.DataFrame(columns=['ID', 'Name', 'Time', 'IP_Address', 'Status']).to_csv(ATTENDANCE_FILE, index=False, encoding='utf-8-sig')

# --- ROUTES (ĐƯỜNG DẪN) ---

@app.route('/')
def index():
    """Trang Dashboard của Giáo viên"""
    link = f"http://{HOST_IP}:{PORT}/sign-in"
    
    # Đọc dữ liệu điểm danh hiện tại
    df = load_attendance()
    
    # Sắp xếp mới nhất lên đầu
    if not df.empty:
        df = df.sort_values(by='Time', ascending=False)

    return render_template('index.html', link=link, tables=[df.to_html(classes='table table-striped', index=False)], titles=df.columns.values)

@app.route('/generate_qr')
def generate_qr():
    """Tạo ảnh QR Code"""
    url = f"http://{HOST_IP}:{PORT}/sign-in"
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

@app.route('/sign-in', methods=['GET', 'POST'])
def sign_in():
    """Trang điểm danh cho Sinh viên"""
    client_ip = request.remote_addr # Lấy IP của sinh viên
    
    if request.method == 'POST':
        student_id = request.form.get('student_id').strip()
        students = load_students()
        
        # 1. Kiểm tra ID có trong danh sách lớp không
        student_info = students[students['ID'] == student_id]
        
        if student_info.empty:
            flash("❌ Mã sinh viên không tồn tại trong danh sách lớp!", "error")
            return redirect(url_for('sign_in'))
        
        student_name = student_info.iloc[0]['Name']
        
        # 2. Kiểm tra xem đã điểm danh chưa
        att_log = load_attendance()
        if str(student_id) in att_log['ID'].values:
            flash(f"⚠️ Chào {student_name}, bạn đã điểm danh rồi!", "warning")
            return redirect(url_for('sign_in'))

        # 3. Lưu điểm danh
        now = datetime.datetime.now().strftime("%H:%M:%S")
        new_entry = pd.DataFrame([[student_id, student_name, now, client_ip, 'Có mặt']], 
                                 columns=['ID', 'Name', 'Time', 'IP_Address', 'Status'])
        
        # Ghi vào file (mode='a' là append - ghi nối tiếp)
        new_entry.to_csv(ATTENDANCE_FILE, mode='a', header=False, index=False, encoding='utf-8-sig')
        
        flash(f"✅ Thành công! Đã ghi nhận {student_name}.", "success")
        return redirect(url_for('sign_in'))

    return render_template('form.html')

@app.route('/export')
def export_excel():
    """Xuất file Excel"""
    df = load_attendance()
    filename = f"DiemDanh_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    df.to_excel(filename, index=False)
    return send_file(filename, as_attachment=True)

@app.route('/reset')
def reset():
    """Xóa dữ liệu điểm danh (làm mới buổi học)"""
    pd.DataFrame(columns=['ID', 'Name', 'Time', 'IP_Address', 'Status']).to_csv(ATTENDANCE_FILE, index=False, encoding='utf-8-sig')
    return redirect(url_for('index'))

if __name__ == '__main__':
    print(f"--- HỆ THỐNG ĐIỂM DANH USTH ---")
    print(f"👉 Giáo viên mở: http://{HOST_IP}:{PORT}")
    print(f"👉 Sinh viên phải kết nối WiFi 'USTH Classroom'")
    # host='0.0.0.0' để cho phép máy khác trong mạng truy cập
    app.run(host='0.0.0.0', port=PORT, debug=True)