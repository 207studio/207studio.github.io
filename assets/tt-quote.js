(function () {
  var root = document.querySelector("[data-qt]");
  if (!root) return;

  var isKo = document.documentElement.lang === "ko";
  var PLANS = {
    "starter-year": {
      nameKo: "또렷 상용 엔진 Starter (연간 · 2개월 할인)",
      nameEn: "Ttoryeot Commercial Engine Starter (Annual, 2 months off)",
      specKo: "프로덕션 서버 1대 (8 vCPU 이하) · RAG JSON/Markdown · PDF/PNG · Python/Node SDK · C ABI v1 · AGPL 면제",
      specEn: "1 production server (up to 8 vCPU), RAG JSON/Markdown, PDF/PNG, Python/Node SDK, C ABI v1, AGPL exemption",
      unitKrw: 190000,
      custom: false,
      unitLabelKo: "식/년",
      unitLabelEn: "yr"
    },
    "starter-month": {
      nameKo: "또렷 상용 엔진 Starter (월간)",
      nameEn: "Ttoryeot Commercial Engine Starter (Monthly)",
      specKo: "프로덕션 서버 1대 (8 vCPU 이하) · RAG JSON/Markdown · PDF/PNG · Python/Node SDK · C ABI v1 · AGPL 면제",
      specEn: "1 production server (up to 8 vCPU), RAG JSON/Markdown, PDF/PNG, Python/Node SDK, C ABI v1, AGPL exemption",
      unitKrw: 19000,
      custom: false,
      unitLabelKo: "식/월",
      unitLabelEn: "mo"
    },
    "business-year": {
      nameKo: "또렷 상용 엔진 Business (연간 · 2개월 할인)",
      nameEn: "Ttoryeot Commercial Engine Business (Annual, 2 months off)",
      specKo: "프로덕션 서버 4대 (32 vCPU 이하) · Starter 전 기능 + HWP 5/HWPX/HML 치환 API(/v1/fill) · 우선 지원",
      specEn: "4 production servers (up to 32 vCPU), Starter + HWP 5/HWPX/HML fill API (/v1/fill), priority support",
      unitKrw: 990000,
      custom: false,
      unitLabelKo: "식/년",
      unitLabelEn: "yr"
    },
    "business-month": {
      nameKo: "또렷 상용 엔진 Business (월간)",
      nameEn: "Ttoryeot Commercial Engine Business (Monthly)",
      specKo: "프로덕션 서버 4대 (32 vCPU 이하) · Starter 전 기능 + HWP 5/HWPX/HML 치환 API(/v1/fill) · 우선 지원",
      specEn: "4 production servers (up to 32 vCPU), Starter + HWP 5/HWPX/HML fill API (/v1/fill), priority support",
      unitKrw: 99000,
      custom: false,
      unitLabelKo: "식/월",
      unitLabelEn: "mo"
    },
    "evaluation": {
      nameKo: "또렷 상용 엔진 Evaluation (30일 무료 평가키)",
      nameEn: "Ttoryeot Commercial Engine Evaluation (30-day free trial key)",
      specKo: "비운영 환경 · Docker 서버 · SDK · 구조화 추출 · 치환 API 전 기능 평가",
      specEn: "Non-production evaluation of full Docker server, SDKs, structured extraction, and fill API",
      unitKrw: 0,
      custom: false,
      unitLabelKo: "건",
      unitLabelEn: "key"
    },
    "enterprise": {
      nameKo: "또렷 상용 엔진 Enterprise / SI / OEM",
      nameEn: "Ttoryeot Commercial Engine Enterprise / SI / OEM",
      specKo: "단일 법인 무제한 배포 · 폐쇄망 오프라인 설치팩 · SI 납품 · 제품 내장 재배포(OEM) · 소스 에스크로 · LTS",
      specEn: "Unlimited deployment, air-gapped offline pack, SI delivery, OEM redistribution, source escrow, LTS",
      unitKrw: null,
      custom: true,
      unitLabelKo: "식",
      unitLabelEn: "contract"
    }
  };

  var planEl = root.querySelector("#qt-plan");
  var qtyEl = root.querySelector("#qt-qty");
  var orgEl = root.querySelector("#qt-org");
  var bizEl = root.querySelector("#qt-biz");
  var contactEl = root.querySelector("#qt-contact");
  var emailEl = root.querySelector("#qt-email");
  var noteEl = root.querySelector("#qt-note");

  var quoteNoEl = root.querySelector("[data-qt-no]");
  var issueDateEl = root.querySelector("[data-qt-date]");
  var buyerOrgEl = root.querySelector("[data-qt-buyer-org]");
  var buyerBizEl = root.querySelector("[data-qt-buyer-biz]");
  var buyerContactEl = root.querySelector("[data-qt-buyer-contact]");
  var itemNameEl = root.querySelector("[data-qt-item-name]");
  var itemSpecEl = root.querySelector("[data-qt-item-spec]");
  var itemQtyEl = root.querySelector("[data-qt-item-qty]");
  var itemUnitEl = root.querySelector("[data-qt-item-unit]");
  var itemSupplyEl = root.querySelector("[data-qt-item-supply]");
  var supplyTotalEl = root.querySelector("[data-qt-supply]");
  var vatTotalEl = root.querySelector("[data-qt-vat]");
  var grandTotalEl = root.querySelector("[data-qt-grand]");
  var memoRowEl = root.querySelector("[data-qt-memo-row]");
  var memoTextEl = root.querySelector("[data-qt-memo-text]");
  var mailBtn = root.querySelector("[data-qt-mail]");
  var printBtn = root.querySelector("[data-qt-print]");
  var copyBtn = root.querySelector("[data-qt-copy]");
  var statusEl = root.querySelector("[data-qt-status]");

  var now = new Date();
  var pad = function (n) { return String(n).padStart(2, "0"); };
  var isoDate = now.getFullYear() + "-" + pad(now.getMonth() + 1) + "-" + pad(now.getDate());
  var randCode = String((now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds()) % 9000 + 1000);
  var quoteNo = "TT-" + now.getFullYear() + pad(now.getMonth() + 1) + pad(now.getDate()) + "-" + randCode;

  var fmtKrw = function (amount) {
    if (isKo) return amount.toLocaleString("ko-KR") + "원";
    return "KRW " + amount.toLocaleString("en-US");
  };

  var params = new URLSearchParams(window.location.search);
  var initialPlan = params.get("plan");
  if (initialPlan && Object.prototype.hasOwnProperty.call(PLANS, initialPlan)) {
    planEl.value = initialPlan;
  }

  var currentSummary = "";

  var render = function () {
    var plan = PLANS[planEl.value] || PLANS["starter-year"];
    var rawQty = parseInt(qtyEl.value, 10);
    var qty = Number.isFinite(rawQty) ? Math.min(50, Math.max(1, rawQty)) : 1;
    if (planEl.value === "evaluation") qty = 1;

    var org = (orgEl.value || "").trim();
    var biz = (bizEl.value || "").trim();
    var contact = (contactEl.value || "").trim();
    var email = (emailEl.value || "").trim();
    var note = (noteEl.value || "").trim();

    quoteNoEl.textContent = quoteNo;
    issueDateEl.textContent = isoDate;
    buyerOrgEl.textContent = org || (isKo ? "귀사 (미입력)" : "Your organization");
    buyerBizEl.textContent = biz || (isKo ? "세금계산서 발행 시 입력" : "Provided upon invoicing");
    buyerContactEl.textContent = [contact, email].filter(Boolean).join(" / ") || (isKo ? "담당자 미입력" : "Contact not entered");

    var name = isKo ? plan.nameKo : plan.nameEn;
    var spec = isKo ? plan.specKo : plan.specEn;
    var unitLabel = isKo ? plan.unitLabelKo : plan.unitLabelEn;

    itemNameEl.textContent = name;
    itemSpecEl.textContent = spec;
    itemQtyEl.textContent = qty + " " + unitLabel;

    var supplyText, vatText, grandText, unitText;
    if (plan.custom) {
      unitText = isKo ? "별도 협의" : "Custom";
      supplyText = unitText;
      vatText = isKo ? "별도 (10%)" : "10% VAT excl.";
      grandText = unitText;
    } else {
      var supply = plan.unitKrw * qty;
      var vat = Math.round(supply * 0.1);
      var grand = supply + vat;
      unitText = fmtKrw(plan.unitKrw);
      supplyText = fmtKrw(supply);
      vatText = fmtKrw(vat);
      grandText = fmtKrw(grand);
    }

    itemUnitEl.textContent = unitText;
    itemSupplyEl.textContent = supplyText;
    supplyTotalEl.textContent = supplyText;
    vatTotalEl.textContent = vatText;
    grandTotalEl.textContent = grandText;

    if (note) {
      memoRowEl.hidden = false;
      memoTextEl.textContent = note;
    } else {
      memoRowEl.hidden = true;
      memoTextEl.textContent = "";
    }

    var lines = isKo ? [
      "[또렷 상용 엔진 세금계산서 · 라이선스 신청]",
      "견적번호: " + quoteNo,
      "발행일자: " + isoDate,
      "선택 플랜: " + name,
      "수량: " + qty + " " + unitLabel,
      "공급가액: " + supplyText,
      "부가세(10%): " + vatText,
      "합계금액(VAT 포함): " + grandText,
      "",
      "회사/기관명: " + (org || "(입력해 주세요)"),
      "사업자등록번호: " + (biz || "(세금계산서 발행 시 입력)"),
      "담당자명: " + (contact || "(입력해 주세요)"),
      "수령 이메일: " + (email || "(입력해 주세요)"),
      "요청 메모: " + (note || "없음"),
      "",
      "※ 회신 시 207스튜디오 사업자등록증 사본과 입금 계좌 안내를 함께 전달해 주세요."
    ] : [
      "[Ttoryeot Commercial Engine — Invoice / Evaluation Request]",
      "Quote No.: " + quoteNo,
      "Issue Date: " + isoDate,
      "Plan: " + name,
      "Quantity: " + qty + " " + unitLabel,
      "Subtotal (excl. VAT): " + supplyText,
      "VAT (10%): " + vatText,
      "Total (incl. VAT): " + grandText,
      "",
      "Organization: " + (org || "(please fill)"),
      "Business Reg. No.: " + (biz || "(if tax invoice needed)"),
      "Contact Name: " + (contact || "(please fill)"),
      "Contact Email: " + (email || "(please fill)"),
      "Notes: " + (note || "None"),
      "",
      "Please reply with 207 Studio business registration and bank transfer details."
    ];

    currentSummary = lines.join("\n");
    var subject = isKo
      ? "[또렷 상용] 견적·세금계산서 신청 (" + quoteNo + ")"
      : "[Ttoryeot Commercial] Quote & Invoice Request (" + quoteNo + ")";
    mailBtn.setAttribute(
      "href",
      "mailto:support@207studio.dev?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(currentSummary)
    );
  };

  [planEl, qtyEl, orgEl, bizEl, contactEl, emailEl, noteEl].forEach(function (el) {
    el.addEventListener("input", render);
    el.addEventListener("change", render);
  });

  if (printBtn) {
    printBtn.addEventListener("click", function () {
      window.print();
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener("click", function () {
      var done = function () {
        statusEl.textContent = isKo
          ? "신청 내용을 복사했습니다. 메일이나 사내 품의서에 그대로 붙여넣어 주세요."
          : "Request summary copied. Paste it into your email or approval form.";
      };
      var fail = function () {
        statusEl.textContent = isKo
          ? "클립보드 복사가 제한되어 있습니다. 위 메일 신청 버튼을 이용해 주세요."
          : "Clipboard access was blocked. Use the email button above instead.";
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(currentSummary).then(done, fail);
      } else {
        fail();
      }
    });
  }

  render();
})();
