"""Build auditable 5-year financial model (.xlsx) for AunJai Wellness Residence Khon Kaen."""
import pathlib
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT_PATH = pathlib.Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home\deliverables\KhonKaen_Wellness_Financial_Model.xlsx")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Styling tokens
FONT_NAME = "Tahoma"
HDR_FILL = PatternFill("solid", fgColor="0F4C45")
SUB_FILL = PatternFill("solid", fgColor="DCECE7")
ACCENT_FILL = PatternFill("solid", fgColor="FEF3C7")
WARN_FILL = PatternFill("solid", fgColor="FEE2E2")
ZEBRA_FILL = PatternFill("solid", fgColor="F7F5EE")
TOTAL_FILL = PatternFill("solid", fgColor="E2EFEA")

FONT_HDR = Font(name=FONT_NAME, size=11, bold=True, color="FFFFFF")
FONT_TITLE = Font(name=FONT_NAME, size=14, bold=True, color="0F4C45")
FONT_SUB = Font(name=FONT_NAME, size=11, bold=True, color="0F4C45")
FONT_INPUT = Font(name=FONT_NAME, size=10, color="0000FF")
FONT_FORM = Font(name=FONT_NAME, size=10, color="000000")
FONT_LINK = Font(name=FONT_NAME, size=10, color="008000")
FONT_BOLD = Font(name=FONT_NAME, size=10, bold=True, color="000000")
FONT_NOTE = Font(name=FONT_NAME, size=9, italic=True, color="4B5563")

THIN = Side(border_style="thin", color="CBD5E1")
DOUBLE = Side(border_style="double", color="0F4C45")
BORDER_DATA = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_TOTAL = Border(top=THIN, bottom=DOUBLE, left=THIN, right=THIN)

FMT_THB = "#,##0;(#,##0);\"-\""
FMT_PCT = "0.0%"
FMT_PCT2 = "0.00%"
FMT_DEC = "0.00"

def style_header(ws, row, cols, title_list):
    for idx, text in enumerate(title_list, 1):
        c = ws.cell(row=row, column=idx, value=text)
        c.font = FONT_HDR
        c.fill = HDR_FILL
        c.alignment = Alignment(horizontal="center" if idx > 1 else "left", vertical="center", wrap_text=True)
        c.border = BORDER_DATA
    ws.row_dimensions[row].height = 26

def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

wb = openpyxl.Workbook()
# Remove default sheet
wb.remove(wb.active)

# ==============================================================================
# SHEET 1: 01_Assumptions
# ==============================================================================
ws1 = wb.create_sheet("01_Assumptions")
ws1["A1"] = "สมมติฐานและตัวแปรหลักโครงการ: อุ่นใจ เวลเนส เนอร์สซิ่งโฮม ขอนแก่น (AunJai Wellness Residence)"
ws1["A1"].font = FONT_TITLE
ws1["A2"] = "สีน้ำเงิน = ค่าตั้งต้น (Inputs) | สีดำ = สูตรในชีต | สีเขียว = เชื่อมโยงข้ามชีต | ทุกตัวเลขระบุแหล่งอ้างอิง/เหตุผลชัดเจน"
ws1["A2"].font = FONT_NOTE

style_header(ws1, 4, 5, ["หมวด / รายการ", "ค่าตัวแปรหลัก", "หน่วย / อัตรา", "ค่าคำนวณย่อย", "ที่มาของราคา / เหตุผลสมมติฐาน"])

rows_s1 = [
    (5, "จำนวนเตียงห้องเดี่ยว (Private Wellness Suite)", 12, 34000, "=B5*C5", "12 ห้องเดี่ยว ชั้น 1 (4) + ชั้น 2 (8); ราคา 34,000 บ./ด. (อยู่ในกรอบตลาดขอนแก่น 25,000-45,000 บ./ด.)"),
    (6, "จำนวนเตียงห้องคู่ (Twin Wellness Room - 9 ห้อง)", 18, 27000, "=B6*C6", "9 ห้องคู่ (ระยะห่างเตียง 1.20 ม.); ราคา 27,000 บ./เตียง/ด. (กลาง-บนขอนแก่น: ขอนแก่นโฮมแคร์/ฝากรัก)"),
    (7, "จำนวนเตียงพักประจำรวม & ค่าบริการเฉลี่ยถ่วงน้ำหนัก", "=SUM(B5:B6)", "=(D5+D6)/B7", "=D5+D6", "รวม 30 เตียง; ค่าบริการเฉลี่ย 29,800 บ./เตียง/ด. (คำนวณจากสัดส่วนห้องจริง)"),
    (8, "สิทธิ์บริการกลางวัน (Day-Care Wellness Club)", 6, 12000, "=B8*C8", "รองรับผู้สูงอายุไป-กลับ 08:00-17:00 น. ใช้โถงกิจกรรมและครัวร่วมกัน ลดต้นทุนคงที่ต่อหัว"),
    (10, "--- โครงสร้างทุน ภาษี และอัตราเงินเฟ้อ ---", "", "", "", ""),
    (11, "ทุนจดทะเบียนและชำระแล้ว (บริษัทจำกัด)", 5000000, "บาท", "", "กำหนดทุนชำระ <= 5 ลบ. และรายได้ <= 30 ลบ./ปี เพื่อเข้าเกณฑ์ภาษี SME ไทย 0%/15%/20% (rd.go.th)"),
    (12, "เงินสำรองลงทุนจากกลุ่มผู้ลงทุน (ไม่คิดดอกเบี้ย)", 2755000, "บาท", "", "ระดมทุนจากผู้ลงทุน 100% ไม่มีเงินกู้ธนาคาร (Zero-interest investor advance)"),
    (13, "เงินทุนรวมจากผู้ลงทุนทั้งหมด", "=SUM(B11:B12)", "บาท", "", "ตรงกับยอด Initial CAPEX + Working Capital 7,755,000 บาท"),
    (14, "อัตราดอกเบี้ยเงินกู้ (Interest Rate)", 0.0, "ต่อปี", "", "0% ตามมติระดมทุนจากผู้ลงทุน 100% (ไม่มีภาระดอกเบี้ยจ่าย)"),
    (15, "อัตราเพิ่มต้นทุนดำเนินงานประจำปี (ตั้งแต่ปีที่ 2)", 0.025, "ต่อปี", "", "ปรับเงินเฟ้อค่าจ้าง-อาหาร-สาธารณูปโภค 2.5% ต่อปี เพื่อความอนุรักษ์นิยม"),
    (16, "อัตราปรับค่าเช่าอาคาร (ปีที่ 4-5 เทียบปีที่ 1-3)", 0.05, "ทุก 3 ปี", "", "สัญญาเช่าพาณิชย์ขอนแก่นคงที่ 3 ปีแรก และปรับขึ้น 5% ในปีที่ 4-5"),
    (17, "อายุการตัดค่าเสื่อมราคา (เส้นตรง)", 5, "ปี", "", "ตัดค่าเสื่อมค่าปรับปรุงอาคาร อุปกรณ์ และ Smart Tech ภายใน 5 ปีเท่ากับรอบประเมินโครงการ"),
    (18, "อัตราเงินสมทบประกันสังคมฝ่ายนายจ้าง (SSO)", 0.05, "ฐานสูงสุด 15,000", "", "SSO 5% สูงสุด 750 บ./คน/ด. ตามกฎหมายไทย (สกิล thai-financial-projection)"),
    (20, "--- รายการเงินลงทุนเริ่มต้น (CAPEX & Working Capital) ---", "", "", "", ""),
    (21, "เงินประกันสัญญาเช่าอาคาร (3 เดือน)", "=B30*3", "บาท", 0, "มัดจำเช่า 3 เดือน (สินทรัพย์ไม่ตัดค่าเสื่อม)"),
    (22, "พื้นที่อาคารรีโนเวท (ตร.ม.) x เรทปรับปรุง UD (บ./ตร.ม.)", 820, 4500, "=B22*C22", "รีโนเวทอาคาร 2 ชั้น 820 ตร.ม. เรทกลาง 4,500 บ./ตร.ม. (ช่วงตลาด 3,000-8,000 บ./ตร.ม. - sw19.co.th) [ตัดค่าเสื่อม]"),
    (23, "เฟอร์นิเจอร์ เตียงปรับระดับ อุปกรณ์กายภาพ และครัว", 1700000, "บาท", "=B23", "เตียงผู้สูงอายุ+เฟอร์นิเจอร์ 30 ชุด + อุปกรณ์กายภาพ + ครัวโภชนาการ [ตัดค่าเสื่อม]"),
    (24, "ระบบ Smart Caregiver Tech, เซนเซอร์ และ Emergency Call", 560000, "บาท", "=B24", "เซนเซอร์ตรวจล้ม/การเคลื่อนไหว, ปุ่มฉุกเฉิน 30 จุด, แท็บเล็ต Caregiver และระบบ LINE OA [ตัดค่าเสื่อม]"),
    (25, "ค่าใบอนุญาต จดทะเบียน เปิดศูนย์ และสำรองฉุกเฉิน", 350000, "บาท", 0, "ค่าจดทะเบียน DBD, ใบอนุญาต สบส./สสจ., เปิดตัวการตลาด [ไม่ตัดค่าเสื่อม]"),
    (26, "เงินทุนหมุนเวียนสำรอง (Working Capital 3 เดือน)", 1200000, "บาท", 0, "สำรองสภาพคล่องช่วง Ramp-up [ไม่ตัดค่าเสื่อม]"),
    (28, "--- ค่าใช้จ่ายดำเนินงาน (OPEX ปีที่ 1) ---", "", "", "", ""),
    (29, "เงินเดือนและประกันสังคมบุคลากรรวม (ต่อเดือน)", "='03_OPEX_Staffing'!D12", "บาท/เดือน", "", "เชื่อมโยงจากชีต 03_OPEX_Staffing (ผู้ดำเนินการ 1 + RN 2 + Caregiver 7 + ครัว/แม่บ้าน 2 + พาร์ทไทม์ + SSO)"),
    (30, "ค่าเช่าอาคาร 2 ชั้น 820 ตร.ม. ย่านบึงแก่นนคร (ต่อเดือน)", 85000, "บาท/เดือน", "", "อ้างอิงตลาดเช่าโรงแรมเล็ก/แมนชั่น 500-1,000 ตร.ม. รอบบึงแก่นนคร (50,000-120,000 บ./ด.)"),
    (31, "ค่าสาธารณูปโภคฐาน (ไฟส่วนกลาง น้ำ เน็ต คลาวด์ LINE)", 22000, "บาท/เดือน", "", "ค่าไฟพื้นที่ส่วนกลาง ปั๊มน้ำ อินเทอร์เน็ต และค่าบริการระบบ LINE OA/Dashboard"),
    (32, "ค่าบำรุงรักษาอาคาร ลิฟต์ และระบบเซนเซอร์ (ต่อเดือน)", 15000, "บาท/เดือน", "", "ดูแลเครื่องปรับอากาศ ลิฟต์โดยสาร และบำรุงรักษาอุปกรณ์"),
    (33, "งบการตลาด Open House และสื่อสารออนไลน์ (ต่อเดือน)", 15000, "บาท/เดือน", "", "ยิงแอดเจาะกลุ่มลูกหลานในขอนแก่นและกิจกรรมแนะนำศูนย์"),
    (34, "ค่าทำบัญชี ตรวจสอบบัญชี และประกันภัย (ต่อเดือน)", 7000, "บาท/เดือน", "", "ค่าทำบัญชีรายเดือน+ผู้สอบบัญชีนิติบุคคล (ตามแนวทาง thai-business-registration) และประกันความเสี่ยง"),
    (35, "ต้นทุนผันแปรผู้พักประจำ (อาหาร 4,200 + น้ำไฟ/ของใช้ 800)", 5000, "บาท/เตียง/เดือน", "", "อาหาร 3 มื้อ+ว่างเฉพาะบุคคล และน้ำ/ไฟห้องพักแปรผันตามจำนวนผู้เข้าพัก"),
    (36, "ต้นทุนผันแปร Day-Care (อาหารกลางวัน+ของว่าง+อุปกรณ์)", 2200, "บาท/คน/เดือน", "", "อาหารกลางวัน ว่าง และวัสดุทำกิจกรรมต่อผู้ใช้ Day-Care 1 คน"),
]

for r, label, col_b, col_c, col_d, note in rows_s1:
    if label.startswith("---"):
        ws1.cell(r, 1, label).font = FONT_SUB
        for c_i in range(1, 6):
            ws1.cell(r, c_i).fill = SUB_FILL
        continue
    ws1.cell(r, 1, label).font = FONT_BOLD if r in (7, 13) else FONT_FORM
    c_b = ws1.cell(r, 2, col_b)
    c_c = ws1.cell(r, 3, col_c)
    c_d = ws1.cell(r, 4, col_d)
    c_e = ws1.cell(r, 5, note)
    c_e.font = FONT_NOTE

    for cell in (c_b, c_c, c_d):
        if isinstance(cell.value, str) and cell.value.startswith("="):
            cell.font = FONT_LINK if "!" in cell.value else FONT_FORM
        else:
            cell.font = FONT_INPUT
    if r in (5, 6, 8):
        c_b.number_format = "#,##0"
        c_c.number_format = FMT_THB
        c_d.number_format = FMT_THB
    elif r == 7:
        c_b.number_format = "#,##0"
        c_c.number_format = FMT_THB
        c_d.number_format = FMT_THB
    elif r in (11, 12, 13, 21, 23, 24, 25, 26, 29, 30, 31, 32, 33, 34, 35, 36):
        c_b.number_format = FMT_THB
        if r in (23, 24):
            c_d.number_format = FMT_THB
    elif r in (14, 15, 16, 18):
        c_b.number_format = FMT_PCT
    elif r == 22:
        c_b.number_format = "#,##0"
        c_c.number_format = FMT_THB
        c_d.number_format = FMT_THB
    for c_i in range(1, 6):
        ws1.cell(r, c_i).border = BORDER_DATA

# Occupancy block on 01_Assumptions
ws1.cell(38, 1, "--- สมมติฐานอัตราเข้าพัก 5 ปี (Base Case vs Low-Occupancy Case) ---").font = FONT_SUB
for c_i in range(1, 7):
    ws1.cell(38, c_i).fill = SUB_FILL
style_header(ws1, 39, 6, ["กรณีศึกษา / ประเภทบริการ", "ปีที่ 1", "ปีที่ 2", "ปีที่ 3", "ปีที่ 4", "ปีที่ 5"])
occ_rows = [
    (40, "Base Case: อัตราเข้าพักเตียงประจำ (%)", [0.68, 0.78, 0.83, 0.86, 0.88]),
    (41, "Base Case: อัตราใช้บริการ Day-Care (%)", [0.50, 0.67, 0.83, 0.83, 0.83]),
    (42, "Low-Occupancy Stress: อัตราเข้าพักเตียงประจำ (%)", [0.55, 0.58, 0.62, 0.65, 0.65]),
    (43, "Low-Occupancy Stress: อัตราใช้บริการ Day-Care (%)", [0.33, 0.33, 0.50, 0.50, 0.50]),
]
for r, lbl, vals in occ_rows:
    ws1.cell(r, 1, lbl).font = FONT_BOLD
    ws1.cell(r, 1).border = BORDER_DATA
    for i, v in enumerate(vals, 2):
        cell = ws1.cell(r, i, v)
        cell.font = FONT_INPUT
        cell.number_format = FMT_PCT
        cell.alignment = Alignment(horizontal="right")
        cell.border = BORDER_DATA

set_col_widths(ws1, [48, 16, 18, 16, 62, 14])

# ==============================================================================
# SHEET 2: 02_CAPEX_and_Depr
# ==============================================================================
ws2 = wb.create_sheet("02_CAPEX_and_Depr")
ws2["A1"] = "ตารางเงินลงทุนเริ่มต้น (Initial CAPEX) และตารางค่าเสื่อมราคา 5 ปี"
ws2["A1"].font = FONT_TITLE
style_header(ws2, 3, 6, ["รายการลงทุนเริ่มต้น", "มูลค่าลงทุน (บาท)", "สินทรัพย์ตัดค่าเสื่อม", "ไม่ตัดค่าเสื่อม/สำรอง", "ค่าเสื่อมต่อปี (5 ปี)", "หมายเหตุ"])

capex_items = [
    (4, "1. เงินประกันสัญญาเช่าอาคาร (3 เดือน)", "='01_Assumptions'!B21", 0, "=B4", 0, "ได้รับคืนเมื่อสิ้นสุดสัญญาเช่า"),
    (5, "2. ค่าปรับปรุงอาคาร Universal Design (820 ตร.ม.)", "='01_Assumptions'!D22", "=B5", 0, "=C5/'01_Assumptions'!$B$17", "ทางลาด, ลิฟต์/ทางเดิน 1.8 ม., ห้องน้ำกันลื่น+ราวจับ"),
    (6, "3. เฟิร์นิเจอร์ เตียงปรับระดับ อุปกรณ์กายภาพ & ครัว", "='01_Assumptions'!B23", "=B6", 0, "=C6/'01_Assumptions'!$B$17", "30 ชุดห้องพัก + ห้องอาหาร/กิจกรรม/ครัว"),
    (7, "4. ระบบ Smart Monitoring & Emergency Call ฝั่งผู้ดูแล", "='01_Assumptions'!B24", "=B7", 0, "=C7/'01_Assumptions'!$B$17", "เซนเซอร์ตรวจล้ม แท็บเล็ต Caregiver และ LINE OA"),
    (8, "5. ค่าใบอนุญาต จดทะเบียน เปิดตัว & สำรองฉุกเฉิน", "='01_Assumptions'!B25", 0, "=B8", 0, "ค่าดำเนินการตั้งต้น"),
    (9, "6. เงินทุนหมุนเวียนสำรอง (Working Capital 3 เดือน)", "='01_Assumptions'!B26", 0, "=B9", 0, "สภาพคล่องสำรองช่วงเปิดศูนย์"),
]
for r, name, val, dep_a, non_dep, dep_yr, note in capex_items:
    ws2.cell(r, 1, name).font = FONT_FORM
    c2 = ws2.cell(r, 2, val); c2.font = FONT_LINK; c2.number_format = FMT_THB
    c3 = ws2.cell(r, 3, dep_a); c3.font = FONT_FORM if isinstance(dep_a, str) else FONT_INPUT; c3.number_format = FMT_THB
    c4 = ws2.cell(r, 4, non_dep); c4.font = FONT_FORM if isinstance(non_dep, str) else FONT_INPUT; c4.number_format = FMT_THB
    c5 = ws2.cell(r, 5, dep_yr); c5.font = FONT_FORM if isinstance(dep_yr, str) else FONT_INPUT; c5.number_format = FMT_THB
    ws2.cell(r, 6, note).font = FONT_NOTE
    for ci in range(1, 7): ws2.cell(r, ci).border = BORDER_DATA

ws2.cell(10, 1, "รวมเงินลงทุนเริ่มต้นทั้งหมด (Total Initial CAPEX)").font = FONT_BOLD
for ci, col_l in [(2, "B"), (3, "C"), (4, "D"), (5, "E")]:
    c = ws2.cell(10, ci, f"=SUM({col_l}4:{col_l}9)")
    c.font = FONT_BOLD; c.number_format = FMT_THB; c.fill = TOTAL_FILL; c.border = BORDER_TOTAL
ws2.cell(10, 1).fill = TOTAL_FILL; ws2.cell(10, 1).border = BORDER_TOTAL
ws2.cell(10, 6, "สอดคล้องทุนผู้ลงทุน 100% = 7,755,000 บาท").font = FONT_NOTE; ws2.cell(10, 6).fill = TOTAL_FILL; ws2.cell(10, 6).border = BORDER_TOTAL

# Annual depreciation schedule
ws2.cell(12, 1, "ตารางค่าเสื่อมราคารายปี (บาท/ปี)").font = FONT_SUB
style_header(ws2, 13, 6, ["รายการ", "ปีที่ 1", "ปีที่ 2", "ปีที่ 3", "ปีที่ 4", "ปีที่ 5"])
ws2.cell(14, 1, "ค่าเสื่อมราคาประจำปี (เส้นตรง 5 ปี)").font = FONT_BOLD; ws2.cell(14, 1).border = BORDER_DATA
for ci in range(2, 7):
    c = ws2.cell(14, ci, "=$E$10")
    c.font = FONT_FORM; c.number_format = FMT_THB; c.border = BORDER_DATA
set_col_widths(ws2, [46, 18, 18, 18, 18, 38])

# ==============================================================================
# SHEET 3: 03_OPEX_Staffing
# ==============================================================================
ws3 = wb.create_sheet("03_OPEX_Staffing")
ws3["A1"] = "โครงสร้างบุคลากร (มาตรฐานกฎกระทรวงฯ พ.ศ. 2563) และค่าใช้จ่ายดำเนินงาน (OPEX)"
ws3["A1"].font = FONT_TITLE
style_header(ws3, 3, 6, ["ตำแหน่งบุคลากร", "จำนวน (คน)", "อัตราต่อคน/เดือน", "รวม/เดือน (บาท)", "รวม/ปี (บาท)", "บทบาทและมาตรฐานกฎหมาย"])

staff_rows = [
    (4, "ผู้ดำเนินการสถานดูแลผู้สูงอายุ (Licensed Manager)", 1, 36000, "ได้รับใบอนุญาตประจำตลอดเวลาทำการ (กฎกระทรวงฯ 2563)"),
    (5, "พยาบาลวิชาชีพ (Registered Nurse - 2 กะ/ดูแลยา)", 2, 25000, "ฐานเงินเดือนพยาบาลขอนแก่น 18,000-35,000 บ. (careerjet.co.th, kku.ac.th)"),
    (6, "ผู้ดูแลผู้สูงอายุ (Caregiver ขึ้นทะเบียน - 3 กะหมุนเวียน)", 7, 15500, "อัตราส่วน <= 1:5 (เฉลี่ย 10,000-22,000 บ. ขอนแก่น - thaihelper/carematepro)"),
    (7, "แม่ครัวโภชนาการ & พนักงานทำความสะอาด", 2, 13000, "ปรุงอาหารสุขภาพ 3 มื้อและดูแลความสะอาดเขต UD"),
    (8, "นักกายภาพบำบัด & นักโภชนาการ (Part-time สัญญาบริการ)", 1, 28000, "นำคลาสเคลื่อนไหว 3-4 วัน/สัปดาห์ และออกแบบเมนูรายโรค"),
]
for r, pos, cnt, rate, note in staff_rows:
    ws3.cell(r, 1, pos).font = FONT_FORM
    c2 = ws3.cell(r, 2, cnt); c2.font = FONT_INPUT; c2.alignment = Alignment(horizontal="center")
    c3 = ws3.cell(r, 3, rate); c3.font = FONT_INPUT; c3.number_format = FMT_THB
    c4 = ws3.cell(r, 4, f"=B{r}*C{r}"); c4.font = FONT_FORM; c4.number_format = FMT_THB
    c5 = ws3.cell(r, 5, f"=D{r}*12"); c5.font = FONT_FORM; c5.number_format = FMT_THB
    ws3.cell(r, 6, note).font = FONT_NOTE
    for ci in range(1, 7): ws3.cell(r, ci).border = BORDER_DATA

# Full-time headcount SSO row
ws3.cell(9, 1, "เงินสมทบประกันสังคมฝ่ายนายจ้าง (พนักงานประจำ 12 คน x 750 บ.)").font = FONT_FORM
ws3.cell(9, 2, "=SUM(B4:B7)").font = FONT_FORM; ws3.cell(9, 2).alignment = Alignment(horizontal="center")
ws3.cell(9, 3, "=MIN(15000,15000)*'01_Assumptions'!B18").font = FONT_LINK; ws3.cell(9, 3).number_format = FMT_THB
ws3.cell(9, 4, "=B9*C9").font = FONT_FORM; ws3.cell(9, 4).number_format = FMT_THB
ws3.cell(9, 5, "=D9*12").font = FONT_FORM; ws3.cell(9, 5).number_format = FMT_THB
ws3.cell(9, 6, "5% ของฐานเงินเดือนสูงสุด 15,000 บ. = 750 บ./คน/ด. (thai-financial-projection)").font = FONT_NOTE
for ci in range(1, 7): ws3.cell(9, ci).border = BORDER_DATA

ws3.cell(12, 1, "รวมค่าใช้จ่ายบุคลากรทั้งหมด (Fixed Staff Cost ปีที่ 1)").font = FONT_BOLD
ws3.cell(12, 2, "=SUM(B4:B8)").font = FONT_BOLD; ws3.cell(12, 2).alignment = Alignment(horizontal="center")
ws3.cell(12, 3, "").font = FONT_BOLD
ws3.cell(12, 4, "=SUM(D4:D9)").font = FONT_BOLD; ws3.cell(12, 4).number_format = FMT_THB
ws3.cell(12, 5, "=SUM(E4:E9)").font = FONT_BOLD; ws3.cell(12, 5).number_format = FMT_THB
ws3.cell(12, 6, "12 ประจำ + พาร์ทไทม์ 1 ทีม").font = FONT_NOTE
for ci in range(1, 7): ws3.cell(12, ci).fill = TOTAL_FILL; ws3.cell(12, ci).border = BORDER_TOTAL

# Other OPEX summary block
ws3.cell(15, 1, "สรุปค่าใช้จ่ายดำเนินงานคงที่และผันแปร (ปีที่ 1 ก่อนปรับเงินเฟ้อ)").font = FONT_SUB
style_header(ws3, 16, 5, ["หมวดค่าใช้จ่าย", "อัตรา/เดือน (ปีที่ 1)", "อัตรา/ปี (ปีที่ 1)", "ประเภทต้นทุน", "คำอธิบาย"])
other_opex = [
    (17, "ค่าเช่าอาคาร 2 ชั้น 820 ตร.ม. (บึงแก่นนคร)", "='01_Assumptions'!B30", "=B17*12", "Fixed", "คงที่ 3 ปีแรก, ปรับ +5% ปีที่ 4-5"),
    (18, "ค่าสาธารณูปโภคฐาน (ส่วนกลาง/Wi-Fi/LINE)", "='01_Assumptions'!B31", "=B18*12", "Fixed", "ปรับตามเงินเฟ้อ 2.5%/ปี ตั้งแต่ปีที่ 2"),
    (19, "ค่าบำรุงรักษาอาคาร ลิฟต์ และระบบเซนเซอร์", "='01_Assumptions'!B32", "=B19*12", "Fixed", "ปรับตามเงินเฟ้อ 2.5%/ปี ตั้งแต่ปีที่ 2"),
    (20, "งบการตลาด Open House & โฆษณา", "='01_Assumptions'!B33", "=B20*12", "Fixed", "ปรับตามเงินเฟ้อ 2.5%/ปี ตั้งแต่ปีที่ 2"),
    (21, "ค่าบัญชี สอบบัญชี และประกันภัย", "='01_Assumptions'!B34", "=B21*12", "Fixed", "ปรับตามเงินเฟ้อ 2.5%/ปี ตั้งแต่ปีที่ 2"),
    (22, "ต้นทุนผันแปรผู้พักประจำ (ต่อ 1 เตียงที่มีผู้พัก)", "='01_Assumptions'!B35", "=B22*12", "Variable/เตียง", "อาหาร 3 มื้อ+ว่าง และไฟ/น้ำในห้อง"),
    (23, "ต้นทุนผันแปร Day-Care (ต่อ 1 สิทธิ์ที่มีผู้ใช้)", "='01_Assumptions'!B36", "=B23*12", "Variable/คน", "อาหารกลางวันและอุปกรณ์กิจกรรม"),
]
for r, nm, f_m, f_y, typ, desc in other_opex:
    ws3.cell(r, 1, nm).font = FONT_FORM
    cm = ws3.cell(r, 2, f_m); cm.font = FONT_LINK; cm.number_format = FMT_THB
    cy = ws3.cell(r, 3, f_y); cy.font = FONT_FORM; cy.number_format = FMT_THB
    ws3.cell(r, 4, typ).font = FONT_FORM
    ws3.cell(r, 5, desc).font = FONT_NOTE
    for ci in range(1, 6): ws3.cell(r, ci).border = BORDER_DATA
set_col_widths(ws3, [48, 16, 18, 18, 18, 44])

# ==============================================================================
# HELPER FOR SHEET 4 & 5: Identical 5-Year Projection Engine
# ==============================================================================
def build_projection_sheet(ws, title, occ_row, dc_occ_row, subtitle):
    ws["A1"] = title
    ws["A1"].font = FONT_TITLE
    ws["A2"] = subtitle
    ws["A2"].font = FONT_NOTE

    style_header(ws, 4, 9, ["รายการงบการเงินและกระแสเงินสด", "สูตรอ้างอิงตามโจทย์", "ปีที่ 0 (ลงทุน)", "ปีที่ 1", "ปีที่ 2", "ปีที่ 3", "ปีที่ 4", "ปีที่ 5", "รวม / เฉลี่ย 5 ปี"])

    yr_cols = ["D", "E", "F", "G", "H"]
    # Row 5: Res Occ
    ws.cell(5, 1, "อัตราเข้าพักเตียงประจำเฉลี่ย (%)").font = FONT_BOLD
    ws.cell(5, 2, "จาก 01_Assumptions").font = FONT_NOTE
    ws.cell(5, 3, "-").alignment = Alignment(horizontal="center")
    for idx, col_l in enumerate(yr_cols):
        ass_col = get_column_letter(idx + 2)
        c = ws.cell(5, idx + 4, f"='01_Assumptions'!{ass_col}{occ_row}")
        c.font = FONT_LINK; c.number_format = FMT_PCT
    c_avg = ws.cell(5, 9, "=AVERAGE(D5:H5)"); c_avg.font = FONT_BOLD; c_avg.number_format = FMT_PCT

    # Row 6: Occupied Beds
    ws.cell(6, 1, "จำนวนเตียงที่มีผู้เข้าพักเฉลี่ย (เตียง)").font = FONT_FORM
    ws.cell(6, 2, "30 เตียง x Occupancy").font = FONT_NOTE
    ws.cell(6, 3, "-").alignment = Alignment(horizontal="center")
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(6, idx + 4, f"='01_Assumptions'!$B$7*{col_l}5")
        c.font = FONT_FORM; c.number_format = FMT_DEC
    c_avg6 = ws.cell(6, 9, "=AVERAGE(D6:H6)"); c_avg6.font = FONT_FORM; c_avg6.number_format = FMT_DEC

    # Row 7: DC Occ
    ws.cell(7, 1, "อัตราใช้บริการ Day-Care (%) [ฐาน 6 สิทธิ์]").font = FONT_FORM
    ws.cell(7, 2, "จาก 01_Assumptions").font = FONT_NOTE
    ws.cell(7, 3, "-").alignment = Alignment(horizontal="center")
    for idx, col_l in enumerate(yr_cols):
        ass_col = get_column_letter(idx + 2)
        c = ws.cell(7, idx + 4, f"='01_Assumptions'!{ass_col}{dc_occ_row}")
        c.font = FONT_LINK; c.number_format = FMT_PCT
    c_avg7 = ws.cell(7, 9, "=AVERAGE(D7:H7)"); c_avg7.font = FONT_FORM; c_avg7.number_format = FMT_PCT

    # Row 8: Residential Revenue (EXACT prompt formula)
    ws.cell(8, 1, "รายได้ค่าบริการดูแลพักประจำ (30 เตียง)").font = FONT_FORM
    ws.cell(8, 2, "เตียง x Occ x ค่าบริการ x 12").font = FONT_NOTE
    ws.cell(8, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(8, idx + 4, f"='01_Assumptions'!$B$7*{col_l}5*'01_Assumptions'!$C$7*12")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(8, 9, "=SUM(D8:H8)").font = FONT_FORM; ws.cell(8, 9).number_format = FMT_THB

    # Row 9: Day-Care Revenue
    ws.cell(9, 1, "รายได้เสริม Day-Care Wellness Club").font = FONT_FORM
    ws.cell(9, 2, "6 สิทธิ์ x DC Occ x 12,000 x 12").font = FONT_NOTE
    ws.cell(9, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(9, idx + 4, f"='01_Assumptions'!$B$8*{col_l}7*'01_Assumptions'!$C$8*12")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(9, 9, "=SUM(D9:H9)").font = FONT_FORM; ws.cell(9, 9).number_format = FMT_THB

    # Row 10: Total Revenue
    ws.cell(10, 1, "รายได้รวมทั้งหมด (Total Revenue)").font = FONT_BOLD
    ws.cell(10, 2, "พักประจำ + Day-Care").font = FONT_NOTE
    ws.cell(10, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(10, idx + 4, f"=SUM({col_l}8:{col_l}9)")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(10, 9, "=SUM(D10:H10)").font = FONT_BOLD; ws.cell(10, 9).number_format = FMT_THB

    # Row 11-14: Cash OPEX
    ws.cell(11, 1, "ค่าจ้างบุคลากรและประกันสังคม (เงินสด)").font = FONT_FORM
    ws.cell(11, 2, "ปรับเพิ่ม 2.5%/ปี ตั้งแต่ปี 2").font = FONT_NOTE
    ws.cell(11, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        yr = idx + 1
        c = ws.cell(11, idx + 4, f"='01_Assumptions'!$B$29*12*((1+'01_Assumptions'!$B$15)^({yr}-1))")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(11, 9, "=SUM(D11:H11)").font = FONT_FORM; ws.cell(11, 9).number_format = FMT_THB

    ws.cell(12, 1, "ค่าเช่าอาคาร (เงินสด)").font = FONT_FORM
    ws.cell(12, 2, "คงที่ปี 1-3, +5% ปี 4-5").font = FONT_NOTE
    ws.cell(12, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        yr = idx + 1
        c = ws.cell(12, idx + 4, f"='01_Assumptions'!$B$30*12*IF({yr}<=3,1,1+'01_Assumptions'!$B$16)")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(12, 9, "=SUM(D12:H12)").font = FONT_FORM; ws.cell(12, 9).number_format = FMT_THB

    ws.cell(13, 1, "ค่าสาธารณูปโภคฐาน บำรุงรักษา การตลาด บัญชี").font = FONT_FORM
    ws.cell(13, 2, "ปรับเพิ่ม 2.5%/ปี ตั้งแต่ปี 2").font = FONT_NOTE
    ws.cell(13, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        yr = idx + 1
        c = ws.cell(13, idx + 4, f"=SUM('01_Assumptions'!$B$31:$B$34)*12*((1+'01_Assumptions'!$B$15)^({yr}-1))")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(13, 9, "=SUM(D13:H13)").font = FONT_FORM; ws.cell(13, 9).number_format = FMT_THB

    ws.cell(14, 1, "ต้นทุนผันแปร (อาหาร+น้ำไฟห้อง+ของใช้)").font = FONT_FORM
    ws.cell(14, 2, "ตามผู้เข้าพักจริง + เงินเฟ้อ").font = FONT_NOTE
    ws.cell(14, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        yr = idx + 1
        c = ws.cell(14, idx + 4, f"=('01_Assumptions'!$B$7*{col_l}5*'01_Assumptions'!$B$35 + '01_Assumptions'!$B$8*{col_l}7*'01_Assumptions'!$B$36)*12*((1+'01_Assumptions'!$B$15)^({yr}-1))")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(14, 9, "=SUM(D14:H14)").font = FONT_FORM; ws.cell(14, 9).number_format = FMT_THB

    # Row 15: Total Cash OPEX
    ws.cell(15, 1, "รวมค่าใช้จ่ายดำเนินงานที่เป็นเงินสด (Cash OPEX)").font = FONT_BOLD
    ws.cell(15, 2, "รวมบรรทัด 11-14").font = FONT_NOTE
    ws.cell(15, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(15, idx + 4, f"=SUM({col_l}11:{col_l}14)")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(15, 9, "=SUM(D15:H15)").font = FONT_BOLD; ws.cell(15, 9).number_format = FMT_THB

    # Row 16: Operating Cash Result (EBITDA)
    ws.cell(16, 1, "ผลดำเนินงานเงินสด (Operating Result / EBITDA)").font = FONT_BOLD
    ws.cell(16, 2, "รายได้รวม - Cash OPEX").font = FONT_NOTE
    ws.cell(16, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(16, idx + 4, f"={col_l}10-{col_l}15")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(16, 9, "=SUM(D16:H16)").font = FONT_BOLD; ws.cell(16, 9).number_format = FMT_THB

    # Row 17: Depreciation
    ws.cell(17, 1, "ค่าเสื่อมราคา (Depreciation เส้นตรง 5 ปี)").font = FONT_FORM
    ws.cell(17, 2, "จาก 02_CAPEX_and_Depr").font = FONT_NOTE
    ws.cell(17, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        depr_col = get_column_letter(idx + 2)
        c = ws.cell(17, idx + 4, f"='02_CAPEX_and_Depr'!{depr_col}14")
        c.font = FONT_LINK; c.number_format = FMT_THB
    ws.cell(17, 9, "=SUM(D17:H17)").font = FONT_FORM; ws.cell(17, 9).number_format = FMT_THB

    # Row 18: Interest Expense
    ws.cell(18, 1, "ดอกเบี้ยจ่าย (Interest Expense — ทุนผู้ลงทุน 100%)").font = FONT_FORM
    ws.cell(18, 2, "0% ไม่มีหนี้เงินกู้").font = FONT_NOTE
    ws.cell(18, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(18, idx + 4, f"='01_Assumptions'!$B$14*0")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(18, 9, "=SUM(D18:H18)").font = FONT_FORM; ws.cell(18, 9).number_format = FMT_THB

    # Row 19: EBT
    ws.cell(19, 1, "กำไรก่อนภาษี (EBT)").font = FONT_BOLD
    ws.cell(19, 2, "EBITDA - ค่าเสื่อม - ดอกเบี้ย").font = FONT_NOTE
    ws.cell(19, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(19, idx + 4, f"={col_l}16-{col_l}17-{col_l}18")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(19, 9, "=SUM(D19:H19)").font = FONT_BOLD; ws.cell(19, 9).number_format = FMT_THB

    # Row 20: SME Tax
    ws.cell(20, 1, "ภาษีเงินได้นิติบุคคล (SME ขั้นบันได 0% / 15% / 20%)").font = FONT_FORM
    ws.cell(20, 2, "ทุน<=5M & รายได้<=30M").font = FONT_NOTE
    ws.cell(20, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(20, idx + 4, f"=IF({col_l}19<=0,0,IF(AND('01_Assumptions'!$B$11<=5000000,{col_l}10<=30000000),MAX(0,MIN({col_l}19,3000000)-300000)*0.15+MAX(0,{col_l}19-3000000)*0.20,{col_l}19*0.20))")
        c.font = FONT_FORM; c.number_format = FMT_THB
    ws.cell(20, 9, "=SUM(D20:H20)").font = FONT_FORM; ws.cell(20, 9).number_format = FMT_THB

    # Row 21: Net Profit
    ws.cell(21, 1, "กำไรสุทธิ (Net Profit)").font = FONT_BOLD
    ws.cell(21, 2, "EBT - ภาษี SME").font = FONT_NOTE
    ws.cell(21, 3, 0).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(21, idx + 4, f"={col_l}19-{col_l}20")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(21, 9, "=SUM(D21:H21)").font = FONT_BOLD; ws.cell(21, 9).number_format = FMT_THB

    # Row 22: Net Cash Flow
    ws.cell(22, 1, "กระแสเงินสดรับสุทธิประจำปี (Net Cash Flow)").font = FONT_BOLD
    ws.cell(22, 2, "ปี 0=-CAPEX; ปี 1-5=NP+Depr").font = FONT_NOTE
    c_ncf0 = ws.cell(22, 3, "=-'02_CAPEX_and_Depr'!B10")
    c_ncf0.font = FONT_LINK; c_ncf0.number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        c = ws.cell(22, idx + 4, f"={col_l}21+{col_l}17")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(22, 9, "=SUM(D22:H22)").font = FONT_BOLD; ws.cell(22, 9).number_format = FMT_THB

    # Row 23: Cumulative Net Cash Flow
    ws.cell(23, 1, "กระแสเงินสดสุทธิสะสม (Cumulative Net Cash Flow)").font = FONT_BOLD
    ws.cell(23, 2, "สะสมตั้งแต่ปีที่ 0").font = FONT_NOTE
    ws.cell(23, 3, "=C22").font = FONT_BOLD; ws.cell(23, 3).number_format = FMT_THB
    for idx, col_l in enumerate(yr_cols):
        prev_col = "C" if idx == 0 else yr_cols[idx - 1]
        c = ws.cell(23, idx + 4, f"={prev_col}23+{col_l}22")
        c.font = FONT_BOLD; c.number_format = FMT_THB
    ws.cell(23, 9, "=H23").font = FONT_BOLD; ws.cell(23, 9).number_format = FMT_THB

    # Row 24: Payback helper
    ws.cell(24, 1, "ตัวช่วยคำนวณปีคืนทุน (Payback Fractional Year)").font = FONT_NOTE
    ws.cell(24, 2, "คืนทุนปีที่สะสม >= 0").font = FONT_NOTE
    ws.cell(24, 3, 0).number_format = FMT_DEC
    for idx, col_l in enumerate(yr_cols):
        yr = idx + 1
        prev_col = "C" if idx == 0 else yr_cols[idx - 1]
        c = ws.cell(24, idx + 4, f"=IF(AND({prev_col}23<0,{col_l}23>=0),({yr}-1)+(-{prev_col}23/{col_l}22),0)")
        c.font = FONT_NOTE; c.number_format = FMT_DEC
    ws.cell(24, 9, "=SUM(D24:H24)").font = FONT_NOTE; ws.cell(24, 9).number_format = FMT_DEC

    # Borders & highlights on rows 5-24
    for r in range(5, 25):
        for ci in range(1, 10):
            cell = ws.cell(r, ci)
            cell.border = BORDER_TOTAL if r in (10, 15, 16, 21, 23) else BORDER_DATA
            if r in (10, 16, 21, 23):
                cell.fill = TOTAL_FILL

    # KPI Summary Box (Rows 27-32)
    ws.cell(26, 1, "สรุปตัวชี้วัดความคุ้มค่าการลงทุน (ROI & Payback Period ตามสูตรโจทย์)").font = FONT_SUB
    kpis = [
        (27, "เงินลงทุนเริ่มต้นทั้งหมด (Initial CAPEX)", "='02_CAPEX_and_Depr'!B10", FMT_THB, "มัดจำ + รีโนเวท + อุปกรณ์ + Smart Tech + ตั้งศูนย์ + เงินทุนหมุนเวียน"),
        (28, "กำไรสุทธิเฉลี่ยต่อปี (ช่วงประมาณการ 5 ปี)", "=AVERAGE(D21:H21)", FMT_THB, "=AVERAGE(D21:H21)"),
        (29, "ผลตอบแทนการลงทุนเฉลี่ยต่อปี (ROI %)", "=D28/D27", FMT_PCT2, "= (กำไรสุทธิเฉลี่ยต่อปี ÷ เงินลงทุนเริ่มต้น) x 100"),
        (30, "ระยะคืนทุน (Payback Period — ปี)", "=IF(MAX(D23:H23)<0,\"ไม่คืนทุนภายใน 5 ปี\",SUM(D24:H24))", FMT_DEC, "ชดเชย CAPEX ครบจากกระแสเงินสดสุทธิสะสม (ประเมิน 5 ปี)"),
        (31, "ยอดเงินลงทุนที่ยังขาด ณ สิ้นปีที่ 5 (Shortfall)", "=IF(H23<0,-H23,0)", FMT_THB, "กรณีคืนทุนครบภายใน 5 ปี ยอดขาด = 0 บาท"),
        (32, "เงินสดสุทธิสะสมคงเหลือ ณ สิ้นปีที่ 5", "=H23", FMT_THB, "กระแสเงินสดสะสมสุทธิหลังหัก CAPEX แล้ว"),
    ]
    for r, lbl, form, fmt, desc in kpis:
        ws.cell(r, 1, lbl).font = FONT_BOLD
        ws.cell(r, 1).border = BORDER_DATA; ws.cell(r, 1).fill = ACCENT_FILL if r in (29, 30, 31) else ZEBRA_FILL
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        c_val = ws.cell(r, 4, form)
        c_val.font = FONT_BOLD; c_val.number_format = fmt; c_val.border = BORDER_DATA
        c_val.fill = ACCENT_FILL if r in (29, 30, 31) else ZEBRA_FILL
        c_desc = ws.cell(r, 5, desc)
        c_desc.font = FONT_NOTE; c_desc.border = BORDER_DATA
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=9)

    set_col_widths(ws, [42, 26, 15, 15, 15, 15, 15, 15, 18])

ws4 = wb.create_sheet("04_Base_Case_5Yr")
build_projection_sheet(
    ws4,
    "ประมาณการทางการเงิน 5 ปี — กรณีฐาน (Base Case: 68% → 88%, เฉลี่ย 80.6%)",
    40, 41,
    "ใช้หลักคำนวณและสูตรเดียวกับกรณีอัตราเข้าพักต่ำ 100% | สมมติฐานทุนผู้ลงทุน 100% (ดอกเบี้ย 0%) + ค่าเสื่อมเส้นตรง 5 ปี + ภาษี SME ไทย"
)

ws5 = wb.create_sheet("05_Low_Occupancy_Case")
build_projection_sheet(
    ws5,
    "ประมาณการทางการเงิน 5 ปี — กรณีอัตราเข้าพักต่ำกว่าคาด (Low-Occupancy: 55% → 65%, เฉลี่ย 61.0%)",
    42, 43,
    "ทดสอบความเครียด (Stress Test) เมื่ออัตราเข้าพักชะลอตัวที่ 55-65% เพื่อเปรียบเทียบผลต่อ EBITDA, กำไรสุทธิ, ROI และยอดขาดคืนทุน"
)

# ==============================================================================
# SHEET 6: 06_Prompt_Formula_Demo
# ==============================================================================
ws6 = wb.create_sheet("06_Prompt_Formula_Demo")
ws6["A1"] = "ตารางทวนสูตรตัวอย่างสาธิตจากโจทย์ (Prompt Formula Demonstration — แยกจากงบโครงการจริง)"
ws6["A1"].font = FONT_TITLE
ws6["A2"] = "ใช้สาธิตความถูกต้องของสูตรตามตัวอย่างโจทย์: 30 เตียง x 25,000 บาท/เดือน เทียบอัตราเข้าพัก 80% กับ 65%"
ws6["A2"].font = FONT_NOTE

style_header(ws6, 4, 4, ["ตัวแปร / รายการสาธิต", "กรณีสาธิต 80%", "กรณีสาธิต 65%", "ผลต่าง (65% vs 80%)"])
demo_rows = [
    (5, "จำนวนเตียง (เตียง)", 30, 30, "=C5-B5", "#,##0"),
    (6, "อัตราเข้าพักเฉลี่ย (%)", 0.80, 0.65, "=C6-B6", FMT_PCT),
    (7, "ค่าบริการต่อเตียงต่อเดือน (บาท)", 25000, 25000, "=C7-B7", FMT_THB),
    (8, "รายได้ค่าดูแลต่อเดือน (บาท/เดือน)", "=B5*B6*B7", "=C5*C6*C7", "=C8-B8", FMT_THB),
    (9, "รายได้ค่าดูแลต่อปี (= เตียง x Occ x ค่าบริการ x 12)", "=B5*B6*B7*12", "=C5*C6*C7*12", "=C9-B9", FMT_THB),
    (10, "สัดส่วนรายได้ที่ลดลง (%)", 0, "=(C9-B9)/B9", "=C10", FMT_PCT2),
]
for r, lbl, b_v, c_v, d_v, fmt in demo_rows:
    ws6.cell(r, 1, lbl).font = FONT_BOLD if r == 9 else FONT_FORM; ws6.cell(r, 1).border = BORDER_DATA
    for ci, val in [(2, b_v), (3, c_v), (4, d_v)]:
        cell = ws6.cell(r, ci, val)
        cell.font = FONT_BOLD if r == 9 else (FONT_FORM if isinstance(val, str) and val.startswith("=") else FONT_INPUT)
        cell.number_format = fmt
        cell.border = BORDER_DATA
        if r == 9: cell.fill = TOTAL_FILL

# Extend Sheet 6: Compare Prompt Demo Revenues (80% vs 65% @ 25,000) directly against Year-1 Project Costs -> ROI & Payback
ws6["A12"] = "เปรียบเทียบรายได้สาธิต (25,000 บ./เตียง) กับโครงสร้างต้นทุนโครงการปีที่ 1 เพื่อดูผลต่อ ROI และระยะคืนทุน"
ws6["A12"].font = FONT_BOLD
ws6.merge_cells("A12:D12")
ws6["A12"].fill = PatternFill("solid", fgColor="EFECE6")
for ci in range(1, 5): ws6.cell(12, ci).border = BORDER_DATA

demo_cost_rows = [
    (13, "ค่าใช้จ่ายดำเนินงานเงินสดปีที่ 1 (Fixed 4.818M + ผันแปรตามเตียงพัก)",
         "='03_OPEX_Staffing'!$E$12+SUM('03_OPEX_Staffing'!$C$17:$C$21)+B5*B6*'01_Assumptions'!$B$35*12",
         "='03_OPEX_Staffing'!$E$12+SUM('03_OPEX_Staffing'!$C$17:$C$21)+C5*C6*'01_Assumptions'!$B$35*12",
         "=C13-B13", FMT_THB),
    (14, "กระแสเงินสดจากการดำเนินงาน (EBITDA = รายได้ - Cash OPEX)",
         "=B9-B13", "=C9-C13", "=C14-B14", FMT_THB),
    (15, "ค่าเสื่อมราคาประจำปี (เส้นตรง 5 ปี จาก 02_CAPEX_and_Depr)",
         "='02_CAPEX_and_Depr'!$E$10", "='02_CAPEX_and_Depr'!$E$10", "=C15-B15", FMT_THB),
    (16, "กำไรก่อนภาษี (EBT = EBITDA - ค่าเสื่อม - ดอกเบี้ย 0%)",
         "=B14-B15", "=C14-C15", "=C16-B16", FMT_THB),
    (17, "ภาษีเงินได้นิติบุคคล SME (0% / 15% / 20%)",
         "=IF(B16<=0,0,MAX(0,MIN(B16,3000000)-300000)*0.15+MAX(0,B16-3000000)*0.2)",
         "=IF(C16<=0,0,MAX(0,MIN(C16,3000000)-300000)*0.15+MAX(0,C16-3000000)*0.2)",
         "=C17-B17", FMT_THB),
    (18, "กำไรสุทธิต่อปี (Net Profit)",
         "=B16-B17", "=C16-C17", "=C18-B18", FMT_THB),
    (19, "ROI เฉลี่ยต่อปี (= กำไรสุทธิ ÷ เงินลงทุนเริ่มต้น 7.755M)",
         "=B18/'02_CAPEX_and_Depr'!$B$10", "=C18/'02_CAPEX_and_Depr'!$B$10", "=C19-B19", FMT_PCT2),
    (20, "กระแสเงินสดรับสุทธิต่อปี (= กำไรสุทธิ + ค่าเสื่อม)",
         "=B18+B15", "=C18+C15", "=C20-B20", FMT_THB),
    (21, "ระยะคืนทุนโดยประมาณ (= CAPEX ÷ เงินสดรับสุทธิ/ปี)",
         "=IF(B20<=0,\"ไม่คืนทุน (เงินสดติดลบ)\",'02_CAPEX_and_Depr'!$B$10/B20)",
         "=IF(C20<=0,\"ไม่คืนทุน (เงินสดติดลบ)\",'02_CAPEX_and_Depr'!$B$10/C20)",
         "=IF(OR(B20<=0,C20<=0),\"กรณี 65% เงินสดติดลบ\",C21-B21)", FMT_DEC),
]
for r, lbl, b_v, c_v, d_v, fmt in demo_cost_rows:
    is_hi = r in (14, 18, 19, 21)
    ws6.cell(r, 1, lbl).font = FONT_BOLD if is_hi else FONT_FORM; ws6.cell(r, 1).border = BORDER_DATA
    for ci, val in [(2, b_v), (3, c_v), (4, d_v)]:
        cell = ws6.cell(r, ci, val)
        cell.font = FONT_BOLD if is_hi else (FONT_LINK if "!" in val else FONT_FORM)
        cell.number_format = fmt
        cell.border = BORDER_DATA
        if r in (19, 21): cell.fill = TOTAL_FILL

ws6["A23"] = "ข้อสรุปเชิงกลยุทธ์จากตารางสาธิต: หากคิดราคาเพียง 25,000 บ./เตียง แม้เข้าพัก 80% ต้องใช้เวลาคืนทุนถึง 8.23 ปี (ROI -3.20%) และหากตกเหลือ 65% เงินสดจะติดลบ -138,000 บ./ปี โครงการจึงวางตำแหน่ง Mid-Upper เฉลี่ย 29,800 บ./เตียง + Day-Care 6 สิทธิ์ ทำให้ Base Case ได้ ROI 15.97% คืนทุนใน 3.41 ปี"
ws6["A23"].font = FONT_NOTE
ws6.merge_cells("A23:D24")
ws6["A23"].alignment = Alignment(wrap_text=True, vertical="center")
set_col_widths(ws6, [54, 22, 24, 24])

# ==============================================================================
# SHEET 7: 07_Sensitivity_Optimization
# ==============================================================================
ws7 = wb.create_sheet("07_Sensitivity_Optimization")
ws7["A1"] = "การวิเคราะห์ความไว (2-Way Sensitivity) & จุดคุ้มทุน (Break-Even Analysis)"
ws7["A1"].font = FONT_TITLE
ws7["A2"] = "จำลองผลดำเนินงานปีที่ 3 (Stabilized Year) ณ อัตราเข้าพัก 55%-90% และค่าบริการเฉลี่ย 25,000-35,000 บ./เตียง/ด. (คง Day-Care ปี 3 และ OPEX ปี 3 ตามฐาน)"
ws7["A2"].font = FONT_NOTE

style_header(ws7, 4, 6, ["อัตราเข้าพัก \\ ค่าบริการเฉลี่ย/เตียง/ด.", 25000, 27500, 29800, 32000, 35000])
for ci in range(2, 7):
    ws7.cell(4, ci).number_format = FMT_THB

occ_levels = [0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.83, 0.85, 0.90]
for idx, occ in enumerate(occ_levels):
    r = 5 + idx
    c_occ = ws7.cell(r, 1, occ)
    c_occ.font = FONT_BOLD; c_occ.number_format = FMT_PCT; c_occ.border = BORDER_DATA; c_occ.fill = ZEBRA_FILL
    for ci in range(2, 7):
        col_l = get_column_letter(ci)
        # Revenue = 30 * occ * fee * 12 + Y3 DC rev ('04_Base_Case_5Yr'!F9)
        # Cash OPEX = Y3 Fixed Staff + Rent + Other ('04_Base_Case_5Yr'!F11+F12+F13) + Variable (30*occ*5000*12*(1.025^2) + Y3 DC var)
        # Simplified transparent formula referencing Y3 fixed + variable scaled to occ:
        f_rev = f"('01_Assumptions'!$B$7*$A{r}*{col_l}$4*12 + '04_Base_Case_5Yr'!$F$9)"
        f_opex = f"(SUM('04_Base_Case_5Yr'!$F$11:$F$13) + ('01_Assumptions'!$B$7*$A{r}*'01_Assumptions'!$B$35 + '01_Assumptions'!$B$8*'04_Base_Case_5Yr'!$F$7*'01_Assumptions'!$B$36)*12*((1+'01_Assumptions'!$B$15)^2))"
        f_ebt = f"({f_rev} - {f_opex} - '04_Base_Case_5Yr'!$F$17)"
        f_np = f"=IF({f_ebt}<=0, {f_ebt}, {f_ebt} - (MAX(0,MIN({f_ebt},3000000)-300000)*0.15 + MAX(0,{f_ebt}-3000000)*0.20))"
        cell = ws7.cell(r, ci, f_np)
        cell.font = FONT_FORM; cell.number_format = FMT_THB; cell.border = BORDER_DATA
        if abs(occ - 0.83) < 0.001 and ci == 4:
            cell.fill = ACCENT_FILL; cell.font = FONT_BOLD

# Break-even summary box
ws7.cell(16, 1, "จุดคุ้มทุนโดยประมาณ (ณ ปีที่ 3 ค่าบริการเฉลี่ย 29,800 บ./ด.)").font = FONT_SUB
ws7.cell(17, 1, "จุดคุ้มทุนเงินสด (EBITDA = 0) — อัตราเข้าพักขั้นต่ำ").font = FONT_BOLD; ws7.cell(17, 1).border = BORDER_DATA
ws7.cell(17, 2, "=(SUM('04_Base_Case_5Yr'!F11:F13) + '01_Assumptions'!B8*'04_Base_Case_5Yr'!F7*'01_Assumptions'!B36*12*((1+'01_Assumptions'!B15)^2) - '04_Base_Case_5Yr'!F9) / ('01_Assumptions'!B7*('01_Assumptions'!C7 - '01_Assumptions'!B35*((1+'01_Assumptions'!B15)^2))*12)").font = FONT_FORM
ws7.cell(17, 2).number_format = FMT_PCT2; ws7.cell(17, 2).border = BORDER_DATA

ws7.cell(18, 1, "จุดคุ้มทุนกำไรสุทธิ (EBT = 0 รวมค่าเสื่อม) — อัตราเข้าพักขั้นต่ำ").font = FONT_BOLD; ws7.cell(18, 1).border = BORDER_DATA
ws7.cell(18, 2, "=(SUM('04_Base_Case_5Yr'!F11:F13) + '04_Base_Case_5Yr'!F17 + '01_Assumptions'!B8*'04_Base_Case_5Yr'!F7*'01_Assumptions'!B36*12*((1+'01_Assumptions'!B15)^2) - '04_Base_Case_5Yr'!F9) / ('01_Assumptions'!B7*('01_Assumptions'!C7 - '01_Assumptions'!B35*((1+'01_Assumptions'!B15)^2))*12)").font = FONT_FORM
ws7.cell(18, 2).number_format = FMT_PCT2; ws7.cell(18, 2).border = BORDER_DATA

set_col_widths(ws7, [38, 18, 18, 18, 18, 18])

wb.save(OUT_PATH)
print("Saved Excel workbook successfully:", OUT_PATH)
