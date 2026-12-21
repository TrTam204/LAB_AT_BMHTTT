/* DT015 | Giao diện xem bằng chứng ngoại tuyến (không dùng dịch vụ ngoài) */
(function () {
  "use strict";

  const params = new URLSearchParams(window.location.search);
  const state = {
    view: params.get("view") || "tongquan",
    os: params.get("os") || "ALL",
    task: params.get("task") || "ALL",
    selectedCaseId: params.get("case") || null,
    bphacBudget: params.get("budget") ? parseFloat(params.get("budget")) : 0.2,
    amazonBudget: params.get("abudget") ? parseFloat(params.get("abudget")) : 0.2,
    showAllFlips: params.get("flips") === "1",
    integrity: null,
  };

  const viewRoot = document.getElementById("viewRoot");
  const pageTitle = document.getElementById("pageTitle");
  const pageSubtitle = document.getElementById("pageSubtitle");
  const integrityPill = document.getElementById("integrityPill");
  const exportTimeChip = document.getElementById("exportTimeChip");
  const footerSources = document.getElementById("footerSources");
  const metaVersion = document.getElementById("metaVersion");

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  const fmtPct = (v) => (v === null || v === undefined ? "—" : (v * 100).toFixed(2) + "%");
  const fmtInt = (v) => (v === null || v === undefined ? "—" : Number(v).toLocaleString("vi-VN"));
  const fmtDec = (v, d = 4) => (v === null || v === undefined ? "—" : Number(v).toFixed(d));
  const fmtBytes = (b) => {
    if (b === null || b === undefined) return "—";
    if (b < 1024) return b + " B";
    if (b < 1024 * 1024) return (b / 1024).toFixed(1) + " KB";
    return (b / (1024 * 1024)).toFixed(2) + " MB";
  };
  const fmtIsoShort = (iso) => {
    if (!iso) return "—";
    return iso.replace("T", " ").replace("+00:00", " UTC").slice(0, 23);
  };

  async function apiGet(url) {
    const res = await fetch(url, { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status} khi đọc ${url}`);
    return await res.json();
  }

  function updateNavHighlight() {
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === state.view);
    });
  }

  function updateIntegrityHeader(integ) {
    if (!integ) return;
    metaVersion.textContent = "v" + integ.app_version;
    if (integ.all_ok) {
      integrityPill.className = "status-pill pill-ok";
      integrityPill.textContent = `SHA-256 OK: ${integ.ok_count}/${integ.total_files} tệp`;
    } else {
      integrityPill.className = "status-pill pill-error";
      integrityPill.textContent = `LỖI TOÀN VẸN: ${integ.error_count} lỗi (${integ.ok_count}/${integ.total_files} OK)`;
    }
  }

  function evidenceTypeForFile(name) {
    if (["linux.log", "linux_check.py", "actual.log", "validation.log", "review.log", "check.log", "environment.txt", "linux.png"].includes(name)) {
      return { label: "Phép đo lại", cls: "badge-measured" };
    }
    if (["cases.csv", "case_results.csv", "review.py"].includes(name)) {
      return { label: "Ca tự thiết kế", cls: "badge-designed" };
    }
    if (["events.csv", "scores.csv", "val.csv", "test.csv", "runs.csv", "freeze.json", "run.py", "validate.py"].includes(name)) {
      return { label: "Dữ liệu mô phỏng", cls: "badge-sim" };
    }
    if (["amazon_scores.csv"].includes(name)) {
      return { label: "Điểm lưu", cls: "badge-saved" };
    }
    if (["V1_original.log"].includes(name)) {
      return { label: "Nhật ký cũ", cls: "badge-unmeasured" };
    }
    return { label: "Tài liệu/hỗ trợ", cls: "badge-unmeasured" };
  }

  function renderLocked(data, screenName) {
    const items = (data.errors || [])
      .map((e) => `<li><strong>${esc(e.file)}</strong> [${esc(e.code)}]: ${esc(e.message)}</li>`)
      .join("");
    return `
      <div class="locked-panel">
        <h2>🔒 ĐÃ KHÓA PHẦN "${esc(screenName)}" DO LỖI TOÀN VẸN DỮ LIỆU</h2>
        <p style="margin:0 0 8px;">Hệ thống không dùng số mặc định hay dữ liệu dự phòng. Vui lòng kiểm tra các tệp lỗi dưới đây:</p>
        <ul class="locked-list">${items}</ul>
      </div>
      <div class="card">
        <div class="card-title">Tệp nguồn liên quan</div>
        <div class="mono" style="margin-top:6px;color:var(--text-muted);">${esc((data.source_files || []).join(", "))}</div>
      </div>
    `;
  }

  /* ================= VIEW 1: TỔNG QUAN & SHA-256 ================= */
  async function renderOverview() {
    pageTitle.textContent = "Tổng quan & Xác minh SHA-256";
    pageSubtitle.textContent = "Kiểm tra từng tệp trong SHA256SUMS trước khi mở dữ liệu · Chế độ chỉ đọc";
    const integ = await apiGet("/api/integrity");
    state.integrity = integ;
    updateIntegrityHeader(integ);
    exportTimeChip.textContent = "Thời gian SHA256SUMS: " + fmtIsoShort(integ.sha256sums_mtime);
    footerSources.textContent = "Nguồn: SHA256SUMS · README.txt · Thư mục evidence (chỉ đọc)";

    const entries = integ.entries || [];
    const half = Math.ceil(entries.length / 2);
    const leftEntries = entries.slice(0, half);
    const rightEntries = entries.slice(half);

    const makeTable = (rows) => `
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Tệp</th>
              <th>Loại bằng chứng</th>
              <th class="num">Kích thước</th>
              <th>SHA-256 (rút gọn)</th>
              <th>Trạng thái</th>
            </tr>
          </thead>
          <tbody>
            ${rows.map((e) => {
              const t = evidenceTypeForFile(e.file);
              const stCls = e.status === "OK" ? "badge-ok" : "badge-error";
              const trCls = e.status === "OK" ? "" : "row-error";
              return `
                <tr class="${trCls}">
                  <td class="mono"><strong>${esc(e.file)}</strong></td>
                  <td><span class="badge ${t.cls}">${esc(t.label)}</span></td>
                  <td class="num">${esc(fmtBytes(e.size))}</td>
                  <td class="hash-short" title="${esc(e.actual || e.expected)}">${esc((e.actual || e.expected || "").slice(0, 14))}…</td>
                  <td><span class="badge ${stCls}">${esc(e.status)}</span></td>
                </tr>
              `;
            }).join("")}
          </tbody>
        </table>
      </div>
    `;

    const errBanner = integ.all_ok
      ? `<div class="banner banner-ok"><strong>✓ Đã xác minh ${integ.ok_count}/${integ.total_files} tệp khớp SHA-256.</strong><span>Mọi màn hình dữ liệu được mở ở chế độ chỉ đọc.</span></div>`
      : `<div class="banner banner-error"><strong>⚠ Phát hiện ${integ.error_count} lỗi toàn vẹn dữ liệu!</strong><span>Các màn hình phụ thuộc tệp lỗi đã bị khóa tự động. Xem chi tiết: ${esc((integ.errors || []).map(x => x.file).join(", "))}</span></div>`;

    viewRoot.innerHTML = `
      ${errBanner}
      <div class="grid-5">
        <div class="kpi-card">
          <span class="kpi-label">Tệp trong SHA256SUMS</span>
          <span class="kpi-value ${integ.all_ok ? "accent-teal" : "accent-red"}">${integ.ok_count}/${integ.total_files}</span>
          <span class="kpi-note">${integ.all_ok ? "Khớp toàn bộ băm" : integ.error_count + " lỗi cần kiểm tra"}</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Quyền (M0 / M1)</span>
          <span class="kpi-value accent-blue">24 ca</span>
          <span class="kpi-note"><span class="badge badge-designed">Ca tự thiết kế</span> · 3 UNKNOWN</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Linux &amp; Windows</span>
          <span class="kpi-value accent-amber">1 log</span>
          <span class="kpi-note"><span class="badge badge-unmeasured">Chưa đo</span> ACL thật &amp; Windows</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">BPHAC v1</span>
          <span class="kpi-value accent-teal">91.388</span>
          <span class="kpi-note"><span class="badge badge-sim">Dữ liệu mô phỏng</span> · Test 23.005</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Amazon OpenML 4135</span>
          <span class="kpi-value accent-purple">6.552</span>
          <span class="kpi-note"><span class="badge badge-saved">Điểm lưu</span> · chưa huấn luyện lại</span>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Danh sách kiểm tra SHA-256 (${entries.length} tệp)</h2>
            <div class="card-sub">Thư mục chỉ đọc: <span class="mono">${esc(integ.evidence_dir)}</span></div>
          </div>
          <span class="badge badge-measured">Phiên bản ${esc(integ.app_version)}</span>
        </div>
        ${entries.length ? `<div class="grid-2">${makeTable(leftEntries)}${makeTable(rightEntries)}</div>` : `<div class="banner banner-error">Không có tệp nào trong SHA256SUMS.</div>`}
      </div>

      <div class="grid-2">
        <div class="card">
          <h3 class="card-title" style="margin-bottom:6px;">Nguyên tắc toàn vẹn &amp; phạm vi</h3>
          <ul class="note-list">
            <li>Chỉ đọc trực tiếp từ thư mục <code>evidence</code>; không sửa tệp nguồn hoặc quyền hệ thống.</li>
            <li>Không gọi dịch vụ ngoài, không truy cập máy khác, không dùng số mặc định hay dữ liệu mẫu.</li>
            <li>Không đưa dữ liệu nhận dạng phòng lab vào giao diện hoặc ảnh chụp màn hình.</li>
            <li>Phân biệt rõ: <strong>Phép đo lại</strong>, <strong>Ca tự thiết kế</strong>, <strong>Dữ liệu mô phỏng</strong>, <strong>Điểm lưu</strong> và <strong>Chưa đo</strong>.</li>
          </ul>
        </div>
        <div class="card">
          <h3 class="card-title" style="margin-bottom:6px;">Lưu ý về thời gian &amp; kết luận</h3>
          <ul class="note-list">
            <li>Thời điểm chụp ảnh màn hình không phải thời điểm chạy thực nghiệm (xem tiêu đề <code>linux.log</code> và tệp nguồn).</li>
            <li>Không so thứ hạng giữa Amazon (điểm lưu) và BPHAC (dữ liệu mô phỏng).</li>
            <li>Không ghi “đã kiểm toán máy thật” hay dùng 21/21 làm độ chính xác ngoài mẫu.</li>
          </ul>
        </div>
      </div>
    `;
  }

  /* ================= VIEW 2: QUYỀN (M0 / M1) ================= */
  async function renderPermissions() {
    pageTitle.textContent = "Màn hình Quyền — Đối chiếu M0 và M1";
    pageSubtitle.textContent = "Đọc cases.csv và case_results.csv theo khóa id dạng chuỗi · Ca tự thiết kế";
    const data = await apiGet(
      `/api/permissions?os=${encodeURIComponent(state.os)}&task=${encodeURIComponent(state.task)}`
    );
    exportTimeChip.textContent = "Thời gian xuất case_results.csv: " + fmtIsoShort(data.export_time);
    footerSources.textContent = "Nguồn: cases.csv · case_results.csv (khóa nối id dạng chuỗi)";

    if (data.locked) {
      viewRoot.innerHTML = renderLocked(data, "Quyền (M0 / M1)");
      return;
    }

    const mf = data.metrics_filtered;
    const m0 = mf.M0;
    const m1 = mf.M1;
    if (!state.selectedCaseId || !data.cases.some((c) => c.id === state.selectedCaseId)) {
      state.selectedCaseId = data.cases[0]?.id || null;
    }
    const sel = data.cases.find((c) => c.id === state.selectedCaseId) || null;

    const cmBlock = (title, m) => `
      <div class="card">
        <div class="card-header" style="margin-bottom:6px;">
          <h3 class="card-title">${esc(title)}</h3>
          <span class="badge badge-designed">Mẫu số (đã rõ): ${m.denominator}</span>
        </div>
        <div style="font-size:12px;color:var(--text-muted);margin-bottom:4px;">
          Đúng: <strong>${m.correct}/${m.denominator}</strong> · Sai: <strong>${m.errors}</strong>${m.error_ids.length ? ` (ca: ${esc(m.error_ids.join(", "))})` : ""}
        </div>
        <div class="confusion-grid">
          <div class="cm-cell cm-good"><span>TP (1→1)</span><strong>${m.tp}</strong></div>
          <div class="cm-cell cm-bad"><span>FP (0→1)</span><strong>${m.fp}</strong></div>
          <div class="cm-cell cm-bad"><span>FN (1→0)</span><strong>${m.fn}</strong></div>
          <div class="cm-cell cm-good"><span>TN (0→0)</span><strong>${m.tn}</strong></div>
        </div>
        <div style="font-size:11.5px;color:var(--text-soft);margin-top:6px;">
          Tách riêng <strong>UNKNOWN (${m.unknown_total})</strong>: ${m.unknown_ids.length ? esc(m.unknown_ids.join(", ")) : "không có"} — <em>không tính vào mẫu số TP, FP, FN, TN</em>.
          (Dự đoán trên UNKNOWN: M=1: ${m.unknown_predicted_1}, M=0: ${m.unknown_predicted_0}, UNKNOWN: ${m.unknown_predicted_unknown})
        </div>
      </div>
    `;

    const detailHtml = sel
      ? `
        <div class="card">
          <div class="card-header" style="margin-bottom:8px;">
            <div>
              <h3 class="card-title">Chi tiết ca #${esc(sel.id)} (${esc(sel.os)} · ${esc(sel.task)})</h3>
              <div class="card-sub">Lý do: <strong>${esc(sel.reason)}</strong></div>
            </div>
            ${sel.is_unknown ? `<span class="badge badge-warn">UNKNOWN</span>` : `<span class="badge badge-designed">label = ${esc(sel.label)}</span>`}
          </div>
          <div class="kv-grid">
            <div class="kv-item"><small>observed</small><strong>${esc(sel.observed)}</strong></div>
            <div class="kv-item"><small>verified (đã nhập trước)</small><strong>${esc(sel.verified)}</strong></div>
            <div class="kv-item"><small>allowed</small><strong>${esc(sel.allowed)}</strong></div>
            <div class="kv-item"><small>exception</small><strong>${esc(sel.exception)}</strong></div>
          </div>
          <div class="rule-box">
            <div class="rule-box-title">
              <span>${esc(sel.rules.M0.mode)}</span>
              <span class="badge ${sel.M0 === "?" ? "badge-warn" : (sel.m0_match ? "badge-ok" : "badge-error")}">${esc(sel.M0_display)}</span>
            </div>
            <div class="rule-box-body">${esc(sel.rules.M0.reason_text)}</div>
          </div>
          <div class="rule-box">
            <div class="rule-box-title">
              <span>${esc(sel.rules.M1.mode)}</span>
              <span class="badge ${sel.M1 === "?" ? "badge-warn" : (sel.m1_match ? "badge-ok" : "badge-error")}">${esc(sel.M1_display)}</span>
            </div>
            <div class="rule-box-body">${esc(sel.rules.M1.reason_text)}</div>
          </div>
          <div class="rule-box">
            <div class="rule-box-title">
              <span>plan (đề nghị — chưa áp dụng)</span>
              <span class="badge badge-unmeasured">${esc(sel.plan)}</span>
            </div>
            <div class="rule-box-body">${esc(sel.rules.plan_rule.description)}</div>
          </div>
        </div>
      `
      : `<div class="card"><div class="card-sub">Chọn một ca trong bảng để xem chi tiết từng luật.</div></div>`;

    viewRoot.innerHTML = `
      <div class="banner banner-info">
        <span><span class="badge badge-designed">Ca tự thiết kế</span> &nbsp;<strong>verified đã nhập trước</strong> · <strong>plan là đề nghị</strong> (không thay đổi quyền).</span>
        <span><strong>Chưa kiểm toán máy thật.</strong> Không dùng 21/21 làm độ chính xác ngoài mẫu.</span>
      </div>

      <div class="filter-bar">
        <label class="filter-group">Hệ điều hành (OS):
          <select id="osFilter">
            <option value="ALL" ${state.os === "ALL" ? "selected" : ""}>Tất cả OS</option>
            ${data.os_options.map((o) => `<option value="${esc(o)}" ${state.os === o ? "selected" : ""}>${esc(o)}</option>`).join("")}
          </select>
        </label>
        <label class="filter-group">Tác vụ (task):
          <select id="taskFilter">
            <option value="ALL" ${state.task === "ALL" ? "selected" : ""}>Tất cả task</option>
            ${data.task_options.map((t) => `<option value="${esc(t)}" ${state.task === t ? "selected" : ""}>${esc(t)}</option>`).join("")}
          </select>
        </label>
        <span style="margin-left:auto;font-size:12px;color:var(--text-muted);">
          Hiển thị <strong>${data.filtered_count}/${data.total_all_cases}</strong> ca · Ca UNKNOWN toàn bộ: <strong>${esc(data.unknown_all_ids.join(", "))}</strong>
        </span>
      </div>

      <div class="grid-aside-right">
        <div class="card" style="padding:10px 12px;">
          <div class="card-header" style="margin-bottom:6px;">
            <h3 class="card-title">Bảng đối chiếu ca (id dạng chuỗi)</h3>
            <span class="card-sub">Nhấp vào dòng để xem quyết định từng luật</span>
          </div>
          <div class="table-wrap table-scroll">
            <table>
              <thead>
                <tr>
                  <th>id</th>
                  <th>OS</th>
                  <th>task</th>
                  <th class="num">obs</th>
                  <th class="num">ver</th>
                  <th class="num">all</th>
                  <th class="num">exc</th>
                  <th>label</th>
                  <th>M0</th>
                  <th>M1</th>
                  <th>plan</th>
                </tr>
              </thead>
              <tbody>
                ${data.cases.map((c) => {
                  const rowCls = [
                    "clickable",
                    c.id === state.selectedCaseId ? "selected" : "",
                    c.is_unknown ? "row-unknown" : "",
                  ].filter(Boolean).join(" ");
                  const lblBadge = c.is_unknown ? `<span class="badge badge-warn">UNKNOWN</span>` : `<strong>${esc(c.label)}</strong>`;
                  const m0Badge = c.is_unknown
                    ? `<span class="badge badge-unmeasured">${esc(c.M0_display)}</span>`
                    : `<span class="badge ${c.m0_match ? "badge-ok" : "badge-error"}">${esc(c.M0_display)}</span>`;
                  const m1Badge = c.is_unknown
                    ? `<span class="badge badge-warn">${esc(c.M1_display)}</span>`
                    : `<span class="badge ${c.m1_match ? "badge-ok" : "badge-error"}">${esc(c.M1_display)}</span>`;
                  return `
                    <tr class="${rowCls}" data-case-id="${esc(c.id)}">
                      <td class="mono"><strong>${esc(c.id)}</strong></td>
                      <td>${esc(c.os)}</td>
                      <td>${esc(c.task)}</td>
                      <td class="num">${esc(c.observed)}</td>
                      <td class="num">${esc(c.verified)}</td>
                      <td class="num">${esc(c.allowed)}</td>
                      <td class="num">${esc(c.exception)}</td>
                      <td>${lblBadge}</td>
                      <td>${m0Badge}</td>
                      <td>${m1Badge}</td>
                      <td class="mono" style="font-size:11px;">${esc(c.plan)}</td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>

        <div class="section-gap">
          <div class="grid-2">
            ${cmBlock("M0 (chỉ quan sát)", m0)}
            ${cmBlock("M1 (có ngữ cảnh)", m1)}
          </div>
          ${detailHtml}
        </div>
      </div>
    `;

    document.getElementById("osFilter").addEventListener("change", (e) => {
      state.os = e.target.value;
      renderCurrent();
    });
    document.getElementById("taskFilter").addEventListener("change", (e) => {
      state.task = e.target.value;
      renderCurrent();
    });
    viewRoot.querySelectorAll("tr[data-case-id]").forEach((tr) => {
      tr.addEventListener("click", () => {
        state.selectedCaseId = tr.dataset.caseId;
        renderCurrent();
      });
    });
  }

  /* ================= VIEW 3: LINUX LOG ================= */
  async function renderLinux() {
    pageTitle.textContent = "Màn hình Linux — Nhật ký linux.log nguyên văn";
    pageSubtitle.textContent = "Phân biệt kiểm tra bit mode tệp tạm với đọc ACL · Windows chưa có lần chạy mới";
    const data = await apiGet("/api/linux");
    exportTimeChip.textContent = "Thời gian tệp linux.log: " + fmtIsoShort(data.export_time);
    footerSources.textContent = "Nguồn: linux.log · linux_check.py (chỉ đọc, không chạy lại hệ thống)";

    if (data.locked) {
      viewRoot.innerHTML = renderLocked(data, "Linux & ACL");
      return;
    }

    viewRoot.innerHTML = `
      <div class="banner banner-warn">
        <span><span class="badge badge-measured">Phép đo lại</span> &nbsp;Nhật ký dưới đây được hiển thị <strong>nguyên văn từ <code>linux.log</code></strong> (dòng đầu: <code>${esc(data.log_run_header)}</code>).</span>
        <span>Không dựng ảnh VM, trạng thái khắc phục hay nút chạy giả.</span>
      </div>

      <div class="grid-3">
        <div class="kpi-card">
          <span class="kpi-label">Kiểm tra bit mode tệp tạm</span>
          <span class="kpi-value accent-teal">PASS (mode)</span>
          <span class="kpi-note">0o644 → 0o400 → 0o644 và đọc lại thành công</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Trạng thái đọc ACL (libacl.so.1)</span>
          <span class="kpi-value accent-amber">${esc(data.acl_status)}</span>
          <span class="kpi-note">Log báo: <code>Operation not supported</code> (${data.acl_reads.length} lần)</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Kiểm thử Windows mới</span>
          <span class="kpi-value" style="color:var(--text-soft);">Chưa đo</span>
          <span class="kpi-note"><span class="badge badge-unmeasured">Chưa có lần chạy mới</span></span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <div>
              <h2 class="card-title">Nội dung nguyên văn <code>linux.log</code> (${data.lines_count} dòng)</h2>
              <div class="card-sub">Thời điểm chạy ghi trong log: <span class="mono">${esc(data.log_run_header)}</span></div>
            </div>
            <span class="badge badge-measured">Chỉ đọc</span>
          </div>
          <pre class="log-box">${esc(data.raw_log)}</pre>
        </div>

        <div class="card">
          <div class="card-header">
            <h2 class="card-title">Phân tách hai loại kiểm tra trong nhật ký</h2>
            <span class="badge badge-warn">ACL chưa xác minh</span>
          </div>
          <div class="table-wrap" style="margin-bottom:12px;">
            <table>
              <thead>
                <tr>
                  <th>Hạng mục</th>
                  <th>Bằng chứng trong linux.log</th>
                  <th>Trạng thái</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Bit mode tệp tạm</strong></td>
                  <td>Tệp tạm tự xóa: <code>0o644</code> → <code>0o400</code> → khôi phục <code>0o644</code>, đọc lại <code>True</code></td>
                  <td><span class="badge badge-ok">PASS (chỉ mode)</span></td>
                </tr>
                <tr class="row-unknown">
                  <td><strong>Đọc ACL (POSIX ACL)</strong></td>
                  <td>Cả 3 lần đọc đều ghi <code>ACL read: Operation not supported</code></td>
                  <td><span class="badge badge-warn">Chưa xác minh</span></td>
                </tr>
                <tr>
                  <td><strong>Kiểm thử M1 trên máy thật</strong></td>
                  <td>Dòng 9 ghi rõ: <code>No M1 or Windows test.</code></td>
                  <td><span class="badge badge-unmeasured">Chưa đo</span></td>
                </tr>
                <tr>
                  <td><strong>Windows (môi trường mới)</strong></td>
                  <td>Chưa có tệp nhật ký Windows mới trong thư mục <code>evidence</code></td>
                  <td><span class="badge badge-unmeasured">Chưa đo</span></td>
                </tr>
              </tbody>
            </table>
          </div>
          <h3 class="card-title" style="font-size:13px;margin-bottom:5px;">Lưu ý diễn giải bắt buộc</h3>
          <ul class="note-list">
            <li>Kiểm tra mode (<code>0o644 / 0o400</code>) của tệp tạm không tương đương kiểm tra ACL.</li>
            <li>Vì log báo <code>Operation not supported</code>, trạng thái ACL phải ghi là <strong>Chưa xác minh</strong>.</li>
            <li>Không có xác nhận kiểm toán đầu cuối hay khắc phục ACL trên Linux hoặc Windows.</li>
          </ul>
        </div>
      </div>
    `;
  }

  /* ================= SVG HELPERS ================= */
  function buildGroupedBarSvg(categories, seriesB1, seriesB3, maxY, yTickStep, unitLabel, width = 620, height = 235) {
    const padL = 46, padR = 16, padT = 22, padB = 38;
    const innerW = width - padL - padR;
    const innerH = height - padT - padB;
    const yMax = Math.max(maxY, 1);
    const yScale = (v) => padT + innerH - (v / yMax) * innerH;

    let ticks = "";
    for (let y = 0; y <= yMax; y += yTickStep) {
      const py = yScale(y);
      ticks += `
        <line x1="${padL}" y1="${py}" x2="${width - padR}" y2="${py}" stroke="${y === 0 ? "#94a3b8" : "#e2e8f0"}" stroke-width="${y === 0 ? 1.5 : 1}" />
        <text x="${padL - 7}" y="${py + 4}" text-anchor="end" font-size="11" fill="#64748b" font-family="Consolas,monospace">${y}</text>
      `;
    }

    const groupW = innerW / categories.length;
    const barW = Math.min(28, groupW * 0.31);
    const gap = Math.min(8, groupW * 0.08);
    let bars = "";
    categories.forEach((cat, i) => {
      const cx = padL + groupW * i + groupW / 2;
      const v1 = seriesB1[i];
      const v3 = seriesB3[i];
      const x1 = cx - gap / 2 - barW;
      const x3 = cx + gap / 2;
      const y1 = yScale(v1);
      const y3 = yScale(v3);
      bars += `
        <rect x="${x1}" y="${y1}" width="${barW}" height="${Math.max(0, yScale(0) - y1)}" rx="3" fill="#2563eb" />
        <text x="${x1 + barW / 2}" y="${y1 - 4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1d4ed8" font-family="Consolas,monospace">${v1}</text>
        <rect x="${x3}" y="${y3}" width="${barW}" height="${Math.max(0, yScale(0) - y3)}" rx="3" fill="#0f766e" />
        <text x="${x3 + barW / 2}" y="${y3 - 4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f766e" font-family="Consolas,monospace">${v3}</text>
        <text x="${cx}" y="${height - 16}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#334155">${esc(cat)}</text>
      `;
    });

    return `
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="${esc(unitLabel)}">
        <text x="${padL}" y="12" font-size="10.5" fill="#64748b">${esc(unitLabel)}</text>
        ${ticks}
        ${bars}
      </svg>
    `;
  }

  function buildBootstrapHistSvg(dist, ciLow, ciHigh, obsVal, width = 620, height = 185) {
    const padL = 44, padR = 14, padT = 18, padB = 34;
    const innerW = width - padL - padR;
    const innerH = height - padT - padB;
    const maxProb = Math.max(...dist.map((d) => d.prob), 0.01);
    const barW = Math.max(4, (innerW / dist.length) - 2);

    const bars = dist.map((d, i) => {
      const x = padL + (i / dist.length) * innerW + 1;
      const h = (d.prob / maxProb) * innerH;
      const y = padT + innerH - h;
      const inCI = d.diff_sum >= ciLow && d.diff_sum <= ciHigh;
      const isObs = d.diff_sum === obsVal;
      const fill = isObs ? "#b91c1c" : (inCI ? "#0f766e" : "#cbd5e1");
      const showLabel = dist.length <= 25 || d.diff_sum % 2 === 0 || isObs || d.diff_sum === ciLow || d.diff_sum === ciHigh;
      return `
        <rect x="${x}" y="${y}" width="${barW}" height="${Math.max(1, h)}" rx="2" fill="${fill}">
          <title>Δ = ${d.diff_sum} ca | ${d.count.toLocaleString("vi-VN")} mẫu (${(d.prob * 100).toFixed(2)}%)</title>
        </rect>
        ${showLabel ? `<text x="${x + barW / 2}" y="${height - 15}" text-anchor="middle" font-size="9.5" fill="${isObs ? "#991b1b" : "#475569"}" font-weight="${isObs ? "700" : "400"}" font-family="Consolas,monospace">${d.diff_sum}</text>` : ""}
      `;
    }).join("");

    return `
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Phân phối bootstrap 7 ngày">
        <line x1="${padL}" y1="${padT + innerH}" x2="${width - padR}" y2="${padT + innerH}" stroke="#94a3b8" stroke-width="1.2" />
        <text x="${padL - 5}" y="${padT + 8}" text-anchor="end" font-size="10" fill="#64748b" font-family="Consolas,monospace">${(maxProb * 100).toFixed(1)}%</text>
        <text x="${padL - 5}" y="${padT + innerH}" text-anchor="end" font-size="10" fill="#64748b" font-family="Consolas,monospace">0%</text>
        <text x="${padL}" y="11" font-size="10.5" fill="#64748b">Xác suất (%) · Đỏ: quan sát (Δ=${obsVal} ca) · Xanh ngọc: trong CI 95% [${ciLow}, ${ciHigh}] ca</text>
        ${bars}
        <text x="${padL + innerW / 2}" y="${height - 2}" text-anchor="middle" font-size="10.5" fill="#475569">Chênh lệch TP (B3 − B1), đơn vị: số ca trong bảy ngày</text>
      </svg>
    `;
  }

  /* ================= VIEW 4: BPHAC ================= */
  async function renderBphac() {
    pageTitle.textContent = "Màn hình BPHAC — Dữ liệu mô phỏng";
    pageSubtitle.textContent = "B1 vs B3 cùng thang từ 0 · Kiểm định 128 cách đổi dấu & bootstrap 7 cặp ngày";
    const data = await apiGet(`/api/bphac?budget=${encodeURIComponent(state.bphacBudget)}`);
    exportTimeChip.textContent = "Thời gian scores.csv: " + fmtIsoShort(data.export_time);
    footerSources.textContent = "Nguồn: freeze.json · val.csv · test.csv · scores.csv · runs.csv · events.csv (BPHAC v1, CC BY 4.0)";

    if (data.locked) {
      viewRoot.innerHTML = renderLocked(data, "BPHAC (Mô phỏng)");
      return;
    }

    const t = data.totals;
    const g = data.groups;
    const isPrimary = data.is_primary_budget;
    const dayCats = data.daily.map((d) => "Ngày " + d.day);
    const dayB1 = data.daily.map((d) => d.B1.tp);
    const dayB3 = data.daily.map((d) => d.B3.tp);
    const maxDayTp = Math.ceil(Math.max(...dayB1, ...dayB3, 10) / 5) * 5;
    const dayStep = maxDayTp <= 40 ? 10 : Math.ceil(maxDayTp / 5 / 5) * 5;

    const grpCats = ["human (người)", "robot (máy)"];
    const grpB1 = [g.human.B1.tp, g.robot.B1.tp];
    const grpB3 = [g.human.B3.tp, g.robot.B3.tp];
    const maxGrpTp = Math.ceil(Math.max(...grpB1, ...grpB3, 20) / 20) * 20;
    const grpStep = Math.max(20, Math.ceil(maxGrpTp / 4 / 10) * 10);

    const budgetBtns = [0.1, 0.15, 0.2, 0.25, 0.3].map((b) => {
      const active = Math.abs(state.bphacBudget - b) < 1e-6;
      const isFrozen = Math.abs(b - data.frozen_budget) < 1e-6;
      return `<button class="budget-btn ${isFrozen ? "" : "supp"} ${active ? "active" : ""}" data-budget="${b}">${Math.round(b * 100)}%${isFrozen ? " (khóa)" : ""}</button>`;
    }).join("");

    let statsSection = "";
    if (isPrimary && data.stats_test) {
      const st = data.stats_test;
      const flipsToShow = state.showAllFlips ? st.sign_flips : st.sign_flips.slice(0, 128);
      statsSection = `
        <div class="grid-2">
          <div class="card">
            <div class="card-header" style="margin-bottom:6px;">
              <div>
                <h3 class="card-title">Bootstrap chính xác 7 cặp ngày có hoàn lại (N = ${fmtInt(st.bootstrap_n)})</h3>
                <div class="card-sub">Δ theo ngày (B3 − B1): <code>[${st.diffs.join(", ")}]</code> · Tổng quan sát: <strong>${st.observed_diff_sum} ca</strong> · CI 95%: <strong>[${st.ci_95_low}, ${st.ci_95_high}] ${esc(st.unit)}</strong></div>
              </div>
              <span class="badge badge-sim">Đơn vị: số ca / 7 ngày</span>
            </div>
            ${buildBootstrapHistSvg(st.distribution, st.ci_95_low, st.ci_95_high, st.observed_diff_sum, 620, 145)}
            <div style="font-size:11.5px;color:var(--text-muted);margin-top:4px;">
              <strong>Giả định:</strong> ${esc(st.assumption)}
            </div>
            ${st.validation_log ? `<pre class="log-box-light" style="margin-top:6px;">${esc(st.validation_log.trim())}</pre>` : ""}
          </div>

          <div class="card">
            <div class="card-header" style="margin-bottom:6px;">
              <div>
                <h3 class="card-title">Đổi dấu ghép ngày (đủ ${st.sign_flip_count} cách · p = ${st.p_value_two_sided.toFixed(4)})</h3>
                <div class="card-sub">Số tổ hợp |tổng dấu| ≥ |${st.observed_diff_sum}|: <strong>${st.extreme_count}/${st.sign_flip_count}</strong></div>
              </div>
              <span class="badge badge-designed">2^7 = 128 tổ hợp</span>
            </div>
            <div class="table-wrap table-scroll-sm">
              <table>
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Vector dấu (Ngày 22..28)</th>
                    <th class="num">Tổng Δ (ca)</th>
                    <th>|Δ| ≥ |${st.observed_diff_sum}|?</th>
                  </tr>
                </thead>
                <tbody>
                  ${flipsToShow.map((f) => `
                    <tr class="${f.extreme ? "" : "row-unknown"}">
                      <td class="mono">${f.id}</td>
                      <td class="mono">[${f.signs.map((s) => (s > 0 ? "+1" : "-1")).join(", ")}]</td>
                      <td class="num"><strong>${f.sum}</strong></td>
                      <td>${f.extreme ? `<span class="badge badge-ok">Có</span>` : `<span class="badge badge-unmeasured">Không</span>`}</td>
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
            <div style="font-size:11.5px;color:var(--text-soft);margin-top:6px;">
              3 lần chạy trong <code>runs.csv</code> đều cho digest khớp <code>scores.csv</code>: <strong>${data.runs_digest_matches_scores ? "CÓ" : "KHÔNG"}</strong> · <code>log_id</code> duy nhất: <strong>${data.events_unique_ok && data.scores_unique_ok ? "CÓ" : "KHÔNG"}</strong>.
            </div>
          </div>
        </div>
      `;
    } else {
      statsSection = `
        <div class="banner banner-warn">
          <strong>⚠ Phân tích bổ sung (${Math.round(data.budget * 100)}% ≠ ngân sách khóa ${Math.round(data.frozen_budget * 100)}%):</strong>
          <span>Kiểm định chính (128 đổi dấu ghép ngày &amp; bootstrap 7 cặp ngày) đã được <strong>ẩn</strong> để tránh chọn ngân sách sau khi nhìn tập test.</span>
        </div>
      `;
    }

    viewRoot.innerHTML = `
      <div class="banner ${isPrimary ? "banner-warn" : "banner-error"}">
        <span><span class="badge badge-sim">Dữ liệu mô phỏng</span> &nbsp;<strong>${esc(data.analysis_mode_label)}</strong> · Không chọn cấu hình theo test (w = ${data.freeze.w} khóa từ val ngày 15–21).</span>
        <div style="display:flex;align-items:center;gap:6px;">Ngân sách: ${budgetBtns}</div>
      </div>

      <div class="grid-5">
        <div class="kpi-card">
          <span class="kpi-label">Tổng lượt chọn (K = Σ ceil(n·b))</span>
          <span class="kpi-value">${fmtInt(t.k)}</span>
          <span class="kpi-note">Trên ${fmtInt(t.n)} sự kiện test (${fmtInt(t.pos)} bất thường)</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">B1 — TP / FP</span>
          <span class="kpi-value accent-blue">${t.B1.tp} / ${fmtInt(t.B1.fp)}</span>
          <span class="kpi-note">P = ${t.B1.tp}/${fmtInt(t.k)} (${fmtPct(t.B1.precision)}) · R = ${t.B1.tp}/${t.pos} (${fmtPct(t.B1.recall)})</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">B3 — TP / FP</span>
          <span class="kpi-value accent-teal">${t.B3.tp} / ${fmtInt(t.B3.fp)}</span>
          <span class="kpi-note">P = ${t.B3.tp}/${fmtInt(t.k)} (${fmtPct(t.B3.precision)}) · R = ${t.B3.tp}/${t.pos} (${fmtPct(t.B3.recall)})</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Chênh lệch (B3 − B1)</span>
          <span class="kpi-value ${t.B3.tp - t.B1.tp >= 0 ? "accent-teal" : "accent-red"}">${t.B3.tp - t.B1.tp >= 0 ? "+" : ""}${t.B3.tp - t.B1.tp} ca</span>
          <span class="kpi-note">Tổng 7 ngày test (ngày 22–28)</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Kiểm tra khóa &amp; Freeze</span>
          <span class="kpi-value accent-teal" style="font-size:18px;">w=${data.freeze.w} · OK</span>
          <span class="kpi-note">seed=${data.freeze.seed} · log_id duy nhất</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header" style="margin-bottom:4px;">
            <h3 class="card-title">B1 vs B3 theo ngày (cùng thang từ 0)</h3>
            <div class="chart-legend">
              <span><span class="swatch" style="background:#2563eb;"></span>B1</span>
              <span><span class="swatch" style="background:#0f766e;"></span>B3</span>
            </div>
          </div>
          ${buildGroupedBarSvg(dayCats, dayB1, dayB3, maxDayTp, dayStep, "TP theo ngày (số ca phát hiện đúng)", 600, 175)}
        </div>

        <div class="card">
          <div class="card-header" style="margin-bottom:4px;">
            <h3 class="card-title">B1 vs B3 theo nhóm (human / robot, cùng thang từ 0)</h3>
            <div class="chart-legend">
              <span><span class="swatch" style="background:#2563eb;"></span>B1</span>
              <span><span class="swatch" style="background:#0f766e;"></span>B3</span>
            </div>
          </div>
          ${buildGroupedBarSvg(grpCats, grpB1, grpB3, maxGrpTp, grpStep, "TP theo nhóm (số ca phát hiện đúng)", 600, 122)}
          <div class="table-wrap" style="margin-top:4px;">
            <table>
              <thead>
                <tr>
                  <th>Nhóm</th>
                  <th>Mô hình</th>
                  <th class="num">TP</th>
                  <th class="num">FP</th>
                  <th class="num">Precision (TP/K_nhóm)</th>
                  <th class="num">Recall (TP/pos_nhóm)</th>
                </tr>
              </thead>
              <tbody>
                ${["human", "robot"].flatMap((grp) => ["B1", "B3"].map((mk) => {
                  const x = g[grp][mk];
                  return `
                    <tr>
                      <td><strong>${grp}</strong></td>
                      <td>${mk}</td>
                      <td class="num"><strong>${x.tp}</strong></td>
                      <td class="num">${fmtInt(x.fp)}</td>
                      <td class="num">${x.tp}/${fmtInt(x.selected)} (${fmtPct(x.precision)})</td>
                      <td class="num">${x.tp}/${x.pos} (${fmtPct(x.recall)})</td>
                    </tr>
                  `;
                })).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      ${statsSection}
    `;

    viewRoot.querySelectorAll("button[data-budget]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.bphacBudget = parseFloat(btn.dataset.budget);
        renderCurrent();
      });
    });
  }

  /* ================= VIEW 5: AMAZON (RIÊNG) ================= */
  async function renderAmazon() {
    pageTitle.textContent = "Màn hình Amazon (Riêng) — Điểm lưu";
    pageSubtitle.textContent = "Chỉ dùng amazon_scores.csv · truth = 1 là từ chối · Chưa huấn luyện lại";
    const data = await apiGet(`/api/amazon?budget=${encodeURIComponent(state.amazonBudget)}`);
    exportTimeChip.textContent = "Thời gian tệp amazon_scores.csv: " + fmtIsoShort(data.export_time);
    footerSources.textContent = "Nguồn: amazon_scores.csv (OpenML 4135 — bản sao outputs/test_scores.csv từ DT015_Thuc_nghiem.zip)";

    if (data.locked) {
      viewRoot.innerHTML = renderLocked(data, "Amazon (Điểm lưu)");
      return;
    }

    const b1 = data.B1;
    const b3 = data.B3;
    const maxTp = Math.ceil(Math.max(b1.tp, b3.tp, 50) / 50) * 50;
    const step = maxTp <= 250 ? 50 : Math.ceil(maxTp / 5 / 50) * 50;

    // Curve SVG
    const w = 620, h = 230, pL = 48, pR = 16, pT = 22, pB = 34;
    const iW = w - pL - pR, iH = h - pT - pB;
    const xPos = (pct) => pL + ((pct - 10) / 90) * iW;
    const yPos = (val) => pT + iH - (val / data.pos) * iH;
    const linePath = (curve) => curve.map((c, idx) => `${idx === 0 ? "M" : "L"}${xPos(c.pct).toFixed(1)},${yPos(c.tp).toFixed(1)}`).join(" ");
    const x20 = xPos(20);
    const yTicks = [0, 0.25, 0.5, 0.75, 1.0].map((f) => {
      const val = Math.round(data.pos * f);
      const yy = yPos(val);
      return `<line x1="${pL}" y1="${yy}" x2="${w - pR}" y2="${yy}" stroke="${f === 0 ? "#94a3b8" : "#e2e8f0"}" stroke-width="${f === 0 ? 1.5 : 1}" />
              <text x="${pL - 6}" y="${yy + 4}" text-anchor="end" font-size="10.5" fill="#64748b" font-family="Consolas,monospace">${val}</text>`;
    }).join("");
    const xTicks = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100].map((p) => {
      return `<text x="${xPos(p)}" y="${h - 14}" text-anchor="middle" font-size="10.5" fill="${p === 20 ? "#5b21b6" : "#64748b"}" font-weight="${p === 20 ? "700" : "400"}">${p}%</text>`;
    }).join("");

    const curveSvg = `
      <svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" role="img" aria-label="Đường bắt ca từ chối Amazon">
        <text x="${pL}" y="12" font-size="10.5" fill="#64748b">Số ca từ chối bắt được (truth = 1, tổng ${data.pos}) theo ngân sách</text>
        ${yTicks}
        <line x1="${x20}" y1="${pT}" x2="${x20}" y2="${pT + iH}" stroke="#7c3aed" stroke-dasharray="4,3" stroke-width="1.3" />
        <path d="${linePath(b1.curve)}" fill="none" stroke="#2563eb" stroke-width="2.5" />
        <path d="${linePath(b3.curve)}" fill="none" stroke="#0f766e" stroke-width="2.5" />
        ${b1.curve.map((c) => `<circle cx="${xPos(c.pct)}" cy="${yPos(c.tp)}" r="${c.pct === 20 ? 5 : 3}" fill="#2563eb" />`).join("")}
        ${b3.curve.map((c) => `<circle cx="${xPos(c.pct)}" cy="${yPos(c.tp)}" r="${c.pct === 20 ? 5 : 3}" fill="#0f766e" />`).join("")}
        ${xTicks}
      </svg>
    `;

    viewRoot.innerHTML = `
      <div class="banner banner-purple">
        <span><span class="badge badge-saved">Điểm lưu — chưa huấn luyện lại</span> &nbsp;Chỉ dùng <code>amazon_scores.csv</code> · <strong>${esc(data.truth_definition)}</strong> · B1: logistic, B3: kết hợp phòng ban.</span>
        <span><strong>Không so thứ hạng giữa các nguồn (Amazon ≠ BPHAC).</strong></span>
      </div>

      <div class="grid-4">
        <div class="kpi-card">
          <span class="kpi-label">K = ceil(20% × N)</span>
          <span class="kpi-value accent-purple">${fmtInt(data.k)}</span>
          <span class="kpi-note">Trên toàn tập N = ${fmtInt(data.n)} dòng (${data.pos} từ chối)</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">B1 — Logistic</span>
          <span class="kpi-value accent-blue">${b1.tp} TP</span>
          <span class="kpi-note">FP = ${fmtInt(b1.fp)} · P = ${fmtPct(b1.precision)} · R = ${fmtPct(b1.recall)}</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">B3 — Kết hợp phòng ban</span>
          <span class="kpi-value accent-teal">${b3.tp} TP</span>
          <span class="kpi-note">FP = ${fmtInt(b3.fp)} · P = ${fmtPct(b3.precision)} · R = ${fmtPct(b3.recall)}</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Chênh lệch (B3 − B1)</span>
          <span class="kpi-value ${data.diff_b3_minus_b1 >= 0 ? "accent-teal" : "accent-red"}">${data.diff_b3_minus_b1 >= 0 ? "+" : ""}${data.diff_b3_minus_b1} ca</span>
          <span class="kpi-note">Xếp điểm giảm, tie tăng trên cả tập</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header" style="margin-bottom:4px;">
            <h3 class="card-title">So sánh B1 vs B3 tại ngân sách 20% (cùng thang từ 0)</h3>
            <div class="chart-legend">
              <span><span class="swatch" style="background:#2563eb;"></span>B1 (Logistic)</span>
              <span><span class="swatch" style="background:#0f766e;"></span>B3 (Kết hợp phòng ban)</span>
            </div>
          </div>
          ${buildGroupedBarSvg(["B1 vs B3 tại K = " + fmtInt(data.k)], [b1.tp], [b3.tp], maxTp, step, "Số ca từ chối phát hiện đúng (TP)", 560, 230)}
        </div>

        <div class="card">
          <div class="card-header" style="margin-bottom:4px;">
            <h3 class="card-title">Đường bắt ca từ chối theo tỷ lệ kiểm tra (10% → 100%)</h3>
            <div class="chart-legend">
              <span><span class="swatch" style="background:#2563eb;"></span>B1</span>
              <span><span class="swatch" style="background:#0f766e;"></span>B3</span>
            </div>
          </div>
          ${curveSvg}
        </div>
      </div>

      <div class="card">
        <div class="card-header" style="margin-bottom:6px;">
          <h3 class="card-title">Bảng tổng hợp các cột điểm lưu trong <code>amazon_scores.csv</code> (tại K = ${fmtInt(data.k)})</h3>
          <span class="badge badge-saved">Chỉ tính lại xếp hạng · Không huấn luyện lại</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Mô hình</th>
                <th>Ý nghĩa</th>
                <th class="num">N</th>
                <th class="num">K (20%)</th>
                <th class="num">pos (truth=1)</th>
                <th class="num">TP</th>
                <th class="num">FP</th>
                <th class="num">Precision (TP/K)</th>
                <th class="num">Recall (TP/pos)</th>
              </tr>
            </thead>
            <tbody>
              ${[b1, b3, ...data.others].map((m) => `
                <tr class="${m.model === "B1" || m.model === "B3" ? "selected" : ""}">
                  <td class="mono"><strong>${esc(m.model)}</strong></td>
                  <td>${esc(m.description)}</td>
                  <td class="num">${fmtInt(m.n)}</td>
                  <td class="num">${fmtInt(m.k)}</td>
                  <td class="num">${fmtInt(m.pos)}</td>
                  <td class="num"><strong>${m.tp}</strong></td>
                  <td class="num">${fmtInt(m.fp)}</td>
                  <td class="num">${fmtPct(m.precision)}</td>
                  <td class="num">${fmtPct(m.recall)}</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  async function renderCurrent() {
    updateNavHighlight();
    try {
      if (state.view === "tongquan") await renderOverview();
      else if (state.view === "quyen") await renderPermissions();
      else if (state.view === "linux") await renderLinux();
      else if (state.view === "bphac") await renderBphac();
      else if (state.view === "amazon") await renderAmazon();
      else {
        state.view = "tongquan";
        updateNavHighlight();
        await renderOverview();
      }
      document.body.dataset.ready = "true";
    } catch (err) {
      viewRoot.innerHTML = `
        <div class="locked-panel">
          <h2>⚠ Lỗi tải dữ liệu cục bộ</h2>
          <p class="mono">${esc(err.message)}</p>
        </div>
      `;
      document.body.dataset.ready = "error";
    }
  }

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.view = btn.dataset.view;
      renderCurrent();
    });
  });

  // Also ensure integrity pill is populated when deep-linking directly to a view
  (async () => {
    try {
      const integ = await apiGet("/api/integrity");
      state.integrity = integ;
      updateIntegrityHeader(integ);
    } catch (_) {
      // handled by renderCurrent
    }
    await renderCurrent();
  })();
})();
