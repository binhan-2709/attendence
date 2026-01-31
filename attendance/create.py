import pandas as pd

data = {
    'ID': [
        '2024001', '2024002', '2024003', '2024004', '2024005', 
        '2024006', '2024007', '2024008', '2024009', '2024010',
        '2024011', '2024012', '2024013', '2024014', '2024015', 
        '2024016', '2024017', '2024018', '2024019', '2024020'
    ],
    'Name': [
        'Nguyễn Văn An', 'Trần Thị Bích', 'Lê Hoàng Nam', 'Phạm Minh Tuấn', 'Hoàng Thị Mai',
        'Vũ Đức Thắng', 'Đặng Thu Hà', 'Bùi Văn Long', 'Đỗ Thị Lan', 'Ngô Quang Huy',
        'Dương Văn Hùng', 'Lý Thị Thu', 'Vương Quốc Khánh', 'Trịnh Minh Hiếu', 'Phan Thanh Hằng',
        'Cao Văn Đạt', 'Đinh Thị Ngọc', 'Lâm Bảo Châu', 'Hà Phương Thảo', 'Trương Tấn Tài'
    ]
}

df = pd.DataFrame(data)
df.to_csv('students.csv', index=False, encoding='utf-8-sig')
print("Đã tạo file students.csv thành công!")