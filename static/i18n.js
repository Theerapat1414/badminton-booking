// ============================================================================
// RSU Badminton Booking - English Translation Layer (TH -> EN)
// Runs automatically when <html lang="en">
// ============================================================================
(function () {
  if (document.documentElement.lang !== "en") return;

  var EXACT = {
    // Brand & Navbar & Footer
    "สนามแบด ม.รังสิต": "RSU Badminton",
    "จองสนามแบด": "Badminton Booking",
    "หน้าแรก": "Home",
    "ตารางสนามว่าง": "Court Schedule",
    "การจองของฉัน": "My Bookings",
    "โปรไฟล์": "Profile",
    "โปรไฟล์ของฉัน": "My Profile",
    "จัดการนักศึกษา": "Students",
    "จัดการระบบ": "Admin Panel",
    "เข้าสู่ระบบ": "Sign In",
    "ออกจากระบบ": "Sign Out",
    "ดูโปรไฟล์ของคุณ": "View Profile",
    "โครงงานรายวิชา DIT204-205 · ระบบจองสนามแบดมินตันออนไลน์ · มหาวิทยาลัยรังสิต":
      "DIT204-205 Project · Online Badminton Court Booking System · Rangsit University",

    // Announcement Banner
    "ข่าวสารสนาม": "Court News",
    "แจ้งเตือนสำคัญ": "Important Notice",
    "กิจกรรมสนาม": "Special Event",
    "แก้ไขประกาศ": "Edit Banner",
    "ยินดีต้อนรับสู่ระบบจองสนามแบดมินตัน ม.รังสิต — กรุณาเช็กอินด้วย GPS หรือแสดงบัตร QR Pass หน้าสนามภายใน 15 นาทีหลังเริ่มรอบจอง":
      "Welcome to RSU Badminton Booking — Please check in via GPS or show your QR Pass at the court within 15 minutes of your slot.",

    // Home (index.html)
    "RSU SPORTS COMPLEX · ระบบจองคอร์ทออนไลน์": "RSU SPORTS COMPLEX · ONLINE BOOKING",
    "สนามแบดว่างไหม": "Is a court free?",
    "เปิดดูก่อนเดินไป": "Check before you walk",
    "ระบบจองสนามแบดมินตันออนไลน์ มหาวิทยาลัยรังสิต เช็กตารางคอร์ทว่างแบบเรียลไทม์ จองล่วงหน้าได้สะดวกรวดเร็ว พร้อมรับบัตรเข้าสนามดิจิทัล (QR Pass) และเช็กอินอัตโนมัติด้วย GPS เมื่อถึงสนาม":
      "Rangsit University Online Badminton Court Booking System. Check real-time court availability, reserve ahead, get a digital QR Pass, and check in with GPS at the venue.",
    "ดูตารางสนามว่าง & จองคอร์ท": "View Schedule & Book Court",
    "เข้าสู่ระบบ": "Sign In",
    "การจองของฉัน": "My Bookings",
    "เปิดให้บริการวันนี้": "Open Courts Today",
    "รอบเวลาว่างวันนี้": "Available Hours Today",
    "เช็กอินหน้าสนาม": "On-site Check-in",
    "LIVE · เปิดให้บริการ": "LIVE · OPEN NOW",
    "รับบัตร QR Pass ทันที": "Instant QR Pass",
    "ขั้นตอนการใช้งานง่ายๆ 3 ขั้นตอน": "3 Simple Steps to Play",
    "ออกแบบมาเพื่อให้นักศึกษาจองและเข้าใช้งานสนามได้อย่างสะดวกรวดเร็วและเป็นธรรม":
      "Designed for RSU students to book and access badminton courts fairly and effortlessly.",
    "เลือกคอร์ทและช่วงเวลาที่ต้องการ": "Choose Court & Time Slot",
    "ดูตารางคอร์ทว่างล่วงหน้าได้ 7 วันแบบเรียลไทม์ พร้อมแสดงโควตาชั่วโมงคงเหลือของคุณในแต่ละวัน":
      "View real-time court availability up to 7 days ahead along with your daily booking quota.",
    "กดยืนยันการจอง & รับบัตร QR Pass": "Confirm Booking & Get QR Pass",
    "คลิกช่องเวลาที่ว่างเพื่อจองได้ทันที ระบบจะออกรหัสอ้างอิงและบัตรเข้าสนามดิจิทัล (E-Ticket) ให้โดยอัตโนมัติ":
      "Click any free slot to reserve immediately and receive your digital E-Ticket with a QR code.",
    "เช็กอินด้วย GPS เมื่อเดินทางถึงสนาม": "GPS Check-in at the Court",
    "กดเช็กอินภายใน 15 นาทีเมื่อถึงสนาม หากไม่มาเช็กอินตามเวลา ระบบจะคืนคอร์ทให้เพื่อนคนอื่นจองต่ออัตโนมัติ":
      "Check in within 15 minutes of your start time. Unclaimed slots are automatically released to others.",

    // Schedule (schedule.html)
    "คอร์ท": "Court",
    "จอง": "Book",
    "ว่าง": "Free",
    "ของฉัน": "Mine",
    "ไปเช็กอิน →": "Check in →",
    "✔ เช็กอินแล้ว": "✔ Checked In",
    "กำลังใช้สนาม": "In Use",
    "จองแล้ว": "Booked",
    "รอเช็กอิน": "Pending",
    "✔ เข้าสนามแล้ว": "✔ Checked In",
    "กำลังใช้งาน": "In Use",
    "ดูวันย้อนหลัง:": "Past / Pick Date:",
    "กลับไปวันนี้ →": "Back to Today →",
    "ปิด": "Closed",
    "ปิดให้บริการ": "Closed",
    "ปิดให้บริการคอร์ทชั่วคราว": "Court temporarily closed",
    "ปิดซ่อมบำรุง / งดให้บริการชั่วคราว": "Closed for maintenance / event",
    "ดูการจองของฉัน": "My Bookings",
    "ครบสิทธิ์วันนี้": "Quota Full",
    "ว่าง (กดเพื่อจอง)": "Free (Click to Book)",
    "การจองของฉัน": "My Booking",
    "จองแล้ว (รอเช็กอิน)": "Booked (Pending Check-in)",
    "เช็กอินเข้าใช้สนามแล้ว": "Checked In (In Use)",
    "ปิดให้บริการ / งดใช้ (คลิกดูสาเหตุได้)": "Closed / Maintenance (Click for reason)",
    "ช่วงเวลาที่ผ่านไปแล้ว": "Past Time Slot",
    "เข้าสู่ระบบเพื่อจองสนาม": "Sign in to book a court",
    "คุณเป็นผู้เยี่ยมชม สามารถดูตารางได้ หรือ": "You are viewing as Guest. You can browse the schedule or",

    // Modals (Booking, Cancel, Action, Closed, QR Pass)
    "ยืนยันการจองสนาม": "Confirm Court Booking",
    "กรุณาตรวจสอบข้อมูลการจองของคุณก่อนยืนยัน": "Please verify your booking details before confirming",
    "สนาม / คอร์ท": "Court",
    "วันที่": "Date",
    "ช่วงเวลาเล่น": "Time Slot",
    "ผู้จอง": "Booked By",
    "✔ ยืนยันการจอง": "✔ Confirm Booking",
    "ยกเลิก": "Cancel",
    "ยืนยันการยกเลิกการจอง": "Confirm Cancellation",
    "คุณต้องการยกเลิกรายการจองนี้ใช่หรือไม่?": "Are you sure you want to cancel this booking?",
    "ช่วงเวลา": "Time Slot",
    "ไม่ยกเลิก": "Keep Booking",
    "✔ ยืนยันการยกเลิก": "✔ Confirm Cancel",
    "ยืนยันการดำเนินการ": "Confirm Action",
    "คุณต้องการดำเนินการนี้ใช่หรือไม่?": "Are you sure you want to proceed?",
    "✔ ตกลง": "✔ Confirm",
    "ช่วงเวลานี้ปิดให้บริการ": "Slot Closed",
    "รายละเอียดและสาเหตุการงดให้บริการของช่วงเวลานี้": "Details and reason for this slot closure",
    "สาเหตุการปิด": "Reason",
    "รับทราบ": "Got It",
    "จัดการช่องเวลา": "Manage Slots",
    "ข้อมูลผู้จองสนาม": "Booking Details",
    "รายละเอียดนักศึกษาที่จองคอร์ทในช่วงเวลานี้": "Details of the student who reserved this slot",
    "รหัสอ้างอิง": "Booking Ref",
    "วันที่ & เวลา": "Date & Time",
    "รหัสนักศึกษา": "Student ID",
    "ชื่อ-นามสกุล": "Full Name",
    "สาขาวิชา / ชั้นปี": "Major / Year",
    "สถานะ": "Status",
    "จัดการในหน้า Admin →": "Manage in Admin →",
    "บัตรเข้าสนามแบดมินตัน": "Badminton Court E-Ticket",
    "มหาวิทยาลัยรังสิต · Rangsit University Sports Complex": "Rangsit University Sports Complex",
    "สแกน QR Code หรือเช็กอินด้วย GPS หน้าสนาม": "Scan QR Code or check in via GPS at the court",
    "คอร์ทสนาม": "Court",
    "วันที่เข้าเล่น": "Date",
    "ผู้จองสนาม": "Player",
    "ปิดหน้าต่าง": "Close",
    "พิมพ์ / บันทึกบัตร": "Print / Save Pass",

    // My Bookings (my_bookings.html)
    "ดูรายการจองสนามของคุณ และเช็กอินด้วย GPS เมื่อเดินทางถึงสนาม":
      "View your court reservations and check in with GPS when you arrive at the venue.",
    "+ จองสนามเพิ่ม": "+ Book Another Court",
    "ยังไม่มีรายการจองสนาม": "You have no court bookings yet.",
    "ไปที่ตารางสนามว่าง": "Go to Court Schedule",
    "วันนี้": "Today",
    "เช็กอิน (GPS จริง)": "Check In (Real GPS)",
    "จำลอง: ในสนาม": "Sim: In Range",
    "จำลอง: นอกสนาม": "Sim: Out of Range",
    "✔ เช็กอินเรียบร้อยแล้ว": "✔ Checked in successfully",
    "บัตรเข้าสนาม (QR Pass)": "QR Pass",
    "ยกเลิกการจอง": "Cancel Booking",
    "เลยเวลาที่อนุญาตให้ยกเลิกแล้ว": "Cancellation window passed",
    "เพิ่งจอง (ยกเลิกได้ภายใน 5 นาทีแรก)": "Just booked (Free cancel within 5 min)",
    "รหัสอ้างอิง": "Booking Ref",
    "วันที่": "Date",
    "เวลา": "Time",
    "สถานะ": "Status",
    "เวลาที่ทำการจอง": "Booked At",
    "บัตรการจอง": "E-Ticket",
    "ดูบัตร": "Pass",

    // Profile (profile.html)
    "บัตรประจำตัวนักศึกษาดิจิทัล สถิติการใช้สนาม และสิทธิ์การจองของคุณ":
      "Your digital student ID, court usage statistics, and booking privileges.",
    "คณะ / สาขา": "Faculty / Major",
    "ชั้นปี": "Year Level",
    "สร้างบัญชีเมื่อ": "Member Since",
    "ยังไม่ระบุ": "Not specified",
    "สถิติการใช้สนาม": "Court Usage Statistics",
    "ดูรายการจองทั้งหมด": "View All Bookings",
    "ยังไม่มีการจอง เริ่มจากเลือกช่องว่างในตารางสนาม": "No bookings yet. Start by choosing a free slot on the schedule.",
    "ข้อมูลทะเบียน & สิทธิ์การใช้งานสนาม": "Registry Info & Booking Privileges",
    "✔ ยืนยันจากฐานข้อมูลทะเบียน ม.รังสิต": "✔ Verified by RSU Registry",
    "รหัสนักศึกษา / ชื่อผู้ใช้": "Student ID / Username",
    "คณะ / สาขาวิชา": "Faculty / Major",
    "โควตาการจองสนามสูงสุด": "Daily Booking Quota",
    "เงื่อนไขการเช็กอิน GPS หน้าสนาม": "GPS Check-in Window",
    "ไปที่หน้าจัดการนักศึกษา →": "Manage Students →",

    // Login (login.html)
    "ใช้รหัสนักศึกษา ม.รังสิต 7 หลัก (เช่น 6801003) เข้าสู่ระบบได้ทันที":
      "Sign in with your 7-digit RSU Student ID (e.g. 6801003) instantly.",
    "หน้าแรก": "Home",
    "รหัสนักศึกษา / ชื่อผู้ใช้": "Student ID / Username",
    "รหัสผ่าน": "Password",
    "แสดง": "Show",
    "ซ่อน": "Hide",
    "เข้าสู่ระบบ →": "Sign In →",
    "หรือเข้าชมโดยไม่ใช้บัญชี": "Or browse without an account",
    "เข้าชมในฐานะผู้เยี่ยมชม (Guest)": "Continue as Guest",
    "ผู้เยี่ยมชมสามารถดูตารางสนามว่างได้ทุกคอร์ท (ต้องเข้าสู่ระบบเมื่อต้องการกดจอง)":
      "Guests can view all court schedules (Sign in required to book).",
    "บัญชีสำหรับสาธิต (Demo Accounts)": "Demo Accounts",
    "คลิกเพื่อกรอกอัตโนมัติ": "Click to auto-fill",
    "เช็กตารางเรียลไทม์": "Real-time Grid",
    "เช็กอินด้วย GPS": "GPS Check-in",
    "บัตรดิจิทัล QR Pass": "Digital QR Pass",

    // Admin (admin.html) & Students (students.html)
    "แผงควบคุมระบบ รายงานสถิติเชิงลึก และการตั้งค่าสนามสำหรับผู้ดูแลระบบ (Admin)":
      "System control panel, usage analytics, and court configuration for Administrators.",
    "ดาวน์โหลดรายงานทั้งหมด (.CSV / Excel)": "Export All Report (.CSV / Excel)",
    "จัดการระบบ & คอร์ท": "System & Courts",
    "จัดการนักศึกษา": "Manage Students",
    "ดาวน์โหลดรายงาน (.CSV)": "Export Report (.CSV)",
    "เมนูแอดมิน": "Admin Menu",
    "รายการจอง คอร์ท ประกาศ สถิติ": "Bookings, Courts, Banner & Analytics",
    "เพิ่มบัญชี รีเซ็ตรหัสผ่าน": "Add Accounts & Reset Passwords",
    "ส่งออกไฟล์เปิดใน Excel": "Export CSV for Excel",
    "แดชบอร์ดวิเคราะห์ข้อมูล": "Analytics Dashboard",
    "แดชบอร์ดวิเคราะห์ข้อมูล": "Analytics Dashboard",
    "สถิติคอร์ท & Peak Hours": "Popular Courts & Peak Hours",
    "รายการจอง คอร์ท ประกาศ": "Bookings, Courts & Banner",
    "ภาพรวมการใช้งานสนามแบดมินตัน": "Court Usage Overview",
    "วิเคราะห์ข้อมูลจากประวัติการจองและเช็กอินทั้งหมดในฐานข้อมูล": "Analyzed from all booking and check-in records in the database",
    "นักศึกษาที่ลงทะเบียน": "Registered Students",
    "การจองที่ใช้งานอยู่": "Active Bookings",
    "ปล่อยสนามอัตโนมัติ (No-show)": "Auto-Released (No-show)",
    "คอร์ททั้งหมด": "Total Courts",
    "คน": "students",
    "รายการ": "items",
    "ดูวันที่เลือก": "View Date",
    "Export วันนี้ (.CSV)": "Export Date (.CSV)",
    "ไม่มีการจองในวันที่เลือก": "No bookings on the selected date.",
    "ผู้จอง": "Player",
    "การดำเนินการ": "Actions",
    "รอเช็กอินเข้าสนาม": "Waiting for check-in",
    "✔ ยืนยันเข้าสนาม": "✔ Confirm Check-in",
    "ยกเลิกแทนผู้จอง": "Cancel Booking",
    "การจัดการคอร์ท": "Court Management",
    "+ เพิ่มคอร์ท": "+ Add Court",
    "เปิดให้บริการ": "Open",
    "ปิดให้บริการชั่วคราว": "Temporarily Closed",
    "ปิดคอร์ทนี้": "Close Court",
    "เปิดคอร์ทนี้": "Open Court",
    "ลบ": "Delete",
    "ปิดเฉพาะช่องเวลา (Maintenance / Event)": "Block Specific Time Slots (Maintenance / Event)",
    "ใช้เมื่อต้องการปิดเฉพาะบางคอร์ทบางชั่วโมง เช่น ซ่อมบำรุงหรือจัดกิจกรรม คอร์ทและเวลาอื่นยังจองได้ตามปกติ":
      "Block individual court hours for maintenance or events without closing the entire court.",
    "คอร์ท:": "Court:",
    "วันที่:": "Date:",
    "ชั่วโมง:": "Hour:",
    "ปิดช่องนี้": "Block Slot",
    "เหตุผล": "Reason",
    "เปิดช่องให้จอง": "Unblock Slot",
    "ตั้งค่าประกาศข่าวสารหน้าเว็บไซต์ (Announcement Banner)": "Website Announcement Banner Settings",
    "แสดงข้อความแจ้งเตือนข่าวสาร การปิดซ่อมบำรุง หรือกิจกรรมแข่งขันที่ด้านบนของหน้าแรกและหน้าตารางสนาม":
      "Display notices, maintenance alerts, or event announcements at the top of Home and Schedule pages.",
    "กำลังแสดงประกาศ": "Visible",
    "ปิดการแสดงผล": "Hidden",
    "สถานะการแสดงผล": "Visibility",
    "เปิดแสดงประกาศ": "Show Banner",
    "ปิดซ่อนประกาศ": "Hide Banner",
    "รูปแบบป้ายประกาศ": "Banner Style",
    "ข่าวสารทั่วไป (สีเขียว)": "General Info (Green)",
    "แจ้งเตือน/ซ่อมบำรุง (สีเหลือง)": "Warning / Maintenance (Yellow)",
    "กิจกรรมพิเศษ (สีแดงส้ม)": "Special Event (Red)",
    "ข้อความประกาศ": "Announcement Message",
    "บันทึกประกาศ": "Save Banner",
    "แดชบอร์ดวิเคราะห์ข้อมูลการใช้งาน (Analytics & Insights)": "Usage Analytics & Insights Dashboard",
    "สรุปสถิติความนิยมของคอร์ท ช่วงเวลาที่มีผู้ใช้งานสูงสุด และอัตราการเข้าใช้งานจริง":
      "Court popularity breakdown, peak booking hours, and actual attendance rate.",
    "ความนิยมแต่ละคอร์ท (Popular Courts)": "Popular Courts",
    "สัดส่วนสถานะ & อัตราเข้าใช้งานจริง": "Booking Status & Attendance Rate",
    "อัตราเช็กอินจริง": "Attendance Rate",
    "ปริมาณการจองแยกตามช่วงเวลา (Peak Hours Distribution)": "Peak Hours Distribution",
    "กติกาและพิกัดสนาม": "Court Rules & GPS Coordinates",
    "สามารถปรับเวลาเปิด-ปิดสนาม กฎการยกเลิก และพิกัด GPS สำหรับการเช็กอินได้ทันที":
      "Configure opening hours, cancellation rules, and venue GPS coordinates.",
    "บันทึกการตั้งค่า": "Save Settings",
    "ใช้ตำแหน่งปัจจุบันของฉันเป็นพิกัดสนาม": "Use My Current GPS Location",
    "เพิ่มบัญชีนักศึกษา รีเซ็ตรหัสผ่าน และตรวจสอบประวัติการจอง":
      "Add student accounts, reset passwords, and monitor booking history.",
    "เพิ่มบัญชีนักศึกษาใหม่ (คลิกเพื่อเปิด)": "Add New Student Account (Click to expand)",
    "รหัสนักศึกษา (ใช้เป็น Username)": "Student ID (Username)",
    "ชื่อ-นามสกุล": "Full Name",
    "คณะ / สาขา (ไม่บังคับ)": "Faculty / Major (Optional)",
    "รหัสผ่านเริ่มต้น (อย่างน้อย 6 ตัวอักษร)": "Initial Password (min 6 chars)",
    "+ บันทึกเพิ่มบัญชี": "+ Save Student",
    "รหัสนักศึกษา": "Student ID",
    "จองทั้งหมด": "Total Bookings",
    "ไม่มาตามนัด (No-show)": "No-shows",
    "รีเซ็ตรหัสผ่าน": "Reset Password",
    "รีเซ็ต": "Reset",
    "ลบ": "Delete",
    "ผู้ดูแลระบบ": "Administrator",
    "สมชาย ใจดี (ตัวอย่าง)": "Somchai Jaidee (Demo)",
    "สมหญิง รักกีฬา (ตัวอย่าง)": "Somying Rakkeela (Demo)",
    "แจ้งเตือนการจองสนาม": "Booking Notifications",
    "✔ อ่านแล้ว": "✔ Mark Read",
    "✔ อ่านครบแล้ว": "✔ All Read",
    "ดูรายการจองทั้งหมดในหน้าจัดการระบบ →": "View all bookings in Admin Panel →",
    "ยังไม่มีความเคลื่อนไหวการจองสนาม": "No recent booking activity",
  };

  var PLACEHOLDERS = {
    "เช่น 6801001 หรือ admin": "e.g. 6801001 or admin",
    "กรอกรหัสผ่านของคุณ": "Enter your password",
    "ชื่อคอร์ทใหม่ เช่น คอร์ท 5": "New court name e.g. Court 5",
    "เหตุผล (เช่น เปลี่ยนตาข่าย)": "Reason (e.g. Net replacement)",
    "ระบุข้อความประกาศให้นักศึกษาทราบ...": "Enter announcement text for students...",
    "พิมพ์ค้นหารหัส หรือชื่อนักศึกษา...": "Search by student ID or name...",
    "เช่น 6801003": "e.g. 6801003",
    "เช่น มานะ อดทน": "e.g. John Doe",
    "เช่น DIT": "e.g. DIT",
    "รหัสใหม่ (>=6 ตัว)": "New password (>=6)",
  };

  function translateString(str) {
    if (!str) return str;
    var trimmed = str.trim();
    if (!trimmed) return str;
    if (EXACT[trimmed]) {
      return str.replace(trimmed, EXACT[trimmed]);
    }

    var out = str;
    // Dynamic regex replacements
    out = out.replace(/\(วันนี้\)/g, "(Today)");
    out = out.replace(/\(ตอนนี้\)/g, "(Now)");
    out = out.replace(/คอร์ท\s*(\d+)/g, "Court $1");
    out = out.replace(/นักศึกษา ม\.รังสิต\s*\((\d+)\)/g, "RSU Student ($1)");
    out = out.replace(/เปิดให้บริการ\s*(\d+)\s*คอร์ท/g, "$1 Courts Open");
    out = out.replace(/ว่าง\s*(\d+)\s*ช่องเวลา/g, "$1 Slots Free");
    out = out.replace(/พร้อมจอง\s*(\d+)\s*คอร์ทมาตรฐาน/g, "$1 Standard Courts Ready");
    out = out.replace(/รายการจองปัจจุบัน\s*\/\s*เร็วๆ นี้\s*\((\d+)\s*รายการ\)/g, "Upcoming / Active Bookings ($1)");
    out = out.replace(/ประวัติการจองย้อนหลัง\s*\((\d+)\s*รายการ\)/g, "Booking History ($1)");
    out = out.replace(/รายการจองของวันที่\s*([\d/]+)\s*\((\d+)\s*รายการ\)/g, "Bookings on $1 ($2)");
    out = out.replace(/ช่องเวลาที่ถูกปิดอยู่ในระบบ\s*\((\d+)\s*รายการ\)/g, "Blocked Time Slots ($1)");
    out = out.replace(/รายชื่อนักศึกษา\s*\((\d+)\s*คน\)/g, "Students List ($1)");
    out = out.replace(/ โควตาการจองของคุณ\s*\(([\d/]+)\)/g, "Your Daily Quota ($1)");
    out = out.replace(/ใช้ไปแล้ว\s*(\d+)\s*\/\s*(\d+)\s*ชั่วโมง/g, "Used $1 / $2 hrs");
    out = out.replace(/เหลือ\s*(\d+)\s*ชม\./g, "$1 hr(s) left");
    out = out.replace(/ว่าง\s*(\d+)\s*ช่อง\s*·\s*จองแล้ว\s*(\d+)\s*ช่อง/g, "$1 free · $2 booked");
    out = out.replace(/เหลือเวลาเช็กอินอีกประมาณ\s*(\d+)\s*นาที/g, "Approx. $1 min left to check in");
    out = out.replace(/เปิดเช็กอินตั้งแต่\s*([\d:]+)\s*น\./g, "Check-in opens at $1");
    out = out.replace(/ วันที่:\s*([\d/]+)/g, "Date: $1");
    out = out.replace(/ ช่วงเวลาเช็กอิน:\s*([\d:–\-\s]+)\s*น\./g, "Check-in Window: $1");
    out = out.replace(/เวลา\s*([\d:]+)\s*–\s*([\d:]+)\s*น\./g, "Time $1 – $2");
    out = out.replace(/([\d:]+)\s*–\s*([\d:]+)\s*น\./g, "$1 – $2");
    out = out.replace(/([\d:]+)\s*-\s*([\d:]+)\s*น\./g, "$1 - $2");
    out = out.replace(/([\d:]+)\s*น\./g, "$1");
    out = out.replace(/ปี\s*(\d+)/g, "Year $1");
    out = out.replace(/(\d+)\s*ชั่วโมง\s*\/\s*วัน/g, "$1 hours / day");
    out = out.replace(/ภายใน\s*(\d+)\s*นาทีหลังเริ่มรอบ/g, "Within $1 min of start");
    out = out.replace(/(\d+)\s*ความเคลื่อนไหวล่าสุด/g, "$1 recent activities");
    out = out.replace(/ รหัส\s*(\w+)/g, "ID $1");
    out = out.replace(/รวม\s*(\d+)\s*ครั้ง/g, "Total $1");
    out = out.replace(/\(ใช้งานอยู่\s*(\d+)\)/g, "(Active $1)");
    out = out.replace(/(\d+)\s*ครั้ง/g, "$1x");
    out = out.replace(/เช็กอินเข้าเล่นแล้ว:\s*(\d+)/g, "Checked In: $1");
    out = out.replace(/จองแล้ว \(รอเล่น\):\s*(\d+)/g, "Booked (Waiting): $1");
    out = out.replace(/ไม่มาเช็กอิน \(No-show\):\s*(\d+)/g, "No-show (Released): $1");
    out = out.replace(/ยกเลิกการจอง:\s*(\d+)/g, "Cancelled: $1");
    out = out.replace(/รวมรายการจองสะสมทั้งหมดในระบบ\s*(\d+)\s*รายการ/g, "Total cumulative bookings: $1");
    out = out.replace(/ ช่วงเวลายอดนิยม:\s*/g, "Peak Hours: ");
    out = out.replace(/ยังไม่มีข้อมูล/g, "No data yet");
    out = out.replace(/อัตราการมาใช้สนามจริง\s*(\d+%)\s*จองทั้งหมด\s*(\d+)\s*ครั้ง/g, "Attendance Rate $1 ($2 total bookings)");
    out = out.replace(/ เช็กอิน\s*([\d:]+)/g, "Checked in $1");
    out = out.replace(/วันที่\s*([\d/]+)/g, "Date $1");
    out = out.replace(/กำลังดำเนินการ\.\.\./g, "Processing...");
    out = out.replace(/ยืนยันรหัสนักศึกษา ม\.รังสิต \((\d+)\) และเข้าสู่ระบบสำเร็จ!/g, "Verified RSU Student ($1) and signed in!");
    out = out.replace(/เข้าสู่ระบบแล้ว:/g, "Signed in as:");
    out = out.replace(/ออกจากระบบแล้ว/g, "Signed out successfully");
    out = out.replace(/เช็กอินสำเร็จ! ยืนยันว่าคุณอยู่ในบริเวณสนาม \(ระยะห่าง (\d+) ม\.\)/g, "Check-in successful! Within court radius ($1 m).");
    out = out.replace(/อยู่นอกรัศมีสนาม \(ตรวจพบ (\d+) ม\. > รัศมีที่อนุญาต (\d+) ม\.\) เช็กอินไม่สำเร็จ/g, "Out of range ($1 m > $2 m limit). Check-in failed.");
    return out;
  }

  function translateNode(root) {
    if (!root) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false);
    var nodes = [];
    var node;
    while ((node = walker.nextNode())) {
      if (node.parentElement && (node.parentElement.tagName === "SCRIPT" || node.parentElement.tagName === "STYLE")) continue;
      if (/[\u0E00-\u0E7F]/.test(node.nodeValue)) {
        nodes.push(node);
      }
    }
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      var nextVal = translateString(n.nodeValue);
      if (nextVal !== n.nodeValue) {
        n.nodeValue = nextVal;
      }
    }

    if (root.querySelectorAll) {
      root.querySelectorAll("[placeholder]").forEach(function (el) {
        var p = el.getAttribute("placeholder");
        if (PLACEHOLDERS[p]) el.setAttribute("placeholder", PLACEHOLDERS[p]);
      });
      root.querySelectorAll("[title]").forEach(function (el) {
        var t = el.getAttribute("title");
        if (/[\u0E00-\u0E7F]/.test(t)) el.setAttribute("title", translateString(t));
      });
      ["data-court", "data-reason", "data-title", "data-btn", "data-confirm", "data-user", "data-status"].forEach(function (attr) {
        root.querySelectorAll("[" + attr + "]").forEach(function (el) {
          var v = el.getAttribute(attr);
          if (/[\u0E00-\u0E7F]/.test(v)) el.setAttribute(attr, translateString(v));
        });
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.title = translateString(document.title);
    translateNode(document.body);

    // Observe dynamic modal text changes
    var obs = new MutationObserver(function (mutations) {
      mutations.forEach(function (m) {
        if (m.type === "characterData" && /[\u0E00-\u0E7F]/.test(m.target.nodeValue)) {
          m.target.nodeValue = translateString(m.target.nodeValue);
        } else if (m.type === "childList") {
          m.addedNodes.forEach(function (an) {
            if (an.nodeType === 3 && /[\u0E00-\u0E7F]/.test(an.nodeValue)) {
              an.nodeValue = translateString(an.nodeValue);
            } else if (an.nodeType === 1) {
              translateNode(an);
            }
          });
        }
      });
    });
    obs.observe(document.body, { childList: true, subtree: true, characterData: true });
  });
})();
