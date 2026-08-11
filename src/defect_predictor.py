# src/defect_predictor.py
import numpy as np
from data_loader import get_defects_by_conditions, get_defect_by_name

class DefectPredictor:
    """
    کلاس پیش‌بینی عیوب جوش در GMAW
    بر اساس پارامترهای جوشکاری و شرایط محیطی
    """
    
    def __init__(self):
        """مقداردهی اولیه کلاس"""
        self.defects = []
        self.recommendations = []
        self.risk_levels = []
    
    def predict_defects(self, current, voltage, speed, transfer_mode, material, gas_type, thickness=None):
        """
        پیش‌بینی عیوب احتمالی بر اساس پارامترها
        
        ورودی:
            current: جریان (A)
            voltage: ولتاژ (V)
            speed: سرعت جوش (mm/s)
            transfer_mode: حالت انتقال فلز
            material: جنس فلز
            gas_type: نوع گاز محافظ
            thickness: ضخامت ورق (اختیاری)
        
        خروجی:
            دیکشنری شامل عیوب پیش‌بینی‌شده و توصیه‌ها
        """
        # دریافت عیوب مرتبط با شرایط
        candidate_defects = get_defects_by_conditions(transfer_mode, material)
        
        if len(candidate_defects) == 0:
            return {
                'defects': [],
                'recommendations': ['⚠️ هیچ عیبی برای این شرایط یافت نشد.'],
                'risk_level': 'کم'
            }
        
        # محاسبه احتمال هر عیب
        predictions = []
        for defect in candidate_defects:
            probability = self._calculate_probability(
                defect, current, voltage, speed, gas_type, thickness
            )
            predictions.append({
                'defect': defect['نام_عیب'],
                'probability': probability,
                'cause': defect['علت_احتمالی'],
                'solution': defect['راهکار_اصلاحی'],
                'risk': defect['سطح_ریسک']
            })
        
        # مرتب‌سازی بر اساس احتمال
        predictions = sorted(predictions, key=lambda x: x['probability'], reverse=True)
        
        # تولید توصیه‌ها
        recommendations = self._generate_recommendations(predictions)
        
        return {
            'defects': predictions,
            'recommendations': recommendations,
            'risk_level': self._determine_risk_level(predictions)
        }
    
    def _calculate_probability(self, defect, current, voltage, speed, gas_type, thickness):
        """
        محاسبه احتمال وقوع یک عیب خاص
        """
        probability = 0.0
        
        # بررسی علت احتمالی عیب
        cause = defect['علت_احتمالی']
        
        if 'گاز' in cause or 'اکسیداسیون' in cause:
            if gas_type in ['CO2', 'Ar+CO2']:
                probability += 30
            if 'گاز محافظ ناکافی' in cause:
                probability += 40
        
        if 'حرارت' in cause or 'سرعت' in cause:
            # محاسبه حرارت ورودی تقریبی
            heat_input = (voltage * current) / speed
            if heat_input > 1000:
                probability += 35
            elif heat_input < 500:
                probability += 30
        
        if 'جریان' in cause:
            if current > 300:
                probability += 30
            elif current < 100:
                probability += 25
        
        if 'سرد شدن' in cause:
            if thickness and thickness > 15:
                probability += 25
            elif speed > 8:
                probability += 20
        
        # محدود کردن احتمال
        return min(100, max(10, probability + 10))
    
    def _generate_recommendations(self, predictions):
        """
        تولید توصیه‌های اصلاحی بر اساس عیوب پیش‌بینی‌شده
        """
        recommendations = []
        
        for pred in predictions[:3]:  # سه عیب اول
            if pred['probability'] > 50:
                recommendations.append(f"⚠️ عیب {pred['defect']} با احتمال {pred['probability']}%")
                recommendations.append(f"   💡 راهکار: {pred['solution']}")
            elif pred['probability'] > 30:
                recommendations.append(f"📌 عیب {pred['defect']} با احتمال {pred['probability']}%")
                recommendations.append(f"   💡 پیشنهاد: {pred['solution']}")
        
        if not recommendations:
            recommendations.append("✅ احتمال وقوع عیوب پایین است.")
        
        return recommendations
    
    def _determine_risk_level(self, predictions):
        """
        تعیین سطح ریسک کلی بر اساس عیوب پیش‌بینی‌شده
        """
        high_risk = any(p['risk'] == 'بالا' and p['probability'] > 40 for p in predictions)
        medium_risk = any(p['risk'] == 'متوسط' and p['probability'] > 50 for p in predictions)
        
        if high_risk:
            return 'بالا'
        elif medium_risk:
            return 'متوسط'
        else:
            return 'کم'

# تست سریع
if __name__ == "__main__":
    print("🧪 تست کلاس پیش‌بینی عیوب جوش...")
    
    predictor = DefectPredictor()
    
    # تست با یک نمونه
    print("\n📊 تست ۱ - پارامترهای معمولی (فولاد کربنی، Spray):")
    result = predictor.predict_defects(
        current=250,
        voltage=28,
        speed=6,
        transfer_mode='Spray',
        material='فولاد_کربنی',
        gas_type='Ar+CO2',
        thickness=10
    )
    
    print(f"\n🔧 سطح ریسک کلی: {result['risk_level']}")
    print("\n📋 عیوب پیش‌بینی‌شده:")
    for pred in result['defects']:
        print(f"   - {pred['defect']}: {pred['probability']}% (ریسک: {pred['risk']})")
        print(f"     علت: {pred['cause']}")
        print(f"     راهکار: {pred['solution']}")
    
    print("\n💡 توصیه‌ها:")
    for rec in result['recommendations']:
        print(f"   {rec}")
    
    # تست ۲ - شرایط نامناسب
    print("\n📊 تست ۲ - شرایط نامناسب (جریان بالا، سرعت کم):")
    result = predictor.predict_defects(
        current=350,
        voltage=32,
        speed=3,
        transfer_mode='Spray',
        material='فولاد_کربنی',
        gas_type='CO2',
        thickness=20
    )
    
    print(f"\n🔧 سطح ریسک کلی: {result['risk_level']}")
    print("\n📋 عیوب پیش‌بینی‌شده:")
    for pred in result['defects'][:3]:  # سه عیب اول
        print(f"   - {pred['defect']}: {pred['probability']}%")