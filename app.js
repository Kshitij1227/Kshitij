'use strict';

// --- State ---
let tenureType = 'months';

const $ = id => document.getElementById(id);

// --- Sync sliders with number inputs ---
function syncSlider(inputId, sliderId) {
  const input = $(inputId);
  const slider = $(sliderId);
  input.addEventListener('input', () => {
    slider.value = input.value;
    calculate();
  });
  slider.addEventListener('input', () => {
    input.value = slider.value;
    calculate();
  });
}

syncSlider('loanAmount', 'loanAmountSlider');
syncSlider('interestRate', 'interestRateSlider');
syncSlider('loanTenure', 'loanTenureSlider');

// --- Tenure type toggle ---
function setTenureType(type) {
  tenureType = type;
  const isMonths = type === 'months';
  $('monthsBtn').classList.toggle('active', isMonths);
  $('yearsBtn').classList.toggle('active', !isMonths);
  $('tenureUnit').textContent = isMonths ? 'Mo' : 'Yr';

  const slider = $('loanTenureSlider');
  const input = $('loanTenure');

  if (isMonths) {
    slider.min = 1; slider.max = 360; slider.step = 1;
    $('tenureMin').textContent = '1 Mo';
    $('tenureMax').textContent = '360 Mo';
    const years = parseFloat(input.value) || 5;
    input.value = Math.min(360, Math.round(years * 12));
    slider.value = input.value;
  } else {
    slider.min = 1; slider.max = 30; slider.step = 1;
    $('tenureMin').textContent = '1 Yr';
    $('tenureMax').textContent = '30 Yr';
    const months = parseFloat(input.value) || 60;
    input.value = Math.max(1, Math.round(months / 12));
    slider.value = input.value;
  }
  calculate();
}

// --- EMI Calculation ---
function calcEMI(principal, annualRate, months) {
  if (annualRate === 0) return principal / months;
  const r = annualRate / 12 / 100;
  return principal * r * Math.pow(1 + r, months) / (Math.pow(1 + r, months) - 1);
}

function getTenureMonths() {
  const val = parseFloat($('loanTenure').value) || 1;
  return tenureType === 'years' ? Math.round(val * 12) : Math.round(val);
}

function formatINR(n) {
  if (n >= 1e7) return '₹' + (n / 1e7).toFixed(2) + ' Cr';
  if (n >= 1e5) return '₹' + (n / 1e5).toFixed(2) + ' L';
  return '₹' + Math.round(n).toLocaleString('en-IN');
}

function animateValue(el, value) {
  el.textContent = value;
  el.classList.remove('animating');
  void el.offsetWidth;
  el.classList.add('animating');
}

// --- Donut chart ---
const CIRCUMFERENCE = 2 * Math.PI * 80; // 502.65

function updateDonut(principal, interest) {
  const total = principal + interest;
  if (total === 0) return;

  const principalFrac = principal / total;
  const interestFrac = interest / total;

  const pLen = principalFrac * CIRCUMFERENCE;
  const iLen = interestFrac * CIRCUMFERENCE;

  $('donutPrincipal').setAttribute('stroke-dasharray', `${pLen} ${CIRCUMFERENCE - pLen}`);
  $('donutPrincipal').setAttribute('stroke-dashoffset', 0);

  $('donutInterest').setAttribute('stroke-dasharray', `${iLen} ${CIRCUMFERENCE - iLen}`);
  $('donutInterest').setAttribute('stroke-dashoffset', -pLen);

  const interestPct = Math.round(interestFrac * 100);
  $('interestPct').textContent = interestPct + '%';
}

// --- Main calculate ---
function calculate() {
  const principal = parseFloat($('loanAmount').value) || 0;
  const rate = parseFloat($('interestRate').value) || 0;
  const months = getTenureMonths();

  const emi = calcEMI(principal, rate, months);
  const totalPayment = emi * months;
  const totalInterest = totalPayment - principal;

  animateValue($('emiAmount'), formatINR(emi));
  animateValue($('principalAmount'), formatINR(principal));
  animateValue($('totalInterest'), formatINR(totalInterest));
  animateValue($('totalPayment'), formatINR(totalPayment));

  updateDonut(principal, totalInterest);

  if (!$('amortizationContainer').classList.contains('hidden')) {
    renderAmortization();
  }
}

// --- Amortization ---
function buildMonthlySchedule(principal, rate, months) {
  const r = rate / 12 / 100;
  const emi = calcEMI(principal, rate, months);
  let balance = principal;
  const rows = [];

  for (let i = 1; i <= months; i++) {
    const interest = balance * r;
    const principalPaid = emi - interest;
    balance = Math.max(0, balance - principalPaid);
    const date = new Date();
    date.setMonth(date.getMonth() + i);
    rows.push({
      num: i,
      period: date.toLocaleString('default', { month: 'short', year: 'numeric' }),
      emi,
      principal: principalPaid,
      interest,
      balance
    });
  }
  return rows;
}

function buildYearlySchedule(monthly) {
  const yearly = {};
  monthly.forEach(row => {
    const year = row.period.split(' ')[1];
    if (!yearly[year]) yearly[year] = { year, emi: 0, principal: 0, interest: 0, balance: 0, count: 0 };
    yearly[year].emi += row.emi;
    yearly[year].principal += row.principal;
    yearly[year].interest += row.interest;
    yearly[year].balance = row.balance;
    yearly[year].count++;
  });
  return Object.values(yearly).map((y, i) => ({
    num: i + 1,
    period: y.year,
    emi: y.emi,
    principal: y.principal,
    interest: y.interest,
    balance: y.balance
  }));
}

function renderAmortization() {
  const principal = parseFloat($('loanAmount').value) || 0;
  const rate = parseFloat($('interestRate').value) || 0;
  const months = getTenureMonths();
  const viewMode = $('amortView').value;

  const monthly = buildMonthlySchedule(principal, rate, months);
  const rows = viewMode === 'yearly' ? buildYearlySchedule(monthly) : monthly;

  const tbody = $('amortBody');
  tbody.innerHTML = rows.map(r => `
    <tr>
      <td>${r.num}</td>
      <td>${r.period}</td>
      <td>${formatINR(r.emi)}</td>
      <td>${formatINR(r.principal)}</td>
      <td class="interest-cell">${formatINR(r.interest)}</td>
      <td class="balance-cell">${formatINR(r.balance)}</td>
    </tr>
  `).join('');
}

function toggleAmortization() {
  const container = $('amortizationContainer');
  const btn = $('toggleAmortization');
  const isHidden = container.classList.toggle('hidden');
  btn.textContent = isHidden
    ? 'View Amortization Schedule ▼'
    : 'Hide Amortization Schedule ▲';
  if (!isHidden) renderAmortization();
}

// --- Init ---
calculate();
