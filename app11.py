import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import io
from fpdf import FPDF

# === עיצוב כללי לימין לכל האפליקציה ===
st.markdown("""
    <style>
    .stApp { direction: rtl; text-align: right; }
    h1, h2, h3, h4, h5, h6, p, label { text-align: right !important; }
    .stTextInput label, .stNumberInput label { text-align: right !important; display: block; }
    table { direction: rtl; text-align: right; }
    </style>
""", unsafe_allow_html=True)

# === פונקציות עזר ===
def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches='tight')
    buf.seek(0)
    return buf.read()

def image_to_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except:
        return None

def format_number(x):
    try:
        return f"{int(round(float(x), 0)):,}"
    except:
        return x

# === יצירת PDF עם fpdf2 ===
class PDF(FPDF):
    def header(self):
        pass

    def chapter_title(self, title):
        self.set_font("Arial", "B", 12)
        self.cell(0, 8, title, ln=True, align="R")

    def chapter_body(self, body):
        self.set_font("Arial", "", 11)
        self.multi_cell(0, 8, body, align="R")

def create_pdf(client_name, client_address, client_phone,
               system_kw, cost_per_kw, annual_hours, yield_drop_percent,
               fee_pv, fee_connection, fee_infra, fee_misc,
               full_cost, equity, loan_amount,
               loan_years, loan_rate_percent, inflation_percent,
               insurance_percent, maintenance,
               summary_df_display, detail_df_display,
               fig1_bytes, fig2_bytes, logo_bytes):

    pdf = PDF()
    pdf.add_page()
    pdf.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
    pdf.set_font("DejaVu", "", 12)
               

    # לוגו
    if logo_bytes:
        with open("logo_temp.png", "wb") as f:
            f.write(logo_bytes)
        pdf.image("logo_temp.png", 150, 8, 40)

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "דוח פרויקט סולארי ☀️", ln=True, align="R")
    pdf.ln(5)

    # פרטי לקוח
    pdf.chapter_title("📝 פרטי הלקוח")
    pdf.chapter_body(f"שם הלקוח: {client_name}\nכתובת: {client_address}\nטלפון: {client_phone}")

    # נתוני מערכת
    pdf.chapter_title("🔌 נתוני מערכת סולארית")
    pdf.chapter_body(
        f"גודל המערכת: {system_kw} קילוואט\n"
        f"עלות הקמה לKW: {format_number(cost_per_kw)} ₪\n"
        f"שעות שמש: {format_number(annual_hours)}\n"
        f"פחת תפוקה שנתי: {yield_drop_percent}%"
    )

    # עלויות נוספות
    pdf.chapter_title("💸 השקעות / עלויות נוספות")
    pdf.chapter_body(
        f"אגרת PV: {format_number(fee_pv)} ₪\n"
        f"אגרת הגדלת חיבור: {format_number(fee_connection)} ₪\n"
        f"הגדלת חיבור תשתיות: {format_number(fee_infra)} ₪\n"
        f"בלתי צפוי/שונות: {format_number(fee_misc)} ₪"
    )

    # עלות פרויקט והון עצמי
    pdf.chapter_title("💰 עלות והון עצמי")
    pdf.chapter_body(
        f"סך עלות פרויקט: {format_number(full_cost)} ₪\n"
        f"הון עצמי: {format_number(equity)} ₪\n"
        f"הלוואה דרושה: {format_number(loan_amount)} ₪"
    )

    # נתונים פיננסיים
    pdf.chapter_title("💵 נתונים פיננסיים")
    pdf.chapter_body(
        f"תקופת הלוואה: {loan_years} שנים\n"
        f"ריבית הלוואה: {loan_rate_percent}%\n"
        f"אינפלציה: {inflation_percent}%"
    )

    # הוצאות שנתיות
    pdf.chapter_title("🛠️ הוצאות שנתיות")
    pdf.chapter_body(
        f"ביטוח שנתי: {insurance_percent}%\n"
        f"תחזוקה לקילו וואט: {format_number(maintenance)} ₪"
    )

    # טבלת סיכום
    pdf.chapter_title("📊 טבלת סיכום")
    for row in summary_df_display.to_numpy().tolist():
        pdf.multi_cell(0, 6, " | ".join(map(str, row)), align="R")

    # טבלת פירוט
    pdf.chapter_title("📋 טבלת פירוט שנתית")
    for row in detail_df_display.to_numpy().tolist():
        pdf.multi_cell(0, 5, " | ".join(map(str, row)), align="R")

    # גרפים
    if fig1_bytes:
        with open("fig1_temp.png", "wb") as f:
            f.write(fig1_bytes)
        pdf.add_page()
        pdf.image("fig1_temp.png", x=10, y=20, w=180)

    if fig2_bytes:
        with open("fig2_temp.png", "wb") as f:
            f.write(fig2_bytes)
        pdf.image("fig2_temp.png", x=10, y=150, w=180)

    # החזרת PDF
    return io.BytesIO(pdf.output(dest='S').encode('latin-1'))

# === אפליקציה ראשית ===
def main_app():
    st.set_page_config(page_title="מחשבון פרויקט סולארי", page_icon="☀️")

    # לוגו במסך
    logo_bytes = image_to_bytes("LOGO.png")
    if logo_bytes:
        st.image("LOGO.png", width=200)

    st.markdown("<h1>☀️ מחשבון פרויקט סולארי</h1>", unsafe_allow_html=True)

    # פרטי הלקוח
    client_name = st.text_input("שם הלקוח")
    client_address = st.text_input("כתובת")
    client_phone = st.text_input("טלפון")

    # נתוני מערכת
    system_kw = st.number_input("גודל המערכת (KW DC)", min_value=0.0, step=0.1)
    if system_kw <= 0:
        st.warning("יש להזין גודל מערכת גדול מ־0.")
    elif system_kw > 22.5:
        st.error("⚠️ מחשבון ביתיות, גודל מערכת מקס' 22.5KW")

    cost_per_kw = st.number_input("עלות הקמה לKW (₪)", value=0)
    annual_hours = st.number_input("שעות שמש", value=0)
    yield_drop_percent = st.number_input("פחת תפוקה שנתי (%)", value=0.0, format="%.2f")

    # עלויות נוספות
    fee_pv = st.number_input("אגרת PV", value=0)
    fee_connection = st.number_input("אגרת הגדלת חיבור", value=0)
    fee_infra = st.number_input("הגדלת חיבור תשתיות", value=0)
    fee_misc = st.number_input("בלתי צפוי/שונות", value=0)

    # חישוב עלות פרויקט
    total_system_cost = system_kw * cost_per_kw
    extra_costs = fee_pv + fee_connection + fee_infra + fee_misc
    full_cost = total_system_cost + extra_costs
    st.markdown(f"<h4 style='color:#2E86AB;'>💰 סך עלות פרויקט: {format_number(full_cost)} ₪</h4>", unsafe_allow_html=True)

    # הון עצמי והלוואה
    equity = st.number_input("הון עצמי", value=0)
    if equity > full_cost:
        st.error("❌ הון עצמי לא יכול להיות גבוה מסך עלות הפרויקט.")
    loan_amount = max(full_cost - equity, 0)
    st.markdown(f"<h5 style='color:#C0392B;'>💵 הלוואה דרושה: {format_number(loan_amount)} ₪</h5>", unsafe_allow_html=True)

    # נתונים פיננסיים
    loan_years = st.number_input("תקופת הלוואה (שנים)", value=0)
    if loan_amount > 0 and loan_years <= 0:
        st.error("❌ אם קיימת הלוואה דרושה, יש להזין תקופת הלוואה גדולה מ־0.")
    loan_rate_percent = st.number_input("ריבית הלוואה (% לשנה)", value=0.0, format="%.2f")
    inflation_percent = st.number_input("אינפלציה (% לשנה)", value=0.0, format="%.2f")

    # הוצאות שנתיות
    insurance_percent = st.number_input("ביטוח שנתי (% מעלות הקמה)", value=0.0, format="%.2f")
    maintenance = st.number_input("תחזוקה לקילו וואט (₪)", value=0)

    # כפתור חישוב
    if st.button("💡 חשב"):
        # חישוב
        loan_rate = loan_rate_percent / 100
        inflation = inflation_percent / 100
        yield_drop = yield_drop_percent / 100
        insurance_amount = insurance_percent / 100 * total_system_cost
        maintenance_amount = maintenance * system_kw
        tariff_regular = 0.48
        tariff_indexed = 0.387

        annual_loan_payment = loan_amount * (loan_rate * (1 + loan_rate)**loan_years) / ((1 + loan_rate)**loan_years - 1) if loan_amount > 0 and loan_years > 0 else 0
        years = list(range(1, 26))
        gross_yields = [system_kw * annual_hours * ((1 - yield_drop)**(y-1)) for y in years]
        incomes_regular = [tariff_regular * gy for gy in gross_yields]
        incomes_gradual = [0.6 * gy if y <= 5 else 0.39 * gy for y, gy in zip(years, gross_yields)]
        incomes_indexed = [tariff_indexed * ((1 + inflation)**(y-1)) * gy for y, gy in zip(years, gross_yields)]

        net_regular = [inc - insurance_amount - maintenance_amount for inc in incomes_regular]
        net_gradual = [inc - insurance_amount - maintenance_amount for inc in incomes_gradual]
        net_indexed = [inc - insurance_amount - maintenance_amount for inc in incomes_indexed]

        cashflow_regular, cashflow_gradual, cashflow_indexed = [], [], []
        cum_r = cum_g = cum_i = 0
        moneys = []
        for yr in range(25):
            m_payment = annual_loan_payment if yr < loan_years else 0
            moneys.append(m_payment)
            n_r = net_regular[yr] - m_payment
            n_g = net_gradual[yr] - m_payment
            n_i = net_indexed[yr] - m_payment
            cum_r += n_r
            cum_g += n_g
            cum_i += n_i
            cashflow_regular.append(cum_r)
            cashflow_gradual.append(cum_g)
            cashflow_indexed.append(cum_i)

        # טבלת פירוט
        detail_df_numeric = pd.DataFrame({
            'שנה': years,
            'הכנסה (צמוד מדד)': incomes_indexed,
            'הכנסה (מדורג)': incomes_gradual,
            'הכנסה (רגיל)': incomes_regular,
            'תחזוקה': [maintenance_amount]*25,
            'ביטוח': [insurance_amount]*25,
            'מימון': moneys
        })
        totals_numeric = detail_df_numeric.drop(columns=['שנה']).sum()
        totals_row = pd.DataFrame([['סה"כ'] + totals_numeric.tolist()], columns=detail_df_numeric.columns)
        detail_df_numeric = pd.concat([detail_df_numeric, totals_row], ignore_index=True)
        detail_df_display = detail_df_numeric.copy()
        for col in detail_df_display.columns:
            if col != 'שנה':
                detail_df_display[col] = detail_df_display[col].apply(format_number)

        # טבלת סיכום
        summary_df = pd.DataFrame({
            'מסלול': ["רגיל", "מדורג", "צמוד מדד"],
            'סה\"כ הכנסה ל-25 שנה': [sum(incomes_regular), sum(incomes_gradual), sum(incomes_indexed)],
            'סה\"כ תזרים נטו ל-25 שנה': [cashflow_regular[-1], cashflow_gradual[-1], cashflow_indexed[-1]],
        })
        summary_df_display = summary_df.applymap(format_number)

        # גרפים
        fig1, ax1 = plt.subplots()
        ax1.plot(range(1, 26), cashflow_regular, label="רגיל", color="blue")
        ax1.plot(range(1, 26), cashflow_gradual, label="מדורג", color="green")
        ax1.plot(range(1, 26), cashflow_indexed, label="צמוד מדד", color="orange")
        ax1.legend()
        fig1_bytes = fig_to_bytes(fig1)

        fig2, ax2 = plt.subplots()
        ax2.bar(range(1, 26), incomes_regular, label="רגיל", color="blue", alpha=0.7)
        ax2.bar(range(1, 26), incomes_gradual, label="מדורג", color="green", alpha=0.7)
        ax2.bar(range(1, 26), incomes_indexed, label="צמוד מדד", color="orange", alpha=0.7)
        ax2.legend()
        fig2_bytes = fig_to_bytes(fig2)

        # יצירת PDF
        pdf_buffer = create_pdf(client_name, client_address, client_phone,
                                system_kw, cost_per_kw, annual_hours, yield_drop_percent,
                                fee_pv, fee_connection, fee_infra, fee_misc,
                                full_cost, equity, loan_amount,
                                loan_years, loan_rate_percent, inflation_percent,
                                insurance_percent, maintenance,
                                summary_df_display, detail_df_display,
                                fig1_bytes, fig2_bytes, logo_bytes)

        st.download_button(
            "📄 הורד דו\"ח PDF",
            pdf_buffer,
            f"solar_report_{client_name}_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf"
        )

if __name__ == "__main__":
    main_app()
