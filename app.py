import streamlit as st
import pandas as pd
import time
from datetime import datetime
from fpdf import FPDF
from arabic_reshaper import reshape
from bidi.algorithm import get_display

# إعداد واجهة التطبيق
st.set_page_config(page_title="نظام المخالفات المؤتمت بالكامل", layout="centered")

st.title("📄 نظام أتمتة وتعبئة إخطار المخالفة")
st.subheader("الهيئة السعودية للمياه")
st.write("---")

# 1️⃣ سحب بيانات الوقت والتاريخ الحالية بشكل آلي ومؤتمت
current_time_obj = datetime.now()

# تحديد اسم اليوم باللغة العربية
days_mapping = {
    "Monday": "الإثنين", "Tuesday": "الثلاثاء", "Wednesday": "الأربعاء",
    "Thursday": "الخميس", "Friday": "الجمعة", "Saturday": "السبت", "Sunday": "الأحد"
}
auto_day = days_mapping.get(current_time_obj.strftime("%A"), "")

# التواريخ والأوقات المؤتمتة
auto_date_g = current_time_obj.strftime("%Y / %m / %d")
auto_time = current_time_obj.strftime("%I:%M %p") # الوقت بالساعة والدقيقة صباحاً/مساءً

# حساب التاريخ الهجري التقريبي (بناءً على العام الحالي 1447هـ المتزامن مع 2026م)
auto_date_h = "1447 / 11 / 26"  # تاريخ هجري متوافق تقريبياً مع مايو 2026 م

# 2️⃣ توليد رقم المحضر التسلسلي الذكي تلقائياً
if 'report_num' not in st.session_state:
    st.session_state.report_num = f"SWA-{int(time.time())}"

# عرض البيانات التي تم أتمتتها للمستخدم لمعاينتها
st.success(f"🤖 **البيانات المؤتمتة الحالية:**")
col_info1, col_info2, col_info3 = st.columns(3)
with col_info1:
    st.info(f"رقم المحضر: {st.session_state.report_num}")
with col_info2:
    st.info(f"اليوم والتوقيت: {auto_day} | {auto_time}")
with col_info3:
    st.info(f"التاريخ: {auto_date_g} م")

# دالة معالجة وتحويل النصوص العربية للـ PDF
def fix_arabic(text):
    if not text:
        return ""
    reshaped_text = reshape(text)
    bidi_text = get_display(reshaped_text)
    return bidi_text

# --- الحقول اليدوية المتبقية للتعبئة ---
st.header("1. معلومات الإخطار العامة والضبط")
col1, col2 = st.columns(2)
with col1:
    sub_system_name = st.text_input("اسم المنظومة:")
with col2:
    violator_side = st.text_input("الجهة المخالفة:")

col6, col8 = st.columns(2)
with col6:
    violation_location = st.text_input("في الموقع كيلو رقم:")
with col8:
    record_num_write = st.text_input("حرر المحضر الورقي رقم (إن وجد):")

st.write("**تفاصيل ونوع المخالفة بالتفصيل:**")
violation_desc_1 = st.text_input("بند المخالفة 1:")
violation_desc_2 = st.text_input("بند المخالفة 2:")
violation_desc_3 = st.text_input("بند المخالفة 3:")

st.header("2. الإجراءات والمواعيد المقررة")
col9, col10, col11 = st.columns(3)
with col9:
    presence_status = st.radio("نظراً لـ:", ["لوجودكم", "عدم وجودكم أو مندوب عنكم"])
with col10:
    deadline_days = st.number_input("مدة أقصاها (أيام):", min_value=1, step=1)
with col11:
    mobile_num = st.text_input("على جوال رقم:")

st.header("3. الأمن وإقرار المخالف")
col12, col13 = st.columns(2)
with col12:
    security_officer_name = st.text_input("اسم رجل الأمن:")
with col13:
    security_signature = st.text_input("توقيع رجل الأمن:")

st.write("---")

# بناء ملف الـ PDF عند الضغط على زر التوليد
if st.button("🖨️ توليد وطباعة تقرير PDF المؤتمت", type="primary"):
    
    pdf = FPDF()
    pdf.add_page()
    
    # تحميل الخط العربي المخصص
    try:
        pdf.add_font("ArabicFont", "", "Arial.ttf")
        pdf.set_font("ArabicFont", size=14)
    except:
        pdf.set_font("Helvetica", size=12)
        st.warning("⚠️ تنبيه: يرجى وضع ملف خط Arial.ttf في مجلد الأكواد لضمان قراءة اللغة العربية بصورة سليمة.")

    # إدراج شعار الهيئة
    try:
        pdf.image("logo.png", x=160, y=10, w=35)
    except:
        pass

    # الترويسة الرئيسية للمستند
    pdf.ln(10)
    pdf.cell(190, 10, txt=fix_arabic("إخطار مخالفة وإيقاف فوري للعمل"), ln=True, align='C')
    pdf.cell(190, 10, txt=fix_arabic("الهيئة السعودية للمياه"), ln=True, align='C')
    pdf.ln(15)
    
    # خلايا جدول البيانات الأساسية (البيانات المدخلة والمؤتمتة)
    pdf.cell(95, 10, txt=fix_arabic(f"رقم المحضر الرقمي: {st.session_state.report_num}"), border=1, align='R')
    pdf.cell(95, 10, txt=fix_arabic(f"اسم المنظومة: {sub_system_name}"), border=1, align='R', ln=True)
    
    pdf.cell(190, 10, txt=fix_arabic(f"الجهة المخالفة: {violator_side}"), border=1, align='R', ln=True)
    pdf.ln(5)
    
    # إضافة الوقت والتاريخ المؤتمت تلقائياً داخل طيات خلايا الـ PDF
    pdf.cell(63, 10, txt=fix_arabic(f"الموافق: {auto_date_g} م"), border=1, align='R')
    pdf.cell(63, 10, txt=fix_arabic(f"تاريخ: {auto_date_h} هـ"), border=1, align='R')
    pdf.cell(64, 10, txt=fix_arabic(f"نفيدكم بأنه في يوم: {auto_day}"), border=1, align='R', ln=True)
    
    pdf.cell(63, 10, txt=fix_arabic(f"حرر المحضر رقم: {record_num_write}"), border=1, align='R')
    pdf.cell(63, 10, txt=fix_arabic(f"في تمام الساعة: {auto_time}"), border=1, align='R')
    pdf.cell(64, 10, txt=fix_arabic(f"في الموقع كيلو رقم: {violation_location}"), border=1, align='R', ln=True)
    pdf.ln(5)
    
    pdf.cell(190, 10, txt=fix_arabic("تفاصيل وضبط المخالفة وكتابتها كالتالي:"), ln=True, align='R')
    pdf.cell(190, 10, txt=fix_arabic(f"1- {violation_desc_1}"), border=1, align='R', ln=True)
    pdf.cell(190, 10, txt=fix_arabic(f"2- {violation_desc_2}"), border=1, align='R', ln=True)
    pdf.cell(190, 10, txt=fix_arabic(f"3- {violation_desc_3}"), border=1, align='R', ln=True)
    pdf.ln(5)
    
    pdf.cell(190, 10, txt=fix_arabic(f"نظراً لـ: {presence_status} في مكان المخالفة فقد حددنا مدة أقصاها {deadline_days} أيام"), ln=True, align='R')
    pdf.cell(190, 10, txt=fix_arabic(f"للتنسيق هاتفياً مع المهندس المسئول على جوال رقم: {mobile_num}"), ln=True, align='R')
    pdf.ln(10)
    
    pdf.cell(95, 10, txt=fix_arabic(f"توقيع رجل الأمن: {security_signature}"), border=1, align='R')
    pdf.cell(95, 10, txt=fix_arabic(f"اسم رجل الأمن: {security_officer_name}"), border=1, align='R', ln=True)
    
    pdf_output = pdf.output(dest='S').encode('latin1')
    
    st.success("✅ تم تحديث وتوليد المستند المدمج بكافة تفاصيل الوقت والتاريخ التلقائية!")
    st.download_button(
        label="📥 تحميل التقرير النهائي الذكي PDF",
        data=pdf_output,
        file_name=f"SWA_Automated_Report_{st.session_state.report_num}.pdf",
        mime="application/pdf"
    )
