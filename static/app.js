// ============================================================================
// badminton-booking - Frontend JavaScript
// ============================================================================

document.addEventListener("DOMContentLoaded", function () {
  // 1. สลับการแสดง/ซ่อนรหัสผ่าน (หน้า Login และ Profile)
  var togglePwBtn = document.getElementById("toggle-pw");
  if (togglePwBtn) {
    togglePwBtn.addEventListener("click", function () {
      var pwInput = document.getElementById("password");
      if (!pwInput) return;
      var isPassword = pwInput.type === "password";
      pwInput.type = isPassword ? "text" : "password";
      togglePwBtn.textContent = isPassword ? "ซ่อน" : "แสดง";
      togglePwBtn.setAttribute("aria-label", isPassword ? "ซ่อนรหัสผ่าน" : "แสดงรหัสผ่าน");
    });
  }

  // 2. กรอกบัญชีตัวอย่างบนหน้า Login (Demo Accounts)
  var demoBtns = document.querySelectorAll("[data-fill-id]");
  demoBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var sidInput = document.getElementById("student_id");
      var pwInput = document.getElementById("password");
      if (sidInput) sidInput.value = btn.dataset.fillId;
      if (pwInput) pwInput.value = btn.dataset.fillPw;

      demoBtns.forEach(function (b) {
        b.classList.remove("active-demo");
        var arr = b.querySelector(".cred-arrow");
        if (arr) arr.textContent = "↵";
      });
      btn.classList.add("active-demo");
      var activeArr = btn.querySelector(".cred-arrow");
      if (activeArr) activeArr.textContent = "✔";

      // ให้ focus ไปที่ปุ่มเข้าสู่ระบบเพื่อความสะดวก
      var submitBtn = document.querySelector(".lg-form button[type='submit'], .lg-form .lg-btn");
      if (submitBtn) submitBtn.focus();
    });
  });

  // 3. ระบบเช็กอินด้วย GPS (หน้าการจองของฉัน)
  document.querySelectorAll(".checkin").forEach(function (box) {
    var out = box.querySelector(".cres");
    var buttons = box.querySelectorAll("button");

    function setBusy(busy) {
      buttons.forEach(function (b) { b.disabled = busy; });
    }

    function showResult(text, ok) {
      if (!out) return;
      out.textContent = text;
      out.className = "cres " + (ok ? "ok" : "no");
    }

    function sendPayload(payload) {
      setBusy(true);
      fetch(box.dataset.url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      })
        .then(function (r) { return r.json(); })
        .then(function (res) {
          showResult(res.message, res.ok && res.in_range);
          if (res.ok && res.in_range) {
            setTimeout(function () { location.reload(); }, 1400);
          } else {
            setBusy(false);
          }
        })
        .catch(function () {
          showResult("เกิดข้อผิดพลาดในการเชื่อมต่อเซิร์ฟเวอร์", false);
          setBusy(false);
        });
    }

    box.querySelectorAll("button[data-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var mode = btn.dataset.mode;
        if (mode !== "real") {
          showResult("กำลังจำลองตำแหน่ง...", true);
          sendPayload({ mode: mode });
          return;
        }

        if (!navigator.geolocation) {
          showResult("เบราว์เซอร์นี้ไม่รองรับการระบุตำแหน่ง GPS", false);
          return;
        }

        showResult("กำลังอ่านพิกัด GPS จากอุปกรณ์...", true);
        setBusy(true);

        navigator.geolocation.getCurrentPosition(
          function (pos) {
            sendPayload({
              mode: "real",
              lat: pos.coords.latitude,
              lng: pos.coords.longitude,
            });
          },
          function (err) {
            var msg = "ไม่สามารถอ่านตำแหน่งได้ (ตรวจสอบสิทธิ์การเข้าถึงตำแหน่ง GPS)";
            if (err.code === 1) msg = "กรุณาอนุญาตให้เบราว์เซอร์เข้าถึงตำแหน่ง (GPS) เพื่อเช็กอิน";
            else if (err.code === 2) msg = "สัญญาณตำแหน่งไม่พร้อมใช้งาน";
            else if (err.code === 3) msg = "หมดเวลาอ่านตำแหน่ง GPS กรุณาลองใหม่อีกครั้ง";
            showResult(msg, false);
            setBusy(false);
          },
          { enableHighAccuracy: true, timeout: 12000, maximumAge: 0 }
        );
      });
    });
  });

  // 4. Modal ยืนยันก่อนจองสนาม (Custom Modal สวยงามแทน alert/confirm ธรรมดา)
  var bookingModal = document.getElementById("booking-modal");
  var modalCourt = document.getElementById("modal-court");
  var modalDate = document.getElementById("modal-date");
  var modalTime = document.getElementById("modal-time");
  var modalConfirmBtn = document.getElementById("modal-confirm-btn");
  var modalCancelBtn = document.getElementById("modal-cancel-btn");
  var modalCloseBtn = document.getElementById("modal-close-btn");
  var currentBookingForm = null;

  function closeBookingModal() {
    if (!bookingModal) return;
    bookingModal.classList.remove("show");
    setTimeout(function () {
      bookingModal.style.display = "none";
    }, 220);
    currentBookingForm = null;
  }

  if (bookingModal) {
    if (modalCancelBtn) modalCancelBtn.addEventListener("click", closeBookingModal);
    if (modalCloseBtn) modalCloseBtn.addEventListener("click", closeBookingModal);

    bookingModal.addEventListener("click", function (e) {
      if (e.target === bookingModal) closeBookingModal();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && bookingModal.classList.contains("show")) {
        closeBookingModal();
      }
    });

    if (modalConfirmBtn) {
      modalConfirmBtn.addEventListener("click", function () {
        if (currentBookingForm) {
          modalConfirmBtn.disabled = true;
          modalConfirmBtn.textContent = "กำลังดำเนินการ...";
          currentBookingForm.submit();
        }
      });
    }
  }

  document.querySelectorAll(".cell form.book-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (bookingModal) {
        e.preventDefault();
        currentBookingForm = form;
        var cname = form.dataset.court || "คอร์ท";
        var h = parseInt(form.dataset.hour, 10);
        var nextH = (h + 1).toString().padStart(2, "0");
        var hourStr = (form.dataset.hour ? form.dataset.hour + ":00" : "") + " – " + nextH + ":00 น.";
        var dateStr = form.dataset.date || "";

        if (modalCourt) modalCourt.textContent = cname;
        if (modalDate) modalDate.textContent = dateStr;
        if (modalTime) modalTime.textContent = hourStr;
        if (modalConfirmBtn) {
          modalConfirmBtn.disabled = false;
          modalConfirmBtn.innerHTML = "✔ ยืนยันการจอง";
        }

        bookingModal.style.display = "flex";
        setTimeout(function () {
          bookingModal.classList.add("show");
        }, 10);
      }
    });
  });

  // 5. Modal ยืนยันก่อนยกเลิกการจอง (Custom Cancel Modal)
  var cancelModal = document.getElementById("cancel-modal");
  var cancelCourt = document.getElementById("cancel-modal-court");
  var cancelDate = document.getElementById("cancel-modal-date");
  var cancelTime = document.getElementById("cancel-modal-time");
  var cancelModalCard = document.getElementById("cancel-modal-card");
  var cancelConfirmBtn = document.getElementById("cancel-modal-confirm-btn");
  var cancelBackBtn = document.getElementById("cancel-modal-back-btn");
  var cancelCloseBtn = document.getElementById("cancel-modal-close-btn");
  var currentCancelForm = null;

  function closeCancelModal() {
    if (!cancelModal) return;
    cancelModal.classList.remove("show");
    setTimeout(function () {
      cancelModal.style.display = "none";
    }, 220);
    currentCancelForm = null;
  }

  if (cancelModal) {
    if (cancelBackBtn) cancelBackBtn.addEventListener("click", closeCancelModal);
    if (cancelCloseBtn) cancelCloseBtn.addEventListener("click", closeCancelModal);

    cancelModal.addEventListener("click", function (e) {
      if (e.target === cancelModal) closeCancelModal();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && cancelModal.classList.contains("show")) {
        closeCancelModal();
      }
    });

    if (cancelConfirmBtn) {
      cancelConfirmBtn.addEventListener("click", function () {
        if (currentCancelForm) {
          cancelConfirmBtn.disabled = true;
          cancelConfirmBtn.textContent = "กำลังดำเนินการ...";
          currentCancelForm.submit();
        }
      });
    }
  }

  document.querySelectorAll("form.cancel-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (cancelModal) {
        e.preventDefault();
        currentCancelForm = form;
        var cname = form.dataset.court || "คอร์ท";
        var dateStr = form.dataset.date || "";
        var timeStr = form.dataset.time || "";

        if (cancelCourt) cancelCourt.textContent = cname;
        if (cancelDate) cancelDate.textContent = dateStr;
        if (cancelTime) cancelTime.textContent = timeStr;

        if (!cname && !dateStr && !timeStr && cancelModalCard) {
          cancelModalCard.style.display = "none";
        } else if (cancelModalCard) {
          cancelModalCard.style.display = "grid";
        }

        if (cancelConfirmBtn) {
          cancelConfirmBtn.disabled = false;
          cancelConfirmBtn.innerHTML = "✔ ยืนยันการยกเลิก";
        }

        cancelModal.style.display = "flex";
        setTimeout(function () {
          cancelModal.classList.add("show");
        }, 10);
      }
    });
  });

  // 6. หน้า Admin: ดึงพิกัดปัจจุบันเป็นพิกัดสนาม
  var useLocBtn = document.getElementById("use-my-location");
  if (useLocBtn) {
    useLocBtn.addEventListener("click", function () {
      if (!navigator.geolocation) {
        alert("เบราว์เซอร์นี้ไม่รองรับ GPS");
        return;
      }
      useLocBtn.disabled = true;
      useLocBtn.textContent = "กำลังอ่านพิกัดปัจจุบัน...";

      navigator.geolocation.getCurrentPosition(
        function (p) {
          var latInput = document.getElementById("set-facility_lat");
          var lngInput = document.getElementById("set-facility_lng");
          if (latInput) latInput.value = p.coords.latitude.toFixed(6);
          if (lngInput) lngInput.value = p.coords.longitude.toFixed(6);
          useLocBtn.disabled = false;
          useLocBtn.innerHTML = "✔ ดึงพิกัดสำเร็จ (" + p.coords.latitude.toFixed(4) + ", " + p.coords.longitude.toFixed(4) + ")";
          setTimeout(function () {
            useLocBtn.textContent = "ใช้ตำแหน่งปัจจุบันของฉันเป็นพิกัดสนาม";
          }, 4000);
        },
        function () {
          useLocBtn.disabled = false;
          useLocBtn.innerHTML = "อ่านตำแหน่งไม่สำเร็จ";
          setTimeout(function () {
            useLocBtn.textContent = "ใช้ตำแหน่งปัจจุบันของฉันเป็นพิกัดสนาม";
          }, 3000);
        },
        { enableHighAccuracy: true, timeout: 10000 }
      );
    });
  }

  // 7. หน้าจัดการนักศึกษา: ค้นหานักศึกษาแบบพิมพ์ทันที (Live Filter)
  var studentSearch = document.getElementById("student-search");
  if (studentSearch) {
    studentSearch.addEventListener("input", function () {
      var q = this.value.toLowerCase().trim();
      var rows = document.querySelectorAll("#students-tbl tbody tr");
      var visibleCount = 0;
      rows.forEach(function (row) {
        if (row.classList.contains("empty-row")) return;
        var text = row.textContent.toLowerCase();
        var match = text.indexOf(q) !== -1;
        row.style.display = match ? "" : "none";
        if (match) visibleCount++;
      });
      var counter = document.getElementById("student-count");
      if (counter) counter.textContent = visibleCount;
    });
  }

  // 8. Custom Modal ยืนยันการดำเนินการ (เปิดช่องเวลา, ลบคอร์ท, รีเซ็ตรหัสผ่าน, ลบนักศึกษา)
  var actionModal = document.getElementById("action-modal");
  var actionIcon = document.getElementById("action-modal-icon");
  var actionTitle = document.getElementById("action-modal-title");
  var actionMsg = document.getElementById("action-modal-msg");
  var actionConfirmBtn = document.getElementById("action-modal-confirm-btn");
  var actionCancelBtn = document.getElementById("action-modal-cancel-btn");
  var actionCloseBtn = document.getElementById("action-modal-close-btn");
  var currentActionForm = null;

  function closeActionModal() {
    if (!actionModal) return;
    actionModal.classList.remove("show");
    setTimeout(function () {
      actionModal.style.display = "none";
    }, 220);
    currentActionForm = null;
  }

  if (actionModal) {
    if (actionCancelBtn) actionCancelBtn.addEventListener("click", closeActionModal);
    if (actionCloseBtn) actionCloseBtn.addEventListener("click", closeActionModal);

    actionModal.addEventListener("click", function (e) {
      if (e.target === actionModal) closeActionModal();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && actionModal.classList.contains("show")) {
        closeActionModal();
      }
    });

    if (actionConfirmBtn) {
      actionConfirmBtn.addEventListener("click", function () {
        if (currentActionForm) {
          actionConfirmBtn.disabled = true;
          actionConfirmBtn.textContent = "กำลังดำเนินการ...";
          currentActionForm.submit();
        }
      });
    }
  }

  document.querySelectorAll("form.confirm-action").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (actionModal) {
        e.preventDefault();
        currentActionForm = form;

        var title = form.dataset.title || "ยืนยันการดำเนินการ";
        var msg = form.dataset.confirm || "คุณต้องการดำเนินการนี้ใช่หรือไม่?";
        var icon = form.dataset.icon || "";
        var btnText = form.dataset.btn || "✔ ตกลง";
        var type = form.dataset.type || "default";

        // ตรวจจับประเภทการกระทำอัตโนมัติ
        if (type === "default") {
          if (msg.indexOf("เปิด") !== -1 || title.indexOf("เปิด") !== -1) {
            icon = "";
            title = form.dataset.title || "ยืนยันการเปิดช่องเวลา";
            btnText = "✔ ยืนยันเปิดช่องเวลา";
            type = "unlock";
          } else if (msg.indexOf("ลบ") !== -1 || title.indexOf("ลบ") !== -1) {
            icon = "";
            title = form.dataset.title || "ยืนยันการลบข้อมูล";
            btnText = "✔ ยืนยันลบ";
            type = "danger";
          } else if (msg.indexOf("รีเซ็ต") !== -1 || title.indexOf("รีเซ็ต") !== -1) {
            icon = "";
            title = form.dataset.title || "ยืนยันการรีเซ็ตรหัสผ่าน";
            btnText = "✔ รีเซ็ตรหัสผ่าน";
            type = "warning";
          }
        }

        if (actionTitle) actionTitle.textContent = title;
        if (actionMsg) actionMsg.textContent = msg;
        if (actionIcon) {
          actionIcon.textContent = icon;
          actionIcon.style.display = icon ? "flex" : "none";
          actionIcon.className = "modal-icon " + (type === "danger" ? "cancel-icon" : type === "warning" ? "warning-icon" : type === "unlock" ? "unlock-icon" : "");
        }
        if (actionConfirmBtn) {
          actionConfirmBtn.disabled = false;
          actionConfirmBtn.innerHTML = btnText;
          actionConfirmBtn.className = "btn " + (type === "danger" ? "danger-solid" : type === "warning" ? "yellow" : "");
        }

        actionModal.style.display = "flex";
        setTimeout(function () {
          actionModal.classList.add("show");
        }, 10);
      }
    });
  });

  // 9. กำหนดความกว้างของแถบสถิติในหน้า Profile และหน้า Admin Analytics
  document.querySelectorAll(".pf-seg[data-w], .bar-fill[data-w]").forEach(function (el) {
    el.style.width = el.dataset.w + "%";
  });
  document.querySelectorAll(".h-bar[data-h]").forEach(function (el) {
    el.style.height = el.dataset.h + "%";
  });

  // 10. ปุ่มปิดการแจ้งเตือน Flash Messages
  document.querySelectorAll(".flash").forEach(function (f) {
    var closeBtn = document.createElement("button");
    closeBtn.className = "flash-close";
    closeBtn.innerHTML = "&times;";
    closeBtn.setAttribute("aria-label", "ปิดการแจ้งเตือน");
    closeBtn.addEventListener("click", function () {
      f.style.opacity = "0";
      setTimeout(function () { f.remove(); }, 250);
    });
    f.appendChild(closeBtn);
  });

  // 10.5 แจ้งเตือนเข้าสู่ระบบสำเร็จแบบ Floating Welcome Toast
  var lwToast = document.getElementById("login-welcome-toast");
  if (lwToast) {
    var lwTimer = null;
    var hideLwToast = function () {
      if (lwToast.classList.contains("is-hiding")) return;
      lwToast.classList.add("is-hiding");
      setTimeout(function () { lwToast.remove(); }, 300);
    };
    var startLwTimer = function (ms) {
      clearTimeout(lwTimer);
      lwTimer = setTimeout(hideLwToast, ms);
    };
    var lwClose = document.getElementById("lw-close-btn");
    if (lwClose) lwClose.addEventListener("click", hideLwToast);
    lwToast.addEventListener("mouseenter", function () { clearTimeout(lwTimer); });
    lwToast.addEventListener("mouseleave", function () { startLwTimer(2000); });
    startLwTimer(4500);
  }

  // 11. บัตรเข้าสนามดิจิทัล + QR Code (Digital Booking Pass / E-Ticket Modal)
  var qrModal = document.getElementById("qr-pass-modal");
  var qrSvgWrap = document.getElementById("qr-pass-svg-wrap");
  var qrRefEl = document.getElementById("qr-pass-ref");
  var qrCourtEl = document.getElementById("qr-pass-court");
  var qrDateEl = document.getElementById("qr-pass-date");
  var qrTimeEl = document.getElementById("qr-pass-time");
  var qrStatusEl = document.getElementById("qr-pass-status");
  var qrUserEl = document.getElementById("qr-pass-user");
  var qrCloseBtn = document.getElementById("qr-pass-close-btn");
  var qrDoneBtn = document.getElementById("qr-pass-done-btn");
  var qrPrintBtn = document.getElementById("qr-pass-print-btn");

  function buildQrSvg(seedText) {
    var size = 21;
    var grid = [];
    for (var r = 0; r < size; r++) {
      grid[r] = [];
      for (var c = 0; c < size; c++) grid[r][c] = 0;
    }

    function placeFinder(rowOffset, colOffset) {
      for (var r = 0; r < 7; r++) {
        for (var c = 0; c < 7; c++) {
          var isBorder = r === 0 || r === 6 || c === 0 || c === 6;
          var isInner = r >= 2 && r <= 4 && c >= 2 && c <= 4;
          grid[rowOffset + r][colOffset + c] = (isBorder || isInner) ? 1 : 0;
        }
      }
    }

    placeFinder(0, 0);
    placeFinder(0, size - 7);
    placeFinder(size - 7, 0);

    // Timing patterns
    for (var i = 8; i < size - 8; i++) {
      grid[6][i] = (i % 2 === 0) ? 1 : 0;
      grid[i][6] = (i % 2 === 0) ? 1 : 0;
    }

    // Deterministic hash from seedText
    var hash = 2166136261;
    for (var k = 0; k < seedText.length; k++) {
      hash ^= seedText.charCodeAt(k);
      hash = Math.imul(hash, 16777619);
    }

    function nextBit(r, c) {
      hash ^= (r * 31 + c * 17) & 0xff;
      hash = Math.imul(hash, 16777619);
      return ((hash >>> 3) & 1) === 1;
    }

    for (var r2 = 0; r2 < size; r2++) {
      for (var c2 = 0; c2 < size; c2++) {
        var inTopLeft = r2 < 8 && c2 < 8;
        var inTopRight = r2 < 8 && c2 >= size - 8;
        var inBotLeft = r2 >= size - 8 && c2 < 8;
        var isTiming = r2 === 6 || c2 === 6;
        var isCenterLogo = r2 >= 9 && r2 <= 11 && c2 >= 9 && c2 <= 11;
        if (!inTopLeft && !inTopRight && !inBotLeft && !isTiming && !isCenterLogo) {
          grid[r2][c2] = nextBit(r2, c2) ? 1 : 0;
        }
      }
    }

    var cell = 7;
    var pad = 10;
    var total = size * cell + pad * 2;
    var rects = [];
    for (var rr = 0; rr < size; rr++) {
      for (var cc = 0; cc < size; cc++) {
        if (grid[rr][cc]) {
          rects.push(
            '<rect x="' + (pad + cc * cell) + '"y="' + (pad + rr * cell) +
            '"width="' + cell + '"height="' + cell + '"rx="1.4"fill="#0d2b2e"/>'
          );
        }
      }
    }
    // Center emblem
    var cx = pad + 10.5 * cell;
    var cy = pad + 10.5 * cell;
    rects.push('<rect x="' + (cx - 11) + '"y="' + (cy - 11) + '"width="22"height="22"rx="5"fill="#14796a"/>');
    rects.push('<circle cx="' + cx + '"cy="' + cy + '"r="5"fill="#f5c518"/>');

    return (
      '<svg viewBox="0 0 ' + total + ' ' + total + '"width="168"height="168"role="img"aria-label="QR Code ' + seedText + '">' +
      '<rect width="100%"height="100%"rx="12"fill="#ffffff"/>' +
      rects.join("") +
      '</svg>'
    );
  }

  function closeQrModal() {
    if (!qrModal) return;
    qrModal.classList.remove("show");
    setTimeout(function () {
      qrModal.style.display = "none";
    }, 220);
  }

  if (qrModal) {
    if (qrCloseBtn) qrCloseBtn.addEventListener("click", closeQrModal);
    if (qrDoneBtn) qrDoneBtn.addEventListener("click", closeQrModal);
    qrModal.addEventListener("click", function (e) {
      if (e.target === qrModal) closeQrModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && qrModal.classList.contains("show")) {
        closeQrModal();
      }
    });
    if (qrPrintBtn) {
      qrPrintBtn.addEventListener("click", function () {
        window.print();
      });
    }
  }

  document.querySelectorAll(".qr-trigger-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!qrModal) return;
      var ref = btn.dataset.ref || "RSU-PASS";
      var court = btn.dataset.court || "-";
      var dateStr = btn.dataset.date || "-";
      var timeStr = btn.dataset.time || "-";
      var status = btn.dataset.status || "จองแล้ว";
      var userStr = btn.dataset.user || "-";

      if (qrRefEl) qrRefEl.textContent = ref;
      if (qrCourtEl) qrCourtEl.textContent = court;
      if (qrDateEl) qrDateEl.textContent = dateStr;
      if (qrTimeEl) qrTimeEl.textContent = timeStr;
      if (qrStatusEl) qrStatusEl.textContent = status;
      if (qrUserEl) qrUserEl.textContent = userStr;
      if (qrSvgWrap) {
        qrSvgWrap.innerHTML = buildQrSvg(ref + "|" + court + "|" + dateStr + "|" + timeStr);
      }

      qrModal.style.display = "flex";
      setTimeout(function () {
        qrModal.classList.add("show");
      }, 10);
    });
  });

  // 12. Modal แสดงสาเหตุการปิดคอร์ท/ช่วงเวลา (Closed Slot Info Modal)
  var closedModal = document.getElementById("closed-modal");
  var closedCourtEl = document.getElementById("closed-modal-court");
  var closedDateEl = document.getElementById("closed-modal-date");
  var closedTimeEl = document.getElementById("closed-modal-time");
  var closedReasonEl = document.getElementById("closed-modal-reason");
  var closedCloseBtn = document.getElementById("closed-modal-close-btn");
  var closedOkBtn = document.getElementById("closed-modal-ok-btn");

  function closeClosedModal() {
    if (!closedModal) return;
    closedModal.classList.remove("show");
    setTimeout(function () {
      closedModal.style.display = "none";
    }, 220);
  }

  if (closedModal) {
    if (closedCloseBtn) closedCloseBtn.addEventListener("click", closeClosedModal);
    if (closedOkBtn) closedOkBtn.addEventListener("click", closeClosedModal);
    closedModal.addEventListener("click", function (e) {
      if (e.target === closedModal) closeClosedModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && closedModal.classList.contains("show")) {
        closeClosedModal();
      }
    });
  }

  document.querySelectorAll(".closed-cell-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!closedModal) return;
      if (closedCourtEl) closedCourtEl.textContent = btn.dataset.court || "-";
      if (closedDateEl) closedDateEl.textContent = btn.dataset.date || "-";
      if (closedTimeEl) closedTimeEl.textContent = btn.dataset.time || "-";
      if (closedReasonEl) closedReasonEl.textContent = btn.dataset.reason || "ปิดซ่อมบำรุง / งดให้บริการชั่วคราว";

      closedModal.style.display = "flex";
      setTimeout(function () {
        closedModal.classList.add("show");
      }, 10);
    });
  });

  // 13. กระดิ่งแจ้งเตือนผู้ดูแลระบบ (Admin Notification Bell & Dropdown)
  var notifWrap = document.getElementById("admin-notif-wrap");
  var notifBellBtn = document.getElementById("notif-bell-btn");
  var notifDropdown = document.getElementById("notif-dropdown");
  var notifBadge = document.getElementById("notif-badge");
  var notifMarkBtn = document.getElementById("notif-mark-btn");

  if (notifWrap && notifBellBtn && notifDropdown) {
    var currentSig = notifWrap.dataset.sig || "";
    try {
      if (currentSig && localStorage.getItem("rsu_admin_notif_seen") === currentSig) {
        if (notifBadge) notifBadge.style.display = "none";
      }
    } catch (e) {}

    notifBellBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      var isOpen = notifDropdown.style.display !== "none";
      notifDropdown.style.display = isOpen ? "none" : "block";
      notifBellBtn.classList.toggle("active", !isOpen);
    });

    if (notifMarkBtn) {
      notifMarkBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        if (notifBadge) notifBadge.style.display = "none";
        try {
          if (currentSig) localStorage.setItem("rsu_admin_notif_seen", currentSig);
        } catch (err) {}
        notifMarkBtn.textContent = "✔ อ่านครบแล้ว";
      });
    }

    document.addEventListener("click", function (e) {
      if (!notifWrap.contains(e.target)) {
        notifDropdown.style.display = "none";
        notifBellBtn.classList.remove("active");
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        notifDropdown.style.display = "none";
        notifBellBtn.classList.remove("active");
      }
    });
  }

  // 14. นาฬิกาเรียลไทม์และตัวจับเวลาถอยหลังการเล่น (Live Clock & Play Countdown Timer)
  var liveClocks = document.querySelectorAll(".live-clock");
  var playTimers = document.querySelectorAll(".play-timer[data-date][data-hour]");

  function pad2(n) {
    return n < 10 ? "0" + n : "" + n;
  }

  function fmtDuration(sec) {
    var s = Math.max(0, Math.floor(sec));
    var h = Math.floor(s / 3600);
    var m = Math.floor((s % 3600) / 60);
    var r = s % 60;
    return h > 0 ? pad2(h) + ":" + pad2(m) + ":" + pad2(r) : pad2(m) + ":" + pad2(r);
  }

  function parseSlotTime(dateStr, hour) {
    var parts = dateStr.split("-");
    if (parts.length !== 3) return null;
    return new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10), hour, 0, 0);
  }

  function tickRealTime() {
    var now = new Date();
    var isEn = document.documentElement.lang === "en";
    var timeStr = pad2(now.getHours()) + ":" + pad2(now.getMinutes()) + ":" + pad2(now.getSeconds()) + (isEn ? "" : "น.");

    liveClocks.forEach(function (el) {
      el.textContent = timeStr;
    });

    playTimers.forEach(function (el) {
      var dStr = el.dataset.date;
      var h = parseInt(el.dataset.hour, 10);
      var start = parseSlotTime(dStr, h);
      var end = parseSlotTime(dStr, h + 1);
      if (!start || !end) return;

      var nowMs = now.getTime();
      var startMs = start.getTime();
      var endMs = end.getTime();

      if (nowMs < startMs) {
        var waitSec = (startMs - nowMs) / 1000;
        el.className = "play-timer pt-waiting";
        el.textContent = (isEn ? "Starts in " : "รอเริ่มรอบอีก ") + fmtDuration(waitSec);
      } else if (nowMs < endMs) {
        var remSec = (endMs - nowMs) / 1000;
        if (remSec <= 300) {
          el.className = "play-timer pt-warn";
          el.textContent = (isEn ? "Ending soon · " : "ใกล้หมดเวลา · เหลือ ") + fmtDuration(remSec);
        } else {
          el.className = "play-timer pt-active";
          el.textContent = (isEn ? "Playing · " : "กำลังเล่น · เหลือ ") + fmtDuration(remSec);
        }
      } else {
        var overSec = (nowMs - endMs) / 1000;
        if (overSec <= 3600) {
          el.className = "play-timer pt-over";
          el.textContent = (isEn ? "Time's up (+" : "หมดเวลาแล้ว (เกิน ") + fmtDuration(overSec) + (isEn ? ")" : ")");
        } else {
          el.className = "play-timer pt-done";
          el.textContent = isEn ? "✔ Session Ended" : "✔ จบรอบเวลาแล้ว";
        }
      }
    });
  }

  if (liveClocks.length || playTimers.length) {
    tickRealTime();
    setInterval(tickRealTime, 1000);
  }

  // 15. เมนูแทบ Dropdown สำหรับแอดมิน (เมนูแอดมิน ▾)
  var adminNavDrop = document.getElementById("admin-nav-dropdown");
  var adminNavBtn = document.getElementById("admin-nav-btn");
  var adminNavMenu = document.getElementById("admin-nav-menu");

  if (adminNavDrop && adminNavBtn && adminNavMenu) {
    function setAdminMenu(open) {
      adminNavMenu.style.display = open ? "block" : "none";
      adminNavBtn.setAttribute("aria-expanded", open ? "true" : "false");
      adminNavDrop.classList.toggle("open", open);
    }

    adminNavBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      setAdminMenu(adminNavMenu.style.display === "none");
    });

    document.addEventListener("click", function (e) {
      if (!adminNavDrop.contains(e.target)) {
        setAdminMenu(false);
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        setAdminMenu(false);
      }
    });
  }

  // 16. Modal แสดงข้อมูลผู้จองสนามเมื่อ Admin คลิกที่ช่องในตาราง (Booked Info Modal)
  var biModal = document.getElementById("booked-info-modal");
  var biCloseBtn = document.getElementById("booked-info-close-btn");
  var biOkBtn = document.getElementById("booked-info-ok-btn");

  function closeBiModal() {
    if (!biModal) return;
    biModal.classList.remove("show");
    setTimeout(function () {
      biModal.style.display = "none";
    }, 220);
  }

  if (biModal) {
    if (biCloseBtn) biCloseBtn.addEventListener("click", closeBiModal);
    if (biOkBtn) biOkBtn.addEventListener("click", closeBiModal);
    biModal.addEventListener("click", function (e) {
      if (e.target === biModal) closeBiModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && biModal.classList.contains("show")) {
        closeBiModal();
      }
    });
  }

  document.querySelectorAll(".booked-info-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!biModal) return;
      var setTxt = function (id, val) {
        var el = document.getElementById(id);
        if (el) el.textContent = val || "-";
      };
      setTxt("bi-ref", btn.dataset.ref);
      setTxt("bi-court", btn.dataset.court);
      setTxt("bi-datetime", (btn.dataset.date || "") + " · " + (btn.dataset.time || ""));
      setTxt("bi-sid", btn.dataset.sid);
      setTxt("bi-name", btn.dataset.name);
      setTxt("bi-faculty", (btn.dataset.faculty || "DIT") + (btn.dataset.year && btn.dataset.year !== "-" ? "(" + btn.dataset.year + ")" : ""));
      setTxt("bi-status", btn.dataset.status);

      biModal.style.display = "flex";
      setTimeout(function () {
        biModal.classList.add("show");
      }, 10);
    });
  });
});
