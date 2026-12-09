# คู่มือนำขึ้น GitHub Pages และเปิดสแกน QR ดูอาคาร 3 มิติบนมือถือ

โฟลเดอร์นี้เตรียม Git Repository, GitHub Actions Workflow (`.github/workflows/pages.yml`), `.nojekyll`, `.gitignore`, หน้าทางเข้ามือถือ (`index.html` → `aunjai_mobile_3d.html`) และสคริปต์ช่วย Push ไว้ครบแล้ว

---

## ลิงก์ใช้งานจริงของโครงการ (`nonHine/aunjai-wellness-3d`)

- **GitHub Repository:** `https://github.com/nonHine/aunjai-wellness-3d`
- **หน้ามือถือ 3 มิติ (สำหรับ QR · ผูกเป็นค่าเริ่มต้นบนสไลด์หน้า 11 แล้ว):** `https://nonhine.github.io/aunjai-wellness-3d/aunjai_mobile_3d.html`
- **หน้ามือถือ 3 มิติ โหมดไฟกลางคืน:** `https://nonhine.github.io/aunjai-wellness-3d/aunjai_mobile_3d.html?mood=night`
- **หน้าสไลด์นำเสนอ 15 หน้า (เดสก์ท็อป):** `https://nonhine.github.io/aunjai-wellness-3d/aunjai_presentation.html`

---

## วิธีที่ 1: อัปเดตโค้ดขึ้น GitHub Pages (ทุกคนสแกนได้ด้วย 4G/5G/Wi-Fi)

1. **สร้าง Repository ใหม่บน GitHub**
   - เข้า [https://github.com/new](https://github.com/new)
   - ตั้งชื่อ เช่น `aunjai-wellness-3d` และเลือก **Public**
   - **ไม่ต้อง** ติ๊ก Add README หรือ .gitignore (กด **Create repository** ทันที)

2. **Push ขึ้น GitHub (เลือกทำแบบใดแบบหนึ่ง)**
   - **แบบง่าย 1 คลิก:** ดับเบิลคลิกไฟล์ `deploy_github.bat` แล้ววางลิงก์ `https://github.com/<USERNAME>/<REPO>.git`
   - **แบบคำสั่ง PowerShell:**
     ```powershell
     cd "C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home"
     git remote add origin https://github.com/<USERNAME>/<REPO>.git
     git push -u origin main
     ```

3. **เปิดใช้งาน GitHub Pages (ทำครั้งเดียว)**
   - บนหน้า Repository ใน GitHub ไปที่ **Settings → Pages**
   - ตรง **Build and deployment → Source** เลือก **GitHub Actions**
   - รอประมาณ 30–60 วินาที ระบบจะปล่อยเว็บจริงที่:
     - **หน้ามือถือ 3 มิติ (สำหรับ QR):** `https://<USERNAME>.github.io/<REPO>/aunjai_mobile_3d.html`
     - **หน้าสไลด์นำเสนอ 15 หน้า:** `https://<USERNAME>.github.io/<REPO>/aunjai_presentation.html`

4. **เชื่อมลิงก์เข้ากับ QR Code บนสไลด์หน้า 11**
   - หากเปิดสไลด์ผ่านลิงก์ GitHub Pages โดยตรง ปุ่ม **QR มือถือ** จะสร้าง QR ลิงก์สาธารณะให้อัตโนมัติทันที
   - หากเปิดสไลด์จากเครื่องคอมพิวเตอร์ในห้องเรียน ให้กดปุ่ม **QR มือถือ** → เลือกแท็บ **GitHub Pages (Public 4G/5G)** → วาง URL แล้วกด **อัปเดต QR** (ระบบบันทึกไว้ในเบราว์เซอร์อัตโนมัติ)

---

## วิธีที่ 2: โหมดสำรอง LAN ห้องเรียน (กรณีไม่ได้ต่ออินเทอร์เน็ต/ยังไม่ขึ้น GitHub)

1. เชื่อมต่อคอมพิวเตอร์นำเสนอและมือถือให้อยู่ **Wi-Fi เดียวกัน**
2. ดับเบิลคลิกไฟล์ `start_lan_server.bat` (ระบบจะเปิดเซิร์ฟเวอร์พอร์ต `8765` และแสดง IPv4 ปัจจุบัน)
3. บนสไลด์หน้า 11 กดปุ่ม **QR มือถือ** → เลือกแท็บ **LAN ห้องเรียน** → ตรวจสอบ IP ให้ตรงแล้วสแกนได้ทันที
