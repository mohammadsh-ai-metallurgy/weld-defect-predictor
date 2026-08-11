# app.py - برنامه اصلی با منوی تعاملی
import sys
import os

# افزودن مسیر src به مسیرهای جستجوی پایتون
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import load_defect_data, get_defect_list
from defect_predictor import DefectPredictor

def display_header():
    """نمایش هدر برنامه"""
    print("\n" + "="*70)
    print("🔍 سیستم پیش‌بینی عیوب جوش GMAW")
    print("   (Weld Defect Predictor)")
    print("   پیش‌بینی عیوب بر اساس پارامترهای جوشکاری")
    print("="*70)

def get_user_input():
    """گرفتن ورودی از کاربر"""
    print("\n📥 لطفاً اطلاعات زیر را وارد کنید:\n")
    
    print("【 پارامترهای جوشکاری 】")
    current = float(input("   جریان (A): "))
    voltage = float(input("   ولتاژ (V): "))
    speed = float(input("   سرعت جوش (mm/s): "))
    
    print("\n【 حالت انتقال فلز 】")
    print("   گزینه‌ها: Short Circuit, Globular, Spray, Pulsed")
    transfer_mode = input("   حالت انتقال: ").strip()
    
    print("\n【 جنس فلز 】")
    print("   گزینه‌ها: فولاد_کربنی, فولاد_زنگ‌نزن, آلومینیوم, منیزیم, مس")
    material = input("   جنس فلز: ").strip()
    
    print("\n【 نوع گاز محافظ 】")
    print("   گزینه‌ها: CO2, Ar+CO2, Ar+O2, Ar, He+Ar, Ar+H2")
    gas_type = input("   نوع گاز: ").strip()
    
    print("\n【 ضخامت ورق (اختیاری) 】")
    thickness_input = input("   ضخامت (mm) (یا Enter برای رد کردن): ").strip()
    thickness = float(thickness_input) if thickness_input else None
    
    return {
        'current': current,
        'voltage': voltage,
        'speed': speed,
        'transfer_mode': transfer_mode,
        'material': material,
        'gas_type': gas_type,
        'thickness': thickness
    }

def display_result(result, inputs):
    """نمایش نتایج"""
    print("\n" + "="*70)
    print("📊 نتایج پیش‌بینی عیوب جوش:")
    print("="*70)
    
    print(f"\n🔧 پارامترهای ورودی:")
    print(f"   جریان: {inputs['current']} A")
    print(f"   ولتاژ: {inputs['voltage']} V")
    print(f"   سرعت: {inputs['speed']} mm/s")
    print(f"   حالت انتقال: {inputs['transfer_mode']}")
    print(f"   جنس فلز: {inputs['material']}")
    print(f"   گاز محافظ: {inputs['gas_type']}")
    if inputs['thickness']:
        print(f"   ضخامت: {inputs['thickness']} mm")
    
    print(f"\n🔸 سطح ریسک کلی: {result['risk_level']}")
    
    print("\n📋 عیوب پیش‌بینی‌شده:")
    if not result['defects']:
        print("   ✅ هیچ عیبی پیش‌بینی نشد.")
    else:
        for pred in result['defects'][:5]:
            emoji = "🔴" if pred['probability'] > 60 else "🟡" if pred['probability'] > 30 else "🟢"
            print(f"   {emoji} {pred['defect']}: {pred['probability']}% (ریسک: {pred['risk']})")
            print(f"      📝 علت: {pred['cause']}")
            print(f"      💡 راهکار: {pred['solution']}")
    
    print("\n💡 توصیه‌ها:")
    for rec in result['recommendations']:
        print(f"   {rec}")
    
    print("\n" + "="*70)

def show_all_defects():
    """نمایش همه عیوب"""
    print("\n📋 لیست همه عیوب جوش:")
    print("-"*70)
    
    df = load_defect_data()
    print(df.to_string(index=False))

def main():
    """برنامه اصلی"""
    
    display_header()
    
    # بارگذاری دیتابیس
    try:
        df = load_defect_data()
        print(f"✅ دیتابیس با {len(df)} عیب بارگذاری شد!")
    except Exception as e:
        print(f"❌ خطا در بارگذاری دیتابیس: {e}")
        return
    
    # ایجاد شیء پیش‌بینی‌کننده
    predictor = DefectPredictor()
    
    while True:
        print("\n" + "-"*70)
        print("📋 منوی اصلی:")
        print("  1. 🔍 پیش‌بینی عیوب")
        print("  2. 📋 مشاهده همه عیوب")
        print("  3. 🚪 خروج")
        print("-"*70)
        
        choice = input("👉 انتخاب شما (1-3): ")
        
        if choice == '1':
            # دریافت ورودی
            inputs = get_user_input()
            
            print("\n🔄 در حال پیش‌بینی عیوب...")
            
            try:
                # پیش‌بینی عیوب
                result = predictor.predict_defects(
                    current=inputs['current'],
                    voltage=inputs['voltage'],
                    speed=inputs['speed'],
                    transfer_mode=inputs['transfer_mode'],
                    material=inputs['material'],
                    gas_type=inputs['gas_type'],
                    thickness=inputs['thickness']
                )
                
                # نمایش نتایج
                display_result(result, inputs)
                
            except Exception as e:
                print(f"❌ خطا در پیش‌بینی: {e}")
            
        elif choice == '2':
            show_all_defects()
            
        elif choice == '3':
            print("\n👋 خداحافظ! موفق باشید.")
            print("📌 پروژه شما در گیت‌هاب: weld-defect-predictor")
            break
        else:
            print("❌ انتخاب نامعتبر!")

if __name__ == "__main__":
    main()