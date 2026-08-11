# src/data_loader.py
import pandas as pd
import os

def load_defect_data():
    """
    بارگذاری دیتابیس عیوب جوش
    خروجی: DataFrame شامل مشخصات عیوب
    """
    file_path = os.path.join('data', 'defect_data.csv')
    df = pd.read_csv(file_path)
    return df

def get_defect_list():
    """
    دریافت لیست اسامی عیوب
    خروجی: لیستی از نام‌های عیوب
    """
    df = load_defect_data()
    return df['نام_عیب'].tolist()

def get_defects_by_conditions(transfer_mode=None, material=None):
    """
    دریافت عیوب بر اساس شرایط ورودی
    ورودی: حالت انتقال، جنس فلز (اختیاری)
    خروجی: لیستی از عیوب منطبق با شرایط
    """
    df = load_defect_data()
    
    matched = df
    
    # فیلتر بر اساس حالت انتقال
    if transfer_mode:
        matched = matched[matched['حالت_انتقال'].str.contains(transfer_mode, na=False)]
    
    # فیلتر بر اساس جنس فلز
    if material:
        matched = matched[matched['جنس_فلز'].str.contains(material, na=False)]
    
    return matched.to_dict('records')

def get_defect_by_name(defect_name):
    """
    دریافت مشخصات یک عیب خاص
    ورودی: نام عیب
    خروجی: دیکشنری شامل مشخصات عیب
    """
    df = load_defect_data()
    row = df[df['نام_عیب'] == defect_name]
    if len(row) == 0:
        return None
    return row.iloc[0].to_dict()

# تست سریع
if __name__ == "__main__":
    print("🧪 تست بارگذاری دیتابیس عیوب جوش...")
    
    df = load_defect_data()
    print(f"✅ دیتابیس با {len(df)} عیب بارگذاری شد!")
    print("\n📋 لیست عیوب:")
    for defect in get_defect_list():
        print(f"   - {defect}")
    
    print("\n📊 عیوب مرتبط با حالت Spray:")
    defects = get_defects_by_conditions(transfer_mode='Spray')
    for defect in defects:
        print(f"   - {defect['نام_عیب']}: {defect['علت_احتمالی']}")
    
    print("\n📊 عیوب مرتبط با فولاد_کربنی:")
    defects = get_defects_by_conditions(material='فولاد_کربنی')
    for defect in defects:
        print(f"   - {defect['نام_عیب']}: {defect['راهکار_اصلاحی']}")