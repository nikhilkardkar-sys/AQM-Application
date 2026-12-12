/**
 * V.V.P. INSTITUTE OF ENGINEERING & TECHNOLOGY, SOLAPUR
 * Academic Quality Monitoring (AQM) Android Application
 * 
 * Project conceptualized and credited to:
 * Nikhil Karadkar, Gayatri Yedage, Shreya Aralimar, Sanskruti Guled, Sakshi Mense
 */

(function () {
  'use strict';

  // ==========================================
  // CONFIGURATION & GLOBAL STATE
  // ==========================================
  // Dynamically detect server host so it works seamlessly on both PC (127.0.0.1) and mobile devices on the same Wi-Fi
  const SERVER_HOST = (window.location.hostname && window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1')
    ? window.location.hostname
    : '127.0.0.1';
  const API_BASE = `http://${SERVER_HOST}:8000/api`;
  const MEDIA_BASE = `http://${SERVER_HOST}:8000`;

  const State = {
    user: null,
    accessToken: localStorage.getItem('aqm_access_token') || null,
    refreshToken: localStorage.getItem('aqm_refresh_token') || null,
    activeTab: 'staff',
    allStaff: [],
    departments: [],
    subjects: [],
    checklistItems: [],
    currentSubjectId: null,
    submissions: [],
    studentComplaints: [],
    studentReports: [],
    accountRequests: [],
    matrixData: []
  };

  // Preset demo credentials for quick access / testing
  const ROLE_SUGGESTIONS = {
    AQM_DEAN: [
      { id: 'dean.aqm', name: 'Dr. Dean AQM', pass: 'Campus@123', desig: 'AQM Dean (Highest Authority)' }
    ],
    PRINCIPAL: [
      { id: 'principal', name: 'Dr. S.V. Kulkarni', pass: 'Campus@123', desig: 'Principal' }
    ],
    HOD: [
      { id: 'deshmukh.pr', name: 'Dr. P.R. Deshmukh', pass: 'Campus@123', desig: 'HOD CSE' },
      { id: 'sharma.ak', name: 'Prof. A.K. Sharma', pass: 'Campus@123', desig: 'HOD ENTC' }
    ],
    FACULTY: [
      { id: 'katkar.md', name: 'Prof. M.D. Katkar', pass: 'Campus@123', desig: 'Asst. Prof (CSE)' },
      { id: 'kumbhar.nr', name: 'Prof. N.R. Kumbhar', pass: 'Campus@123', desig: 'Asst. Prof (CSE)' },
      { id: 'shinde.rj', name: 'Prof. R.J. Shinde', pass: 'Campus@123', desig: 'Asst. Prof (CSE)' },
      { id: 'patil.sm', name: 'Prof. S.M. Patil', pass: 'Campus@123', desig: 'Asst. Prof (CSE)' }
    ],
    STUDENT: []
  };

  // 21 Academic Particulars strictly from uploaded image
  const OFFICIAL_21_CHECKLIST = [
    { sr: 1, title: 'Academic Calendar' },
    { sr: 2, title: 'Syllabus' },
    { sr: 3, title: 'Time Table' },
    { sr: 4, title: 'Academic Diary' },
    { sr: 5, title: 'Lecture Engagement Register' },
    { sr: 6, title: 'University Question Papers' },
    { sr: 7, title: 'Books Refered' },
    { sr: 8, title: 'Question Bank (Theory)' },
    { sr: 9, title: 'Question Bank (Objective)' },
    { sr: 10, title: 'Attendance Record' },
    { sr: 11, title: 'Continuous Assessment Record' },
    { sr: 12, title: 'Unit Test : Question Paper, Result' },
    { sr: 13, title: 'Lab Manual' },
    { sr: 14, title: 'Assignments/Tutorial' },
    { sr: 15, title: 'Subject Notes in OBE Format' },
    { sr: 16, title: 'Presentations (PPTs)' },
    { sr: 17, title: 'Additional Topics covered (other than syllabus)' },
    { sr: 18, title: 'Model Answer Sheets' },
    { sr: 19, title: 'Expert Lectures Records' },
    { sr: 20, title: 'Industrial or Site Visit Records' },
    { sr: 21, title: 'Visual Aids' }
  ];

  // ==========================================
  // HELPER UTILITIES
  // ==========================================
  function showToast(message, type = 'info') {
    const toast = document.getElementById('androidToast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = `android-toast show ${type}`;
    clearTimeout(toast._timeout);
    toast._timeout = setTimeout(() => {
      toast.className = 'android-toast';
    }, 3800);
  }

  function getInitials(name) {
    if (!name) return '??';
    const clean = name.replace(/^(Dr\.|Prof\.|Mr\.|Mrs\.|Ms\.)\s+/i, '').trim();
    const parts = clean.split(/\s+/);
    if (parts.length >= 2) {
      return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    }
    return clean.slice(0, 2).toUpperCase();
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function updateAndroidClock() {
    const clock = document.getElementById('androidClock');
    if (!clock) return;
    const now = new Date();
    let hours = now.getHours();
    let mins = now.getMinutes();
    hours = hours % 12 || 12;
    mins = mins < 10 ? '0' + mins : mins;
    clock.textContent = `${hours}:${mins}`;
  }

  // HTTP API Client
  async function apiFetch(endpoint, options = {}) {
    options.headers = options.headers || {};
    if (State.accessToken && !options.headers['Authorization']) {
      options.headers['Authorization'] = `Bearer ${State.accessToken}`;
    }

    // Do not set Content-Type if sending FormData (browser sets boundary)
    if (!(options.body instanceof FormData) && !options.headers['Content-Type']) {
      options.headers['Content-Type'] = 'application/json';
    }

    try {
      const res = await fetch(`${API_BASE}${endpoint}`, options);
      const dot = document.getElementById('apiDot');
      if (dot) dot.classList.add('online');

      if (res.status === 401 && State.refreshToken) {
        const refreshed = await tryRefreshToken();
        if (refreshed) {
          options.headers['Authorization'] = `Bearer ${State.accessToken}`;
          return apiFetch(endpoint, options);
        } else {
          doSignOut();
          throw new Error('Session expired. Please sign in again.');
        }
      }

      if (res.status === 204) return null;

      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const errDetail = data.detail || (typeof data === 'object' ? Object.entries(data).map(([k, v]) => `${k}: ${v}`).join(', ') : 'Request failed');
        throw new Error(errDetail);
      }
      return data;
    } catch (err) {
      const dot = document.getElementById('apiDot');
      if (dot && !navigator.onLine) dot.classList.remove('online');
      throw err;
    }
  }

  async function tryRefreshToken() {
    try {
      const res = await fetch(`${API_BASE}/auth/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh: State.refreshToken })
      });
      if (!res.ok) return false;
      const data = await res.json();
      State.accessToken = data.access;
      localStorage.setItem('aqm_access_token', data.access);
      return true;
    } catch {
      return false;
    }
  }

  async function checkBackendHealth() {
    const dot = document.getElementById('apiDot');
    try {
      const res = await fetch(`${API_BASE}/checklist-items/`);
      if (res.ok && dot) dot.classList.add('online');
    } catch {
      if (dot) dot.classList.remove('online');
    }
  }

  // ==========================================
  // INITIALIZATION & EVENT BINDINGS
  // ==========================================
  document.addEventListener('DOMContentLoaded', () => {
    checkBackendHealth();
    setInterval(checkBackendHealth, 15000);

    bindNavigationEvents();
    bindRoleSelectorEvents();
    bindStudentFormEvents();
    bindStaffLoginEvents();
    bindStaffDirectoryEvents();
    bindChecklistEvents();
    bindVerificationEvents();
    bindStudentComplaintsEvents();
    bindStudentReportsEvents();
    bindAccountRequestsEvents();
    bindProfileEvents();
    bindModals();

    // Check existing session
    if (State.accessToken) {
      resumeSession();
    } else {
      // Default initial role setup
      onRoleSelectorChanged('AQM_DEAN');
    }
  });

  // ==========================================
  // MODALS & ABOUT DIALOG
  // ==========================================
  function bindModals() {
    // Open About
    const openAboutBtn = document.getElementById('openAboutBtn');
    const aboutDialog = document.getElementById('aboutDialog');
    if (openAboutBtn && aboutDialog) {
      openAboutBtn.addEventListener('click', () => {
        aboutDialog.showModal();
      });
    }

    // Modal close buttons (data-close="modalId")
    document.querySelectorAll('[data-close]').forEach(btn => {
      btn.addEventListener('click', () => {
        const modalId = btn.getAttribute('data-close');
        const modal = document.getElementById(modalId);
        if (modal) modal.close();
      });
    });

    // Request account modal
    const openRequestModalBtn = document.getElementById('openRequestModalBtn');
    const requestAccountDialog = document.getElementById('requestAccountDialog');
    if (openRequestModalBtn && requestAccountDialog) {
      openRequestModalBtn.addEventListener('click', () => {
        requestAccountDialog.showModal();
      });
    }

    const requestAccountForm = document.getElementById('requestAccountForm');
    if (requestAccountForm) {
      requestAccountForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const feedback = document.getElementById('requestFeedbackMsg');
        feedback.textContent = 'Submitting request...';
        feedback.style.color = '#5b16ee';

        const payload = {
          full_name: document.getElementById('reqFullName').value.trim(),
          email: document.getElementById('reqEmail').value.trim(),
          department: parseInt(document.getElementById('reqDept').value, 10),
          designation: document.getElementById('reqDesignation').value.trim(),
          qualification: document.getElementById('reqQualification').value.trim(),
          reason: document.getElementById('reqReason').value.trim()
        };

        const fileInput = document.getElementById('reqPhotoFile');
        const formData = new FormData();
        formData.append('full_name', payload.full_name);
        formData.append('email', payload.email);
        formData.append('department', payload.department);
        formData.append('designation', payload.designation);
        formData.append('qualification', payload.qualification);
        formData.append('reason', payload.reason);
        if (fileInput && fileInput.files && fileInput.files[0]) {
          formData.append('photo_file', fileInput.files[0]);
        }

        try {
          const res = await apiFetch('/public/login-requests/', {
            method: 'POST',
            body: formData
          });
          feedback.textContent = res.detail || 'Request submitted successfully to AQM Dean!';
          feedback.style.color = '#059669';
          showToast('Access request submitted to AQM Dean.', 'success');
          setTimeout(() => {
            requestAccountDialog.close();
            requestAccountForm.reset();
            feedback.textContent = '';
          }, 2000);
        } catch (err) {
          feedback.textContent = err.message;
          feedback.style.color = '#dc2626';
        }
      });
    }

    // Forgot Password modal
    const staffForgotLink = document.getElementById('staffForgotLink');
    const forgotPasswordDialog = document.getElementById('forgotPasswordDialog');
    if (staffForgotLink && forgotPasswordDialog) {
      staffForgotLink.addEventListener('click', () => {
        const feedback = document.getElementById('forgotPasswordFeedback');
        if (feedback) feedback.textContent = '';
        forgotPasswordDialog.showModal();
      });
    }

    const forgotPasswordForm = document.getElementById('forgotPasswordForm');
    if (forgotPasswordForm) {
      forgotPasswordForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const feedback = document.getElementById('forgotPasswordFeedback');
        const loginQuery = (document.getElementById('forgotLoginIdInput').value || '').trim();

        if (!loginQuery) {
          feedback.textContent = 'Please enter your Login ID or registered official email.';
          feedback.style.color = '#dc2626';
          return;
        }

        feedback.textContent = 'Submitting password reset request...';
        feedback.style.color = '#5b16ee';

        try {
          const res = await apiFetch('/public/forgot-password/', {
            method: 'POST',
            body: JSON.stringify({ login_id_or_email: loginQuery })
          });
          feedback.textContent = res.detail || 'Password reset request recorded for AQM Dean.';
          feedback.style.color = '#059669';
          showToast('Password reset request recorded for AQM Dean.', 'success');
          setTimeout(() => {
            forgotPasswordDialog.close();
            forgotPasswordForm.reset();
            feedback.textContent = '';
          }, 3200);
        } catch (err) {
          feedback.textContent = err.message;
          feedback.style.color = '#dc2626';
        }
      });
    }
  }

  // ==========================================
  // ROLE SELECTOR ("Who Is Logining?")
  // ==========================================
  function bindRoleSelectorEvents() {
    const roleSelect = document.getElementById('whoIsLoggingSelect');
    if (!roleSelect) return;

    roleSelect.addEventListener('change', (e) => {
      onRoleSelectorChanged(e.target.value);
    });
  }

  function onRoleSelectorChanged(role) {
    const staffForm = document.getElementById('staffLoginForm');
    const studentFormBox = document.getElementById('studentFormBox');
    const loginIdInput = document.getElementById('staffLoginId');

    if (role === 'STUDENT') {
      if (staffForm) staffForm.style.display = 'none';
      if (studentFormBox) studentFormBox.style.display = 'block';
      showToast('Student Query Mode: No Login ID or Password needed. Enter 14-digit PRN.');
      return;
    }

    // Staff role selected
    if (staffForm) staffForm.style.display = 'block';
    if (studentFormBox) studentFormBox.style.display = 'none';

    if (loginIdInput) {
      if (role === 'AQM_DEAN') loginIdInput.placeholder = 'e.g. dean.aqm';
      else if (role === 'PRINCIPAL') loginIdInput.placeholder = 'e.g. principal';
      else if (role === 'HOD') loginIdInput.placeholder = 'e.g. deshmukh.pr';
      else if (role === 'FACULTY') loginIdInput.placeholder = 'e.g. katkar.md';
    }
  }

  // ==========================================
  // STUDENT QUERY & COMPLAINT SUBMISSION (Strict 14-Digit PRN)
  // ==========================================
  function bindStudentFormEvents() {
    const prnInput = document.getElementById('studentPrn');
    const prnHint = document.getElementById('prnCounterHint');
    const prnError = document.getElementById('studentPrnError');
    const studentForm = document.getElementById('studentQueryForm');

    if (prnInput && prnHint) {
      prnInput.addEventListener('input', () => {
        // Enforce numeric only
        prnInput.value = prnInput.value.replace(/\D/g, '').slice(0, 14);
        const len = prnInput.value.length;
        prnHint.textContent = `${len} of 14 digits entered`;
        if (len === 14) {
          prnHint.style.color = '#059669';
          prnHint.textContent = `✓ 14 digits entered (${prnInput.value})`;
          if (prnError) prnError.textContent = '';
        } else {
          prnHint.style.color = '#475569';
        }
      });
    }

    if (studentForm) {
      studentForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const prn = (document.getElementById('studentPrn').value || '').trim();
        const statusMsg = document.getElementById('studentQueryStatusMsg');

        // Strict 14 digits numeric validation
        if (prn.length !== 14 || !/^\d{14}$/.test(prn)) {
          if (prnError) prnError.textContent = 'PRN Number must be exactly 14 numeric digits.';
          showToast('Error: PRN Number must be exactly 14 digits.', 'error');
          return;
        }

        const deptVal = parseInt(document.getElementById('studentDept').value, 10);
        const yearVal = document.getElementById('studentYear').value;
        const semVal = parseInt(document.getElementById('studentSemester').value, 10);
        const catVal = document.getElementById('studentCategory').value;
        const nameVal = (document.getElementById('studentName').value || '').trim() || 'Anonymous Student';
        const subjVal = (document.getElementById('studentSubject').value || '').trim();
        const descVal = (document.getElementById('studentDescription').value || '').trim();

        if (!subjVal || !descVal) {
          showToast('Please enter both Query Title and Detailed Description.', 'error');
          return;
        }

        const payload = {
          prn_number: prn,
          student_name: nameVal,
          department: deptVal,
          year: yearVal,
          semester: semVal,
          category: catVal,
          subject: subjVal,
          description: descVal
        };

        statusMsg.textContent = 'Submitting query to AQM Dean & Principal...';
        statusMsg.style.color = '#5b16ee';

        try {
          const res = await apiFetch('/public/students/complaint/', {
            method: 'POST',
            body: JSON.stringify(payload)
          });
          statusMsg.textContent = '✓ ' + (res.detail || 'Your query has been submitted directly to the AQM Dean & Principal.');
          statusMsg.style.color = '#059669';
          showToast('Query submitted directly to AQM Dean & Principal!', 'success');
          studentForm.reset();
          if (prnHint) prnHint.textContent = '0 of 14 digits entered';
        } catch (err) {
          statusMsg.textContent = err.message;
          statusMsg.style.color = '#dc2626';
          showToast('Submission failed: ' + err.message, 'error');
        }
      });
    }
  }

  // ==========================================
  // STAFF LOGIN & AUTHENTICATION
  // ==========================================
  function bindStaffLoginEvents() {
    const loginForm = document.getElementById('staffLoginForm');
    const togglePassBtn = document.getElementById('toggleStaffPass');
    const passInput = document.getElementById('staffPassword');
    const signOutBtn = document.getElementById('appSignOutBtn');

    if (togglePassBtn && passInput) {
      togglePassBtn.addEventListener('click', () => {
        const isPass = passInput.type === 'password';
        passInput.type = isPass ? 'text' : 'password';
        togglePassBtn.textContent = isPass ? 'Hide' : 'Show';
      });
    }

    if (loginForm) {
      loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('staffLoginId').value.trim();
        const password = document.getElementById('staffPassword').value;
        const msg = document.getElementById('staffLoginMsg');

        if (!username || !password) {
          if (msg) {
            msg.textContent = 'Please enter both login ID and password.';
            msg.style.color = '#dc2626';
          }
          return;
        }

        if (msg) {
          msg.textContent = 'Authenticating with college server...';
          msg.style.color = '#5b16ee';
        }

        try {
          const data = await apiFetch('/auth/login/', {
            method: 'POST',
            body: JSON.stringify({ username, password })
          });

          const selectedRole = document.getElementById('whoIsLoggingSelect').value;
          if (selectedRole && selectedRole !== 'STUDENT' && data.user.role !== selectedRole) {
            if (msg) {
              msg.textContent = `Role mismatch: This account has role "${data.user.role.replace('_', ' ')}", but you selected "${selectedRole.replace('_', ' ')}". Please select the matching role.`;
              msg.style.color = '#dc2626';
            }
            showToast(`Role mismatch: Please select ${data.user.role.replace('_', ' ')} in "Who Is Logining?"`, 'error');
            return;
          }

          State.accessToken = data.access;
          State.refreshToken = data.refresh;
          State.user = data.user;
          localStorage.setItem('aqm_access_token', data.access);
          localStorage.setItem('aqm_refresh_token', data.refresh);

          showToast(`Welcome, ${State.user.first_name || State.user.username}!`, 'success');
          setupUserPortal();
        } catch (err) {
          if (msg) {
            msg.textContent = err.message || 'Login failed. Check ID and password.';
            msg.style.color = '#dc2626';
          }
          showToast('Login failed: ' + err.message, 'error');
        }
      });
    }

    if (signOutBtn) {
      signOutBtn.addEventListener('click', () => {
        doSignOut();
      });
    }
  }

  function doSignOut() {
    State.user = null;
    State.accessToken = null;
    State.refreshToken = null;
    State.currentSubjectId = null;
    State.subjects = [];
    State.checklistItems = [];
    localStorage.removeItem('aqm_access_token');
    localStorage.removeItem('aqm_refresh_token');

    const passInput = document.getElementById('staffPassword');
    if (passInput) passInput.value = '';
    const loginMsg = document.getElementById('staffLoginMsg');
    if (loginMsg) loginMsg.textContent = '';

    document.getElementById('viewWelcomeLogin').classList.add('active');
    document.getElementById('viewPortal').classList.remove('active');
    document.getElementById('appSignOutBtn').style.display = 'none';

    showToast('Signed out successfully.');
    onRoleSelectorChanged(document.getElementById('whoIsLoggingSelect') ? document.getElementById('whoIsLoggingSelect').value : 'AQM_DEAN');
  }

  async function resumeSession() {
    try {
      const me = await apiFetch('/auth/me/');
      State.user = me;
      setupUserPortal();
    } catch {
      doSignOut();
    }
  }

  // ==========================================
  // PORTAL SETUP (Role-Based Subtabs & UI)
  // ==========================================
  async function setupUserPortal() {
    const user = State.user;
    if (!user) return;

    // Switch view
    document.getElementById('viewWelcomeLogin').classList.remove('active');
    document.getElementById('viewPortal').classList.add('active');
    document.getElementById('appSignOutBtn').style.display = 'inline-block';

    // Populate top user banner
    const bannerName = document.getElementById('bannerUserName');
    const bannerRole = document.getElementById('bannerUserRole');
    const bannerDesig = document.getElementById('bannerUserDesig');
    const bannerDept = document.getElementById('bannerUserDept');
    const bannerImg = document.getElementById('bannerAvatarImg');
    const bannerInitials = document.getElementById('bannerAvatarInitials');

    const fullName = `${user.first_name || ''} ${user.last_name || ''}`.trim() || user.username;
    if (bannerName) bannerName.textContent = fullName;
    if (bannerRole) bannerRole.textContent = user.role.replace('_', ' ');
    if (bannerDesig) bannerDesig.textContent = user.designation || (user.role === 'AQM_DEAN' ? 'Dean (Academic Quality Monitoring)' : (user.role === 'PRINCIPAL' ? 'Principal & Academic Head' : 'Faculty'));
    if (bannerDept) bannerDept.textContent = user.department_name || 'VVP Institute of Engineering & Technology';

    // Photo or initials avatar
    const resolvedBannerPhoto = getPhotoUrl(user.photo);
    if (resolvedBannerPhoto && bannerImg) {
      bannerImg.onerror = () => {
        bannerImg.style.display = 'none';
        if (bannerInitials) {
          bannerInitials.textContent = getInitials(fullName);
          bannerInitials.style.display = 'flex';
        }
      };
      bannerImg.src = resolvedBannerPhoto;
      bannerImg.style.display = 'block';
      if (bannerInitials) bannerInitials.style.display = 'none';
    } else {
      if (bannerImg) bannerImg.style.display = 'none';
      if (bannerInitials) {
        bannerInitials.textContent = getInitials(fullName);
        bannerInitials.style.display = 'flex';
      }
    }

    // Render Navigation Tabs according to role
    renderRoleTabs(user.role);

    // Toggle download credentials button (AQM Dean Authority Only)
    const staffPdfBtn = document.getElementById('staffTabDownloadPdfBtn');
    if (staffPdfBtn) {
      staffPdfBtn.style.display = (user.role === 'AQM_DEAN') ? 'inline-block' : 'none';
    }

    // Load initial master data
    await loadInitialMasterData();
  }

  function renderRoleTabs(role) {
    const nav = document.getElementById('portalTabsNav');
    if (!nav) return;
    nav.innerHTML = '';

    // Define tabs available to each role
    let tabs = [];
    if (role === 'AQM_DEAN') {
      tabs = [
        { id: 'staff', label: 'Staff Directory', subtabId: 'subtabStaff' },
        { id: 'verification', label: 'Document Verification', subtabId: 'subtabVerification' },
        { id: 'studentComplaints', label: 'Student Complaints', subtabId: 'subtabStudentComplaints' },
        { id: 'studentReports', label: 'Student Reports', subtabId: 'subtabStudentReports' },
        { id: 'accountRequests', label: 'Account Requests', subtabId: 'subtabAccountRequests' },
        { id: 'progressMatrix', label: 'Quality Matrix', subtabId: 'subtabProgressMatrix' },
        { id: 'myProfile', label: 'My Profile', subtabId: 'subtabMyProfile' }
      ];
    } else if (role === 'PRINCIPAL') {
      tabs = [
        { id: 'verification', label: 'Document Verification', subtabId: 'subtabVerification' },
        { id: 'studentComplaints', label: 'Student Complaints', subtabId: 'subtabStudentComplaints' },
        { id: 'studentReports', label: 'Student Reports', subtabId: 'subtabStudentReports' },
        { id: 'progressMatrix', label: 'Quality Matrix', subtabId: 'subtabProgressMatrix' },
        { id: 'staff', label: 'Staff Directory', subtabId: 'subtabStaff' },
        { id: 'myProfile', label: 'My Profile', subtabId: 'subtabMyProfile' }
      ];
    } else if (role === 'HOD') {
      tabs = [
        { id: 'checklist', label: 'My Checklist (21 Items)', subtabId: 'subtabChecklist' },
        { id: 'studentReports', label: 'Student Reports', subtabId: 'subtabStudentReports' },
        { id: 'staff', label: 'Staff Directory', subtabId: 'subtabStaff' },
        { id: 'progressMatrix', label: 'Quality Matrix', subtabId: 'subtabProgressMatrix' },
        { id: 'myProfile', label: 'My Profile', subtabId: 'subtabMyProfile' }
      ];
    } else { // FACULTY
      tabs = [
        { id: 'checklist', label: 'My Checklist (21 Items)', subtabId: 'subtabChecklist' },
        { id: 'studentReports', label: 'Student Reports', subtabId: 'subtabStudentReports' },
        { id: 'staff', label: 'Staff Directory', subtabId: 'subtabStaff' },
        { id: 'myProfile', label: 'My Profile', subtabId: 'subtabMyProfile' }
      ];
    }

    // Toggle button for submitting student report (only visible to Faculty & HOD)
    const reportBtn = document.getElementById('btnOpenNewStudentReportModal');
    if (reportBtn) {
      reportBtn.style.display = (role === 'FACULTY' || role === 'HOD') ? 'inline-block' : 'none';
    }

    // Create tab buttons
    tabs.forEach((t, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `portal-tab-pill ${idx === 0 ? 'active' : ''}`;
      btn.textContent = t.label;
      btn.dataset.subtab = t.subtabId;
      btn.addEventListener('click', () => {
        document.querySelectorAll('.portal-tab-pill').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        switchSubtab(t.subtabId);
      });
      nav.appendChild(btn);
    });

    // Show initial tab
    if (tabs.length > 0) {
      switchSubtab(tabs[0].subtabId);
    }
  }

  function switchSubtab(subtabId) {
    document.querySelectorAll('.portal-subtab').forEach(el => {
      el.style.display = 'none';
    });
    const target = document.getElementById(subtabId);
    if (target) {
      target.style.display = 'block';
    }

    // Trigger tab-specific refresh
    if (subtabId === 'subtabStaff') loadStaffDirectory();
    if (subtabId === 'subtabChecklist') loadChecklistScreen();
    if (subtabId === 'subtabVerification') loadVerificationQueue();
    if (subtabId === 'subtabStudentComplaints') loadStudentComplaints();
    if (subtabId === 'subtabStudentReports') loadStudentReports();
    if (subtabId === 'subtabAccountRequests') {
      loadAccountRequests();
      loadNameChangeRequests();
    }
    if (subtabId === 'subtabProgressMatrix') loadProgressMatrix();
    if (subtabId === 'subtabMyProfile') {
      loadProfileTab();
      loadNameChangeRequests();
    }
  }

  // ==========================================
  // MASTER DATA LOADER
  // ==========================================
  async function loadInitialMasterData() {
    try {
      const [deptData, subData] = await Promise.all([
        apiFetch('/departments/'),
        apiFetch('/subjects/?all=1')
      ]);
      State.departments = deptData.results || deptData;
      State.subjects = subData.results || subData;
    } catch (e) {
      console.warn('Master data load warning:', e.message);
    }
  }

  // ==========================================
  // TAB 1: 👥 STAFF DIRECTORY & AQM DEAN MANAGEMENT
  // ==========================================
  function bindStaffDirectoryEvents() {
    const searchInput = document.getElementById('staffDirectorySearch');
    const clearBtn = document.getElementById('clearStaffDirectorySearch');
    const cardsBtn = document.getElementById('btnStaffCards');
    const tableBtn = document.getElementById('btnStaffTable');

    if (searchInput) {
      searchInput.addEventListener('input', () => {
        filterAndRenderStaff();
      });
    }

    if (clearBtn && searchInput) {
      clearBtn.addEventListener('click', () => {
        searchInput.value = '';
        filterAndRenderStaff();
      });
    }

    if (cardsBtn && tableBtn) {
      cardsBtn.addEventListener('click', () => {
        cardsBtn.classList.add('active');
        tableBtn.classList.remove('active');
        document.getElementById('staffCardsContainer').style.display = 'grid';
        document.getElementById('staffTableWrapper').style.display = 'none';
      });

      tableBtn.addEventListener('click', () => {
        tableBtn.classList.add('active');
        cardsBtn.classList.remove('active');
        document.getElementById('staffCardsContainer').style.display = 'none';
        document.getElementById('staffTableWrapper').style.display = 'block';
      });
    }

    // Filter chips
    document.querySelectorAll('.filter-chips-row .chip-filter').forEach(chip => {
      chip.addEventListener('click', () => {
        document.querySelectorAll('.filter-chips-row .chip-filter').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        filterAndRenderStaff();
      });
    });

    // Edit Staff Form (AQM Dean Authority)
    const editForm = document.getElementById('editStaffForm');
    if (editForm) {
      editForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const staffId = document.getElementById('editStaffId').value;
        const msg = document.getElementById('editStaffFeedbackMsg');

        const payload = {
          first_name: document.getElementById('editFirstName').value.trim(),
          last_name: document.getElementById('editLastName').value.trim(),
          role: document.getElementById('editRole').value,
          department: parseInt(document.getElementById('editDept').value, 10),
          designation: document.getElementById('editDesignation').value.trim(),
          qualification: document.getElementById('editQualification').value.trim(),
          email: document.getElementById('editEmail').value.trim(),
          phone: document.getElementById('editPhone').value.trim(),
          employee_id: document.getElementById('editEmpId').value.trim()
        };

        msg.textContent = 'Saving changes...';
        msg.style.color = '#5b16ee';

        try {
          await apiFetch(`/staff/${staffId}/`, {
            method: 'PATCH',
            body: JSON.stringify(payload)
          });
          msg.textContent = '✓ Member details updated successfully!';
          msg.style.color = '#059669';
          showToast('Staff member updated successfully.', 'success');
          setTimeout(() => {
            document.getElementById('editStaffDialog').close();
            loadStaffDirectory();
          }, 1200);
        } catch (err) {
          msg.textContent = err.message;
          msg.style.color = '#dc2626';
        }
      });
    }
  }

  async function loadStaffDirectory() {
    try {
      const data = await apiFetch('/staff/?active_only=0');
      State.allStaff = data.results || data;
      filterAndRenderStaff();
    } catch (err) {
      showToast('Error loading staff: ' + err.message, 'error');
    }
  }

  function filterAndRenderStaff() {
    const q = (document.getElementById('staffDirectorySearch').value || '').toLowerCase().trim();
    const activeChip = document.querySelector('.filter-chips-row .chip-filter.active');
    const filter = activeChip ? activeChip.dataset.filter : 'all';

    let list = State.allStaff.filter(item => {
      const matchQ = !q || (
        (item.first_name || '').toLowerCase().includes(q) ||
        (item.last_name || '').toLowerCase().includes(q) ||
        (item.designation || '').toLowerCase().includes(q) ||
        (item.qualification || '').toLowerCase().includes(q) ||
        (item.employee_id || '').toLowerCase().includes(q) ||
        (item.username || '').toLowerCase().includes(q)
      );

      let matchFilter = true;
      if (filter === 'PRINCIPAL') matchFilter = item.role === 'PRINCIPAL';
      else if (filter === 'HOD') matchFilter = item.role === 'HOD';
      else if (filter === 'Assistant Professor') matchFilter = (item.designation || '').includes('Assistant Professor');
      else if (filter === 'Lab Assistant') matchFilter = (item.designation || '').includes('Lab Assistant');

      return matchQ && matchFilter;
    });

    const badge = document.getElementById('staffCountBadge');
    if (badge) badge.textContent = list.length;

    renderStaffCards(list);
    renderStaffTable(list);
  }

  function getPhotoUrl(photo) {
    if (!photo) return null;
    const clean = photo.trim();
    if (clean.startsWith('http://') || clean.startsWith('https://')) return clean;
    if (clean.startsWith('/media/')) return `${MEDIA_BASE}${clean}`;
    if (clean.startsWith('media/')) return `${MEDIA_BASE}/${clean}`;
    return clean;
  }

  function renderStaffCards(list) {
    const container = document.getElementById('staffCardsContainer');
    if (!container) return;

    if (list.length === 0) {
      container.innerHTML = '<div class="empty-state-card">No staff members found matching the filter criteria.</div>';
      return;
    }

    const isDean = State.user && State.user.role === 'AQM_DEAN';

    container.innerHTML = list.map(s => {
      const rawName = `${s.first_name || ''} ${s.last_name || ''}`.trim() || s.username;
      const name = escapeHtml(rawName);
      const initials = escapeHtml(getInitials(rawName));
      const isSuspended = !s.is_active;
      const photoSrc = getPhotoUrl(s.photo);

      let photoHtml = '';
      if (photoSrc) {
        photoHtml = `<img src="${escapeHtml(photoSrc)}" alt="${name}" class="staff-card-img" onerror="this.onerror=null;this.parentElement.innerHTML='<div class=\\'initials-avatar\\'>${initials}</div>'">`;
      } else {
        photoHtml = `<div class="initials-avatar">${initials}</div>`;
      }

      let deanActions = '';
      if (isDean) {
        deanActions = `
          <div class="card-dean-actions">
            <button type="button" class="action-btn edit-btn" onclick="window.AQM.openEditStaffModal(${s.id})">Edit</button>
            <button type="button" class="action-btn ${isSuspended ? 'activate-btn' : 'suspend-btn'}" onclick="window.AQM.toggleSuspendStaff(${s.id})">${isSuspended ? 'Activate' : 'Suspend'}</button>
            <button type="button" class="action-btn delete-btn" onclick="window.AQM.deleteStaffAccount(${s.id})">Delete</button>
          </div>
        `;
      }

      return `
        <div class="staff-member-card ${isSuspended ? 'suspended-card' : ''}">
          <div class="staff-card-top">
            <div class="staff-avatar-wrap">
              ${photoHtml}
            </div>
            <div class="staff-top-meta">
              <h4>${name}</h4>
              <span class="role-pill-badge ${escapeHtml(s.role)}">${escapeHtml(s.role.replace('_', ' '))}</span>
              ${isSuspended ? '<span class="status-badge badge-rejected" style="margin-top:4px;">SUSPENDED</span>' : ''}
            </div>
          </div>
          <div class="staff-card-details">
            <div class="detail-line"><strong>Designation:</strong> ${escapeHtml(s.designation || 'Staff')}</div>
            <div class="detail-line"><strong>Qualification:</strong> ${escapeHtml(s.qualification || 'N/A')}</div>
            <div class="detail-line"><strong>Department:</strong> ${escapeHtml(s.department_name || 'Computer Science & Engineering')}</div>
            <div class="detail-line"><strong>Login ID:</strong> <code>${escapeHtml(s.username)}</code></div>
          </div>
          ${deanActions}
        </div>
      `;
    }).join('');
  }

  function renderStaffTable(list) {
    const tbody = document.getElementById('staffTableBodyRows');
    if (!tbody) return;

    const isDean = State.user && State.user.role === 'AQM_DEAN';

    tbody.innerHTML = list.map((s, idx) => {
      const rawName = `${s.first_name || ''} ${s.last_name || ''}`.trim() || s.username;
      const name = escapeHtml(rawName);
      const initials = escapeHtml(getInitials(rawName));
      const isSuspended = !s.is_active;
      const photoSrc = getPhotoUrl(s.photo);

      let photoHtml = '';
      if (photoSrc) {
        photoHtml = `<img src="${escapeHtml(photoSrc)}" alt="${name}" class="table-thumb" onerror="this.onerror=null;this.parentElement.innerHTML='<span class=\\'thumb-initials\\'>${initials}</span>'">`;
      } else {
        photoHtml = `<span class="thumb-initials">${initials}</span>`;
      }

      let actionsHtml = '-';
      if (isDean) {
        actionsHtml = `
          <div class="table-actions-inline">
            <button type="button" class="small-action-btn edit" onclick="window.AQM.openEditStaffModal(${s.id})" title="Edit Details">Edit</button>
            <button type="button" class="small-action-btn ${isSuspended ? 'activate' : 'suspend'}" onclick="window.AQM.toggleSuspendStaff(${s.id})" title="${isSuspended ? 'Activate' : 'Suspend'}">${isSuspended ? 'Activate' : 'Suspend'}</button>
            <button type="button" class="small-action-btn delete" onclick="window.AQM.deleteStaffAccount(${s.id})" title="Delete Account">Delete</button>
          </div>
        `;
      }

      return `
        <tr class="${isSuspended ? 'row-suspended' : ''}">
          <td>${idx + 1}</td>
          <td><strong>${name}</strong><br><small><code>${escapeHtml(s.username)}</code></small></td>
          <td><div class="table-avatar-wrap">${photoHtml}</div></td>
          <td>${escapeHtml(s.qualification || 'N/A')}</td>
          <td>${escapeHtml(s.designation || 'Staff')}</td>
          <td>${escapeHtml(s.department_name || 'Computer Science & Engineering')}</td>
          <td>${actionsHtml}</td>
        </tr>
      `;
    }).join('');
  }

  // AQM Dean Staff Operations
  window.AQM = window.AQM || {};

  window.AQM.openEditStaffModal = function (staffId) {
    const member = State.allStaff.find(s => s.id === staffId);
    if (!member) return;

    document.getElementById('editStaffId').value = member.id;
    document.getElementById('editFirstName').value = member.first_name || '';
    document.getElementById('editLastName').value = member.last_name || '';
    document.getElementById('editRole').value = member.role;
    document.getElementById('editDept').value = member.department || 1;
    document.getElementById('editDesignation').value = member.designation || '';
    document.getElementById('editQualification').value = member.qualification || '';
    document.getElementById('editEmail').value = member.email || '';
    document.getElementById('editPhone').value = member.phone || '';
    document.getElementById('editEmpId').value = member.employee_id || '';

    const msg = document.getElementById('editStaffFeedbackMsg');
    if (msg) msg.textContent = '';

    document.getElementById('editStaffDialog').showModal();
  };

  window.AQM.toggleSuspendStaff = async function (staffId) {
    const member = State.allStaff.find(s => s.id === staffId);
    const actionName = member && !member.is_active ? 'reactivate' : 'suspend';
    if (!confirm(`Are you sure you want to ${actionName} this account (${member ? member.username : staffId})?`)) return;

    try {
      const res = await apiFetch(`/staff/${staffId}/suspend/`, { method: 'POST' });
      showToast(res.detail || `Account ${res.status}.`, 'info');
      loadStaffDirectory();
    } catch (err) {
      showToast('Error: ' + err.message, 'error');
    }
  };

  window.AQM.deleteStaffAccount = async function (staffId) {
    const member = State.allStaff.find(s => s.id === staffId);
    const roleLabel = member ? member.role.replace('_', ' ') : 'account';
    const memberName = member ? `${member.first_name || ''} ${member.last_name || ''}`.trim() || member.username : staffId;
    if (!confirm(`CAUTION: Are you sure you want to permanently delete the ${roleLabel} account "${memberName}" (${member ? member.username : staffId})? This cannot be undone.`)) return;

    try {
      await apiFetch(`/staff/${staffId}/`, { method: 'DELETE' });
      showToast(`${roleLabel} account deleted successfully.`, 'success');
      loadStaffDirectory();
    } catch (err) {
      showToast('Delete failed: ' + err.message, 'error');
    }
  };

  // ==========================================
  // TAB 2: MY CHECKLIST (Exact 21 Points from Image)
  // ==========================================
  function bindChecklistEvents() {
    const subjectPicker = document.getElementById('chkSubjectPicker');
    if (subjectPicker) {
      subjectPicker.addEventListener('change', (e) => {
        State.currentSubjectId = e.target.value ? Number(e.target.value) : null;
        loadChecklistScreen();
      });
    }

    const btnCards = document.getElementById('btnChecklistCards');
    const btnTable = document.getElementById('btnChecklistTable');
    const tableBox = document.getElementById('checklistTableBox');
    if (btnCards && btnTable && tableBox) {
      btnCards.addEventListener('click', () => {
        btnCards.classList.add('active');
        btnTable.classList.remove('active');
        tableBox.classList.add('card-mode');
      });
      btnTable.addEventListener('click', () => {
        btnTable.classList.add('active');
        btnCards.classList.remove('active');
        tableBox.classList.remove('card-mode');
      });
    }

    const saveAllBtn = document.getElementById('btnSaveAllChecklist');
    if (saveAllBtn) {
      saveAllBtn.addEventListener('click', () => {
        window.AQM.saveAllChecklistItems();
      });
    }
  }

  async function loadChecklistScreen() {
    const picker = document.getElementById('chkSubjectPicker');
    if (!picker) return;

    // Load user's subjects
    try {
      const subRes = await apiFetch('/subjects/');
      const subjects = subRes.results || subRes;
      if (subjects.length > 0) {
        const hasCurrent = subjects.some(s => String(s.id) === String(State.currentSubjectId));
        if (!hasCurrent) {
          State.currentSubjectId = subjects[0].id;
        }
        picker.innerHTML = subjects.map(s => `
          <option value="${s.id}" ${String(s.id) === String(State.currentSubjectId) ? 'selected' : ''}>
            ${escapeHtml(s.name)} (${escapeHtml(s.class_name || 'Class')}) - Sem ${escapeHtml(s.semester)}
          </option>
        `).join('');
      } else {
        picker.innerHTML = '<option value="">General Academic File (CSE - 21 Particulars)</option>';
        State.currentSubjectId = null;
      }
    } catch (e) {
      picker.innerHTML = '<option value="">General Academic File (CSE - 21 Particulars)</option>';
      State.currentSubjectId = null;
    }

    // Always request ACADEMIC file type so all 21 particulars (Sr. 1 to Sr. 21) load with exact Academic IDs
    try {
      const url = State.currentSubjectId
        ? `/submissions/my-checklist/?file_type=ACADEMIC&subject=${State.currentSubjectId}`
        : '/submissions/my-checklist/?file_type=ACADEMIC';
      const rows = await apiFetch(url);
      State.checklistItems = Array.isArray(rows) ? rows : [];
      renderChecklistRows(State.checklistItems);
    } catch (err) {
      showToast('Error loading checklist: ' + err.message, 'error');
    }
  }

  function renderChecklistRows(rows) {
    const tbody = document.getElementById('checklistItemsBody');
    if (!tbody) return;

    // Map API rows strictly by sr_no so Sr. 1 to Sr. 21 never misalign
    const bySr = {};
    (rows || []).forEach(row => {
      if (row && row.sr_no != null) {
        bySr[Number(row.sr_no)] = row;
      }
    });

    let completedCount = 0;

    tbody.innerHTML = OFFICIAL_21_CHECKLIST.map(item => {
      const r = bySr[item.sr] || {};
      const itemId = r.item || item.sr;
      const isAvailable = Boolean(r.available);
      const remark = r.remark || '';
      const status = r.verify_status || 'PENDING';
      const verifyRemark = r.verification_remark || '';
      const verifiedBy = r.verified_by_name || '';
      const attachment = r.attachment || null;

      if (isAvailable) completedCount++;

      let badgeClass = 'badge-pending';
      if (status === 'VERIFIED') badgeClass = 'badge-verified';
      else if (status === 'CORRECTION') badgeClass = 'badge-correction';
      else if (status === 'REJECTED') badgeClass = 'badge-rejected';

      let docProofHtml = '';
      if (attachment) {
        const safeUrl = getPhotoUrl(attachment) || attachment;
        docProofHtml = `<a href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener" class="proof-file-link">View Uploaded Proof</a>`;
      }

      return `
        <tr data-sr="${item.sr}" data-item-id="${itemId}">
          <td data-label="Sr."><strong>${item.sr}</strong></td>
          <td data-label="Particular" class="particular-title">
            <strong>${escapeHtml(item.title)}</strong>
            ${verifyRemark ? `<div class="reviewer-note"><strong>Dean/Principal Note:</strong> ${escapeHtml(verifyRemark)} (${escapeHtml(verifiedBy || 'Reviewer')})</div>` : ''}
          </td>
          <td data-label="Completed" data-field-title="Completed or Available?">
            <div class="switch-wrap-inline">
              <label class="switch-toggle" for="chkAvail_${item.sr}">
                <input type="checkbox" id="chkAvail_${item.sr}" ${isAvailable ? 'checked' : ''} onchange="window.AQM.updateChecklistProgress(${item.sr})">
                <span class="slider-round"></span>
              </label>
              <span class="switch-state-label ${isAvailable ? 'is-yes' : ''}" id="chkAvailLabel_${item.sr}">${isAvailable ? 'Yes' : 'No'}</span>
            </div>
          </td>
          <td data-label="Remark" data-field-title="Faculty Remark">
            <input type="text" id="chkRemark_${item.sr}" class="inline-table-input" value="${escapeHtml(remark)}" placeholder="e.g. Prepared &amp; approved" autocomplete="off">
          </td>
          <td data-label="Proof" data-field-title="Proof Document">
            <div class="file-cell-wrap">
              <input type="file" id="chkFile_${item.sr}" class="inline-file-picker">
              ${docProofHtml}
            </div>
          </td>
          <td data-label="Status" data-field-title="Verification Status">
            <span class="status-badge ${badgeClass}" id="chkStatus_${item.sr}">${escapeHtml(status)}</span>
          </td>
          <td data-label="Action">
            <button type="button" class="save-row-btn" id="chkSaveBtn_${item.sr}" onclick="window.AQM.saveChecklistItem(${item.sr}, ${itemId})">Save Item #${item.sr}</button>
          </td>
        </tr>
      `;
    }).join('');

    updateChecklistSummaryUI(completedCount);
  }

  function updateChecklistSummaryUI(completedCount) {
    const doneLabel = document.getElementById('checklistDoneCount');
    const percentLabel = document.getElementById('checklistPercent');
    const fillBar = document.getElementById('checklistProgressFill');

    const total = OFFICIAL_21_CHECKLIST.length;
    const pct = Math.round((completedCount / total) * 100);

    if (doneLabel) doneLabel.textContent = `${completedCount} of ${total}`;
    if (percentLabel) percentLabel.textContent = `${pct}%`;
    if (fillBar) fillBar.style.width = `${pct}%`;
  }

  window.AQM.updateChecklistProgress = function (changedSr) {
    if (changedSr) {
      const box = document.getElementById(`chkAvail_${changedSr}`);
      const lbl = document.getElementById(`chkAvailLabel_${changedSr}`);
      if (box && lbl) {
        lbl.textContent = box.checked ? 'Yes' : 'No';
        lbl.className = `switch-state-label ${box.checked ? 'is-yes' : ''}`;
      }
    }

    let count = 0;
    OFFICIAL_21_CHECKLIST.forEach(it => {
      const box = document.getElementById(`chkAvail_${it.sr}`);
      if (box && box.checked) count++;
    });
    updateChecklistSummaryUI(count);
  };

  window.AQM.saveChecklistItem = async function (srNo, itemId, options = {}) {
    const { skipReload = false, silent = false } = options;
    const availBox = document.getElementById(`chkAvail_${srNo}`);
    const remarkInput = document.getElementById(`chkRemark_${srNo}`);
    const filePicker = document.getElementById(`chkFile_${srNo}`);
    const saveBtn = document.getElementById(`chkSaveBtn_${srNo}`);

    if (!availBox || !remarkInput) return false;

    const isAvail = availBox.checked;
    const remark = (remarkInput.value || '').trim();

    const formData = new FormData();
    formData.append('item', itemId);
    if (State.currentSubjectId) {
      formData.append('subject', State.currentSubjectId);
    }
    formData.append('available', isAvail ? 'true' : 'false');
    formData.append('remark', remark);

    if (filePicker && filePicker.files && filePicker.files[0]) {
      formData.append('attachment', filePicker.files[0]);
    }

    if (saveBtn) {
      saveBtn.disabled = true;
      saveBtn.textContent = 'Saving...';
    }

    try {
      if (!silent) {
        showToast(`Saving point #${srNo}: ${OFFICIAL_21_CHECKLIST[srNo - 1].title}...`);
      }
      await apiFetch('/submissions/', {
        method: 'POST',
        body: formData
      });
      if (!silent) {
        showToast(`Point #${srNo} saved and forwarded to Dean & Principal!`, 'success');
      }
      if (!skipReload) {
        await loadChecklistScreen();
      }
      return true;
    } catch (err) {
      showToast(`Error saving #${srNo}: ${err.message}`, 'error');
      return false;
    } finally {
      if (saveBtn) {
        saveBtn.disabled = false;
        saveBtn.textContent = `Save Item #${srNo}`;
      }
    }
  };

  window.AQM.saveAllChecklistItems = async function () {
    const saveAllBtn = document.getElementById('btnSaveAllChecklist');
    const rows = document.querySelectorAll('#checklistItemsBody tr[data-sr]');
    if (!rows.length) return;

    const itemsToSave = [];
    rows.forEach(tr => {
      const sr = Number(tr.getAttribute('data-sr'));
      const itemId = Number(tr.getAttribute('data-item-id')) || sr;
      const box = document.getElementById(`chkAvail_${sr}`);
      const rem = document.getElementById(`chkRemark_${sr}`);
      const file = document.getElementById(`chkFile_${sr}`);
      const hasInput = (box && box.checked) || (rem && rem.value.trim() !== '') || (file && file.files && file.files.length > 0);
      if (hasInput) {
        itemsToSave.push({ sr, itemId });
      }
    });

    if (itemsToSave.length === 0) {
      showToast('Please mark at least one item as Yes, enter a remark, or attach a file before saving.', 'error');
      return;
    }

    if (saveAllBtn) {
      saveAllBtn.disabled = true;
      saveAllBtn.textContent = `Saving ${itemsToSave.length} items...`;
    }

    let okCount = 0;
    for (const entry of itemsToSave) {
      const ok = await window.AQM.saveChecklistItem(entry.sr, entry.itemId, { skipReload: true, silent: true });
      if (ok) okCount++;
    }

    if (saveAllBtn) {
      saveAllBtn.disabled = false;
      saveAllBtn.textContent = 'Save All 21 Particulars';
    }

    await loadChecklistScreen();
    if (okCount === itemsToSave.length) {
      showToast(`Saved ${okCount} checklist particulars successfully!`, 'success');
    } else {
      showToast(`Saved ${okCount} of ${itemsToSave.length} items. Check errors for remaining rows.`, 'error');
    }
  };

  // ==========================================
  // TAB 3: 🛡️ DOCUMENT VERIFICATION QUEUE (AQM Dean & Principal)
  // ==========================================
  function bindVerificationEvents() {
    const statusFilter = document.getElementById('verifyStatusFilter');
    if (statusFilter) {
      statusFilter.addEventListener('change', () => {
        loadVerificationQueue();
      });
    }

    const decisionForm = document.getElementById('verifyDecisionForm');
    if (decisionForm) {
      decisionForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const subId = document.getElementById('verifySubId').value;
        const decStatus = document.getElementById('verifyDecisionSelect').value;
        const remark = (document.getElementById('verifyDecisionRemark').value || '').trim();

        try {
          await apiFetch(`/submissions/${subId}/verify/`, {
            method: 'POST',
            body: JSON.stringify({ status: decStatus, remark: remark })
          });
          showToast(`Decision saved: ${decStatus}`, 'success');
          document.getElementById('verifyDecisionDialog').close();
          loadVerificationQueue();
        } catch (err) {
          showToast('Verification failed: ' + err.message, 'error');
        }
      });
    }
  }

  async function loadVerificationQueue() {
    const filter = (document.getElementById('verifyStatusFilter').value || '').trim();
    const url = filter ? `/submissions/?verify_status=${filter}` : '/submissions/';

    try {
      const res = await apiFetch(url);
      const list = res.results || res;
      renderVerificationRows(list);
    } catch (err) {
      showToast('Error loading submissions: ' + err.message, 'error');
    }
  }

  function renderVerificationRows(list) {
    const tbody = document.getElementById('verificationQueueBody');
    if (!tbody) return;

    if (list.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="empty-table-cell">No submissions in queue for verification.</td></tr>';
      return;
    }

    tbody.innerHTML = list.map(item => {
      let badgeClass = 'badge-pending';
      if (item.verify_status === 'VERIFIED') badgeClass = 'badge-verified';
      else if (item.verify_status === 'CORRECTION') badgeClass = 'badge-correction';
      else if (item.verify_status === 'REJECTED') badgeClass = 'badge-rejected';

      let fileHtml = '<span class="text-muted">None</span>';
      if (item.attachment) {
        const safeUrl = getPhotoUrl(item.attachment) || item.attachment;
        fileHtml = `<a href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener" class="proof-file-link">Download Proof</a>`;
      }

      const subjectLabel = item.subject_name
        ? escapeHtml(item.subject_name)
        : (item.item_file_type === 'ACADEMIC' ? 'General Academic File (CSE)' : 'Personal File');

      return `
        <tr>
          <td><strong>${escapeHtml(item.faculty_name)}</strong></td>
          <td>${subjectLabel}</td>
          <td><strong>${escapeHtml(item.item_title)}</strong></td>
          <td>${escapeHtml(item.remark || '-')}</td>
          <td>${fileHtml}</td>
          <td><span class="status-badge ${badgeClass}">${escapeHtml(item.verify_status)}</span></td>
          <td>
            <button type="button" class="verify-action-btn" data-sub-id="${item.id}" data-title="${escapeHtml(item.item_title)}" data-faculty="${escapeHtml(item.faculty_name)}" onclick="window.AQM.openVerifyDialog(this.dataset.subId, this.dataset.title, this.dataset.faculty)">Verify</button>
          </td>
        </tr>
      `;
    }).join('');
  }

  window.AQM.openVerifyDialog = function (subId, itemTitle, facultyName) {
    document.getElementById('verifySubId').value = subId;
    document.getElementById('verifyModalItemTitle').textContent = `Reviewing: "${itemTitle}" submitted by ${facultyName}`;
    document.getElementById('verifyDecisionRemark').value = '';
    document.getElementById('verifyDecisionDialog').showModal();
  };

  // ==========================================
  // TAB 4: 💬 STUDENTS COMPLAINTS (Dean & Principal Only)
  // ==========================================
  function bindStudentComplaintsEvents() {
    const refreshBtn = document.getElementById('refreshStudentComplaintsBtn');
    if (refreshBtn) {
      refreshBtn.addEventListener('click', () => loadStudentComplaints());
    }

    const resolveForm = document.getElementById('resolveComplaintForm');
    if (resolveForm) {
      resolveForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const cid = document.getElementById('resolveComplaintId').value;
        const status = document.getElementById('resolveStatusSelect').value;
        const note = (document.getElementById('resolveNoteInput').value || '').trim();

        try {
          await apiFetch(`/student-complaints/${cid}/`, {
            method: 'PATCH',
            body: JSON.stringify({ status: status, resolution_note: note })
          });
          showToast('Student query status updated.', 'success');
          document.getElementById('resolveComplaintModal').close();
          loadStudentComplaints();
        } catch (err) {
          showToast('Update failed: ' + err.message, 'error');
        }
      });
    }
  }

  async function loadStudentComplaints() {
    try {
      const res = await apiFetch('/student-complaints/');
      const list = res.results || res;
      renderStudentComplaints(list);
    } catch (err) {
      showToast('Error loading student complaints: ' + err.message, 'error');
    }
  }

  function renderStudentComplaints(list) {
    const tbody = document.getElementById('studentComplaintsBody');
    if (!tbody) return;

    if (list.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="empty-table-cell">No student queries or problems submitted yet.</td></tr>';
      return;
    }

    tbody.innerHTML = list.map(c => {
      let badgeClass = 'badge-pending';
      if (c.status === 'RESOLVED') badgeClass = 'badge-verified';
      else if (c.status === 'IN_REVIEW') badgeClass = 'badge-correction';

      return `
        <tr>
          <td><code class="prn-code">${escapeHtml(c.prn_number)}</code></td>
          <td><strong>${escapeHtml(c.student_name || 'Anonymous')}</strong><br><small>${escapeHtml(c.department_name)}</small></td>
          <td>${escapeHtml(c.year)} &bull; Sem ${escapeHtml(c.semester)}</td>
          <td><span class="category-chip">${escapeHtml(c.category)}</span></td>
          <td><strong>${escapeHtml(c.subject)}</strong></td>
          <td class="desc-cell-wrap">${escapeHtml(c.description)}</td>
          <td><span class="status-badge ${badgeClass}">${escapeHtml(c.status)}</span></td>
          <td>
            <button type="button" class="verify-action-btn" data-id="${c.id}" data-subject="${escapeHtml(c.subject)}" data-status="${escapeHtml(c.status)}" data-note="${escapeHtml(c.resolution_note || '')}" onclick="window.AQM.openResolveModal(this.dataset.id, this.dataset.subject, this.dataset.status, this.dataset.note)">Action</button>
          </td>
        </tr>
      `;
    }).join('');
  }

  window.AQM.openResolveModal = function (id, title, status, note) {
    document.getElementById('resolveComplaintId').value = id;
    document.getElementById('resolveComplaintTitle').textContent = `Resolution for: "${title}"`;
    document.getElementById('resolveStatusSelect').value = status;
    document.getElementById('resolveNoteInput').value = note;
    document.getElementById('resolveComplaintModal').showModal();
  };

  // ==========================================
  // TAB 5: STUDENT REPORTS (Submitted by Faculty/HOD to Dean & Principal)
  // ==========================================
  function bindStudentReportsEvents() {
    const openBtn = document.getElementById('btnOpenNewStudentReportModal');
    const modal = document.getElementById('submitStudentReportModal');
    const form = document.getElementById('submitStudentReportForm');

    if (openBtn && modal) {
      openBtn.addEventListener('click', () => {
        modal.showModal();
      });
    }

    if (form) {
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const feedback = document.getElementById('studentReportFeedback');
        feedback.textContent = 'Submitting grievance...';
        feedback.style.color = '#5b16ee';

        const payload = {
          student_name: document.getElementById('repStudentName').value.trim(),
          prn_number: (document.getElementById('repPrn').value || '').trim(),
          class_year: document.getElementById('repClassYear').value.trim(),
          title: document.getElementById('repTitle').value.trim(),
          description: document.getElementById('repDescription').value.trim()
        };

        try {
          await apiFetch('/student-reports/', {
            method: 'POST',
            body: JSON.stringify(payload)
          });
          feedback.textContent = '✓ Grievance submitted directly to AQM Dean and Principal!';
          feedback.style.color = '#059669';
          showToast('Student grievance forwarded to AQM Dean & Principal.', 'success');
          setTimeout(() => {
            modal.close();
            form.reset();
            feedback.textContent = '';
            loadStudentReports();
          }, 1200);
        } catch (err) {
          feedback.textContent = err.message;
          feedback.style.color = '#dc2626';
        }
      });
    }

    const updateReportForm = document.getElementById('updateReportForm');
    if (updateReportForm) {
      updateReportForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const rid = document.getElementById('updateReportId').value;
        const newStatus = document.getElementById('updateReportStatusSelect').value;
        const actionTaken = (document.getElementById('updateReportActionInput').value || '').trim();

        try {
          await apiFetch(`/student-reports/${rid}/`, {
            method: 'PATCH',
            body: JSON.stringify({ status: newStatus, action_taken: actionTaken })
          });
          showToast('Student report updated successfully.', 'success');
          document.getElementById('updateReportModal').close();
          loadStudentReports();
        } catch (err) {
          showToast('Error: ' + err.message, 'error');
        }
      });
    }
  }

  async function loadStudentReports() {
    try {
      const res = await apiFetch('/student-reports/');
      const list = res.results || res;
      renderStudentReports(list);
    } catch (err) {
      showToast('Error loading student reports: ' + err.message, 'error');
    }
  }

  function renderStudentReports(list) {
    const tbody = document.getElementById('studentReportsTableBody');
    if (!tbody) return;

    if (list.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="empty-table-cell">No student reports or grievances filed yet.</td></tr>';
      return;
    }

    const isDeanOrPrin = State.user && (State.user.role === 'AQM_DEAN' || State.user.role === 'PRINCIPAL');

    tbody.innerHTML = list.map(r => {
      const rawSubName = r.submitted_by_name || 'Faculty Member';
      const subName = escapeHtml(rawSubName);
      const subRole = escapeHtml(r.submitted_by_role || 'FACULTY');
      const subDesig = escapeHtml(r.submitted_by_designation || 'Staff');
      const initials = escapeHtml(getInitials(rawSubName));

      let photoHtml = '';
      const pSrc = getPhotoUrl(r.submitted_by_photo);
      if (pSrc) {
        photoHtml = `<img src="${escapeHtml(pSrc)}" alt="${subName}" class="table-thumb" onerror="this.onerror=null;this.parentElement.innerHTML='<span class=\\'thumb-initials\\'>${initials}</span>'">`;
      } else {
        photoHtml = `<span class="thumb-initials">${initials}</span>`;
      }

      let badgeClass = 'badge-pending';
      if (r.status === 'RESOLVED') badgeClass = 'badge-verified';
      else if (r.status === 'REVIEWED') badgeClass = 'badge-correction';

      let decisionBtn = '-';
      if (isDeanOrPrin) {
        decisionBtn = `<button type="button" class="verify-action-btn" data-id="${r.id}" data-title="${escapeHtml(r.title)}" data-status="${escapeHtml(r.status)}" data-action="${escapeHtml(r.action_taken || '')}" onclick="window.AQM.updateStudentReportStatus(this.dataset.id, this.dataset.title, this.dataset.status, this.dataset.action)">Take Action</button>`;
      }

      const dateStr = r.created_at ? new Date(r.created_at).toLocaleDateString() : '-';

      return `
        <tr>
          <td>
            <div class="submitter-profile-cell">
              <div class="table-avatar-wrap">${photoHtml}</div>
              <div class="submitter-meta">
                <strong>${subName}</strong>
                <span class="role-pill-badge ${subRole}">${subRole}</span>
                <small>${subDesig}</small>
              </div>
            </div>
          </td>
          <td>${escapeHtml(r.class_year)}</td>
          <td><strong>${escapeHtml(r.student_name)}</strong><br><small>${escapeHtml(r.prn_number || 'PRN Not Specified')}</small></td>
          <td><strong>${escapeHtml(r.title)}</strong></td>
          <td class="desc-cell-wrap">${escapeHtml(r.description)}</td>
          <td>${escapeHtml(dateStr)}</td>
          <td>
            <span class="status-badge ${badgeClass}">${escapeHtml(r.status)}</span>
            ${r.action_taken ? `<div class="reviewer-note"><strong>Action:</strong> ${escapeHtml(r.action_taken)}</div>` : ''}
          </td>
          <td>${decisionBtn}</td>
        </tr>
      `;
    }).join('');
  }

  window.AQM.updateStudentReportStatus = function (id, title, currentStatus, currentAction) {
    document.getElementById('updateReportId').value = id;
    document.getElementById('updateReportModalTitle').textContent = `Report: "${title}"`;
    document.getElementById('updateReportStatusSelect').value = currentStatus || 'REVIEWED';
    document.getElementById('updateReportActionInput').value = currentAction || '';
    document.getElementById('updateReportModal').showModal();
  };

  // ==========================================
  // TAB 6: 📥 ACCOUNT REQUESTS & FACULTY GENERATION (AQM Dean Only)
  // ==========================================
  function bindAccountRequestsEvents() {
    const refreshBtn = document.getElementById('refreshAccountRequestsBtn');
    if (refreshBtn) {
      refreshBtn.addEventListener('click', () => loadAccountRequests());
    }

    const genForm = document.getElementById('generateFacultyForm');
    if (genForm) {
      genForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const msg = document.getElementById('genFacultyFeedbackMsg');
        msg.textContent = 'Generating credentials...';
        msg.style.color = '#5b16ee';

        const payload = {
          first_name: document.getElementById('genFirstName').value.trim(),
          last_name: document.getElementById('genLastName').value.trim(),
          role: document.getElementById('genRole').value,
          department: parseInt(document.getElementById('genDept').value, 10),
          designation: document.getElementById('genDesignation').value.trim(),
          qualification: document.getElementById('genQualification').value.trim(),
          employee_id: document.getElementById('genEmpId').value.trim(),
          email: document.getElementById('genEmail').value.trim()
        };

        const formData = new FormData();
        formData.append('first_name', payload.first_name);
        formData.append('last_name', payload.last_name);
        formData.append('role', payload.role);
        formData.append('department', payload.department);
        formData.append('designation', payload.designation);
        formData.append('qualification', payload.qualification);
        formData.append('employee_id', payload.employee_id);
        formData.append('email', payload.email);

        const fileInput = document.getElementById('genPhotoFile');
        if (fileInput && fileInput.files && fileInput.files[0]) {
          formData.append('photo_file', fileInput.files[0]);
        }

        try {
          const res = await apiFetch('/staff/generate/', {
            method: 'POST',
            body: formData
          });

          msg.innerHTML = `
            <div class="credentials-generated-box">
              <strong>Account Successfully Created</strong><br>
              <span>Login ID: <code>${escapeHtml(res.login_id)}</code></span> | 
              <span>Temporary Password: <code>${escapeHtml(res.password)}</code></span><br>
              <small>Share these credentials with ${escapeHtml(res.name)}. Password change required on first login.</small>
            </div>
          `;
          msg.style.color = '#059669';
          showToast(`Account generated: ${res.login_id}`, 'success');
          genForm.reset();
        } catch (err) {
          msg.textContent = err.message;
          msg.style.color = '#dc2626';
        }
      });
    }
  }

  async function loadAccountRequests() {
    try {
      const res = await apiFetch('/login-requests/');
      const list = res.results || res;
      renderAccountRequests(list);
    } catch (err) {
      showToast('Error loading requests: ' + err.message, 'error');
    }
  }

  function renderAccountRequests(list) {
    const tbody = document.getElementById('accountRequestsBody');
    if (!tbody) return;

    if (list.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="empty-table-cell">No pending account requests.</td></tr>';
      return;
    }

    tbody.innerHTML = list.map(req => {
      let badgeClass = 'badge-pending';
      if (req.status === 'APPROVED') badgeClass = 'badge-verified';
      else if (req.status === 'REJECTED') badgeClass = 'badge-rejected';

      const isPending = req.status === 'PENDING';

      let actionBtns = '';
      if (isPending) {
        actionBtns = `
          <div class="table-actions-inline">
            <button type="button" class="small-action-btn activate" onclick="window.AQM.approveAccountRequest(${req.id})">Approve</button>
            <button type="button" class="small-action-btn delete" onclick="window.AQM.rejectAccountRequest(${req.id})">Reject</button>
          </div>
        `;
      } else if (req.status === 'APPROVED') {
        actionBtns = `<button type="button" class="small-action-btn edit" data-name="${escapeHtml(req.full_name || '')}" data-email="${escapeHtml(req.email || '')}" data-dept="${escapeHtml(req.department || 1)}" data-desig="${escapeHtml(req.designation || '')}" data-qual="${escapeHtml(req.qualification || '')}" onclick="window.AQM.prefillFacultyGen(this.dataset.name, this.dataset.email, this.dataset.dept, this.dataset.desig, this.dataset.qual)">Gen Login</button>`;
      } else {
        actionBtns = '-';
      }

      return `
        <tr>
          <td><strong>${escapeHtml(req.full_name)}</strong></td>
          <td>${escapeHtml(req.email)}</td>
          <td>${escapeHtml(req.designation || 'Faculty')}<br><small>${escapeHtml(req.department_name || '')}</small></td>
          <td>${escapeHtml(req.qualification || 'N/A')}</td>
          <td>${escapeHtml(req.reason || 'Requested portal access')}</td>
          <td><span class="status-badge ${badgeClass}">${escapeHtml(req.status)}</span></td>
          <td>${actionBtns}</td>
        </tr>
      `;
    }).join('');
  }

  window.AQM.approveAccountRequest = async function (id) {
    try {
      await apiFetch(`/login-requests/${id}/approve/`, { method: 'POST' });
      showToast('Request approved by AQM Dean.', 'success');
      loadAccountRequests();
    } catch (err) {
      showToast('Approval failed: ' + err.message, 'error');
    }
  };

  window.AQM.rejectAccountRequest = async function (id) {
    try {
      await apiFetch(`/login-requests/${id}/reject/`, { method: 'POST' });
      showToast('Request rejected.', 'info');
      loadAccountRequests();
    } catch (err) {
      showToast('Rejection failed: ' + err.message, 'error');
    }
  };

  window.AQM.prefillFacultyGen = function (name, email, deptId, desig, qual) {
    const parts = name.split(' ');
    document.getElementById('genFirstName').value = parts[0] || name;
    document.getElementById('genLastName').value = parts.slice(1).join(' ') || '';
    document.getElementById('genEmail').value = email || '';
    document.getElementById('genDept').value = deptId || 1;
    document.getElementById('genDesignation').value = desig || '';
    document.getElementById('genQualification').value = qual || '';

    // Scroll to generate form
    document.getElementById('generateFacultyForm').scrollIntoView({ behavior: 'smooth' });
    showToast('Prefilled details from approved request.');
  };

  // ==========================================
  // NAME CHANGE REQUESTS (AQM Dean Authority)
  // ==========================================
  async function loadNameChangeRequests() {
    if (!State.user) return;
    try {
      const res = await apiFetch('/name-change-requests/');
      const list = res.results || res;

      if (State.user.role === 'AQM_DEAN') {
        renderNameChangeRequests(list);
      }

      // If current user has a pending request, display status badge in My Profile
      const myPending = list.find(r => r.status === 'PENDING' && r.user === State.user.id);
      const notice = document.getElementById('pendingNameNotice');
      const textSpan = document.getElementById('pendingNameText');
      if (notice && textSpan) {
        if (myPending) {
          notice.style.display = 'inline-block';
          textSpan.textContent = `${myPending.requested_first_name} ${myPending.requested_last_name}`.trim();
        } else {
          notice.style.display = 'none';
        }
      }
    } catch (err) {
      console.warn('Name change requests fetch failed:', err.message);
    }
  }

  function renderNameChangeRequests(list) {
    const tbody = document.getElementById('nameChangeRequestsBody');
    if (!tbody) return;

    if (list.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="empty-table-cell">No pending staff name correction requests.</td></tr>';
      return;
    }

    tbody.innerHTML = list.map(req => {
      let badgeClass = 'badge-pending';
      if (req.status === 'APPROVED') badgeClass = 'badge-verified';
      else if (req.status === 'REJECTED') badgeClass = 'badge-rejected';

      const isPending = req.status === 'PENDING';
      let actionBtns = '-';
      if (isPending) {
        actionBtns = `
          <div class="table-actions-inline">
            <button type="button" class="small-action-btn activate" onclick="window.AQM.approveNameChange(${req.id})">Approve</button>
            <button type="button" class="small-action-btn delete" onclick="window.AQM.rejectNameChange(${req.id})">Reject</button>
          </div>
        `;
      }

      const currentName = escapeHtml(`${req.current_first_name || ''} ${req.current_last_name || ''}`.trim() || '—');
      const requestedName = escapeHtml(`${req.requested_first_name || ''} ${req.requested_last_name || ''}`.trim());

      return `
        <tr>
          <td><strong>${escapeHtml(req.username)}</strong><br><small>${escapeHtml(req.user_designation || 'Staff')}</small></td>
          <td><span class="role-pill-badge ${escapeHtml(req.user_role)}">${escapeHtml(req.user_role.replace('_', ' '))}</span></td>
          <td>${currentName}</td>
          <td><strong style="color:#059669;">${requestedName}</strong></td>
          <td>${escapeHtml(req.reason || 'Name correction request')}</td>
          <td><span class="status-badge ${badgeClass}">${escapeHtml(req.status)}</span></td>
          <td>${actionBtns}</td>
        </tr>
      `;
    }).join('');
  }

  window.AQM.approveNameChange = async function (id) {
    try {
      const res = await apiFetch(`/name-change-requests/${id}/approve/`, { method: 'POST' });
      showToast(res.detail || 'Name change approved successfully.', 'success');
      loadNameChangeRequests();
      loadStaffDirectory();
      if (State.user) {
        const me = await apiFetch('/auth/me/');
        State.user = me;
      }
    } catch (err) {
      showToast('Approval failed: ' + err.message, 'error');
    }
  };

  window.AQM.rejectNameChange = async function (id) {
    try {
      const res = await apiFetch(`/name-change-requests/${id}/reject/`, { method: 'POST' });
      showToast('Name change request rejected.', 'info');
      loadNameChangeRequests();
    } catch (err) {
      showToast('Rejection failed: ' + err.message, 'error');
    }
  };

  // ==========================================
  // TAB 7: 📊 QUALITY PROGRESS MATRIX (Dean & Principal)
  // ==========================================
  async function loadProgressMatrix() {
    try {
      const data = await apiFetch('/reports/staff-progress/');
      renderProgressMatrix(data);
    } catch (err) {
      showToast('Error loading progress matrix: ' + err.message, 'error');
    }
  }

  function renderProgressMatrix(data) {
    const tbody = document.getElementById('progressMatrixBody');
    if (!tbody) return;

    if (!data || data.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="empty-table-cell">No compliance metrics available.</td></tr>';
      return;
    }

    tbody.innerHTML = data.map(m => {
      const pct = m.submitted_percent || 0;
      let barColor = '#ef4444';
      if (pct >= 80) barColor = '#10b981';
      else if (pct >= 50) barColor = '#f59e0b';

      return `
        <tr>
          <td><strong>${escapeHtml(m.name)}</strong><br><small><code>${escapeHtml(m.login_id)}</code></small></td>
          <td>${escapeHtml(m.department)}</td>
          <td><span class="role-pill-badge ${escapeHtml(m.role)}">${escapeHtml(m.role)}</span></td>
          <td>${escapeHtml(m.expected_items)}</td>
          <td>${escapeHtml(m.submitted_items)}</td>
          <td><span class="status-badge badge-verified">${escapeHtml(m.verified_items)}</span></td>
          <td><span class="status-badge badge-correction">${escapeHtml(m.correction_items)}</span></td>
          <td>
            <div class="matrix-percent-cell">
              <strong>${pct}%</strong>
              <div class="mini-progress-track">
                <div class="mini-progress-fill" style="width:${pct}%; background:${barColor};"></div>
              </div>
            </div>
          </td>
        </tr>
      `;
    }).join('');
  }

  // ==========================================
  // TAB 8: 👤 MY PROFILE & PHOTO UPLOAD
  // ==========================================
  function bindProfileEvents() {
    // Profile photo upload form
    const photoForm = document.getElementById('uploadProfilePhotoForm');
    if (photoForm) {
      photoForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const fileInput = document.getElementById('profilePhotoFileInput');
        const feedback = document.getElementById('photoUploadFeedback');

        if (!fileInput.files || !fileInput.files[0]) {
          feedback.textContent = 'Please select an image file.';
          feedback.style.color = '#dc2626';
          return;
        }

        const formData = new FormData();
        formData.append('photo', fileInput.files[0]);

        feedback.textContent = 'Uploading profile photo...';
        feedback.style.color = '#5b16ee';

        try {
          const res = await apiFetch('/auth/upload-photo/', {
            method: 'POST',
            body: formData
          });

          feedback.textContent = '✓ ' + (res.detail || 'Photo updated successfully!');
          feedback.style.color = '#059669';
          showToast('Profile photo updated successfully!', 'success');

          // Update user state and UI
          if (State.user) State.user.photo = res.photo;
          loadProfileTab();

          // Also update banner photo
          const bannerImg = document.getElementById('bannerAvatarImg');
          const bannerInitials = document.getElementById('bannerAvatarInitials');
          if (bannerImg) {
            bannerImg.src = `${MEDIA_BASE}${res.photo}`;
            bannerImg.style.display = 'block';
            if (bannerInitials) bannerInitials.style.display = 'none';
          }
        } catch (err) {
          feedback.textContent = err.message;
          feedback.style.color = '#dc2626';
        }
      });
    }

    // Change Password Form
    const passForm = document.getElementById('changePasswordForm');
    if (passForm) {
      passForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const oldPass = document.getElementById('oldPasswordInput').value;
        const newPass = document.getElementById('newPasswordInput').value;
        const msg = document.getElementById('changePassFeedback');

        msg.textContent = 'Updating password...';
        msg.style.color = '#5b16ee';

        try {
          const res = await apiFetch('/auth/change-password/', {
            method: 'POST',
            body: JSON.stringify({ old_password: oldPass, new_password: newPass })
          });
          msg.textContent = '✓ ' + (res.detail || 'Password updated successfully!');
          msg.style.color = '#059669';
          showToast('Password updated successfully.', 'success');
          passForm.reset();
        } catch (err) {
          msg.textContent = err.message;
          msg.style.color = '#dc2626';
        }
      });
    }

    // Request Name Change (Available to All Logged In Accounts)
    const openEditNameBtn = document.getElementById('openEditNameModalBtn');
    const editNameDialog = document.getElementById('editNameRequestDialog');
    if (openEditNameBtn && editNameDialog) {
      openEditNameBtn.addEventListener('click', () => {
        if (!State.user) return;
        const curName = `${State.user.first_name || ''} ${State.user.last_name || ''}`.trim() || State.user.username;
        const curInput = document.getElementById('reqCurrentNameDisplay');
        if (curInput) curInput.value = curName;
        const fInput = document.getElementById('reqNewFirstName');
        if (fInput) fInput.value = State.user.first_name || '';
        const lInput = document.getElementById('reqNewLastName');
        if (lInput) lInput.value = State.user.last_name || '';
        const rInput = document.getElementById('reqNameChangeReason');
        if (rInput) rInput.value = '';
        const msg = document.getElementById('nameChangeFeedbackMsg');
        if (msg) msg.textContent = '';
        editNameDialog.showModal();
      });
    }

    const editNameForm = document.getElementById('editNameRequestForm');
    if (editNameForm) {
      editNameForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const msg = document.getElementById('nameChangeFeedbackMsg');
        const reqFirst = document.getElementById('reqNewFirstName').value.trim();
        const reqLast = document.getElementById('reqNewLastName').value.trim();
        const reason = document.getElementById('reqNameChangeReason').value.trim();

        if (!reqFirst) {
          if (msg) {
            msg.textContent = 'Requested first name is required.';
            msg.style.color = '#dc2626';
          }
          return;
        }

        if (msg) {
          msg.textContent = 'Submitting request to AQM Dean...';
          msg.style.color = '#5b16ee';
        }

        try {
          await apiFetch('/name-change-requests/', {
            method: 'POST',
            body: JSON.stringify({
              requested_first_name: reqFirst,
              requested_last_name: reqLast,
              reason: reason
            })
          });
          if (msg) {
            msg.textContent = '✓ Request submitted successfully to AQM Dean for approval.';
            msg.style.color = '#059669';
          }
          showToast('Name change request submitted to AQM Dean.', 'success');
          setTimeout(() => {
            editNameDialog.close();
            loadNameChangeRequests();
          }, 1800);
        } catch (err) {
          if (msg) {
            msg.textContent = err.message;
            msg.style.color = '#dc2626';
          }
        }
      });
    }

    // AQM Dean Live Credentials PDF Download
    async function downloadCredentialsPdf() {
      if (!State.user || State.user.role !== 'AQM_DEAN') {
        showToast('Only AQM Dean can download the credentials directory.', 'error');
        return;
      }
      showToast('Generating updated credentials directory PDF...', 'info');
      try {
        const res = await fetch(`${API_BASE}/staff/credentials-pdf/`, {
          headers: {
            'Authorization': `Bearer ${State.accessToken}`
          }
        });
        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.detail || 'Failed to download credentials PDF');
        }
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'VVPIET_AQM_Credentials_List.pdf';
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
        showToast('Credentials PDF downloaded successfully.', 'success');
      } catch (err) {
        showToast('Download failed: ' + err.message, 'error');
      }
    }

    const deanDownloadBtn = document.getElementById('deanDownloadPdfBtn');
    if (deanDownloadBtn) {
      deanDownloadBtn.addEventListener('click', downloadCredentialsPdf);
    }

    const staffTabPdfBtn = document.getElementById('staffTabDownloadPdfBtn');
    if (staffTabPdfBtn) {
      staffTabPdfBtn.addEventListener('click', downloadCredentialsPdf);
    }
  }

  function loadProfileTab() {
    const user = State.user;
    if (!user) return;

    const fullName = `${user.first_name || ''} ${user.last_name || ''}`.trim() || user.username;
    const initials = getInitials(fullName);

    document.getElementById('profileFullName').textContent = fullName;
    document.getElementById('profileDesignation').textContent = user.designation || 'Staff Member';
    document.getElementById('profileRoleBadge').textContent = user.role.replace('_', ' ');
    document.getElementById('profileEmail').textContent = user.email || 'None';
    document.getElementById('profileEmpId').textContent = user.employee_id || 'None';
    document.getElementById('profileDept').textContent = user.department_name || 'VVP Solapur';
    document.getElementById('profileQual').textContent = user.qualification || 'N/A';
    document.getElementById('profilePhone').textContent = user.phone || 'N/A';
    document.getElementById('profileExp').textContent = user.experience || 'N/A';

    // Show credentials PDF card only to AQM Dean
    const deanPdfCard = document.getElementById('deanCredentialsDownloadCard');
    if (deanPdfCard) {
      deanPdfCard.style.display = (user.role === 'AQM_DEAN') ? 'block' : 'none';
    }

    loadNameChangeRequests();

    const largeImg = document.getElementById('profileLargeImg');
    const largeInitials = document.getElementById('profileLargeInitials');

    const resolvedProfilePhoto = getPhotoUrl(user.photo);
    if (resolvedProfilePhoto && largeImg) {
      largeImg.onerror = () => {
        largeImg.style.display = 'none';
        if (largeInitials) {
          largeInitials.textContent = initials;
          largeInitials.style.display = 'flex';
        }
      };
      largeImg.src = resolvedProfilePhoto;
      largeImg.style.display = 'block';
      if (largeInitials) largeInitials.style.display = 'none';
    } else {
      if (largeImg) largeImg.style.display = 'none';
      if (largeInitials) {
        largeInitials.textContent = initials;
        largeInitials.style.display = 'flex';
      }
    }
  }

  function bindNavigationEvents() {
    // Navigation bar handling if needed
  }

})();
