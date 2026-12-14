"use strict";

let accessToken = null;
let currentCustomer = null;
let accounts = [];
let transactions = [];
let movementType = "deposit";
let toastTimer = null;

const byId = (id) => document.getElementById(id);

function escapeHtml(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, function (character) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[character];
  });
}

async function api(path, options) {
  const settings = options || {};
  const headers = { "Accept": "application/json" };
  if (settings.body !== undefined) headers["Content-Type"] = "application/json";
  if (accessToken) headers["Authorization"] = "Bearer " + accessToken;
  const response = await fetch(path, {
    method: settings.method || "GET",
    headers: headers,
    body: settings.body === undefined ? undefined : JSON.stringify(settings.body)
  });
  const data = await response.json().catch(function () { return {}; });
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : "Request failed. Please try again.";
    throw new Error(detail);
  }
  return data;
}

function notify(message, isError) {
  const toast = byId("toast");
  toast.textContent = message;
  toast.classList.toggle("error", Boolean(isError));
  toast.classList.add("show");
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(function () { toast.classList.remove("show"); }, 3600);
}

function money(value, currency) {
  const amount = Number(value || 0);
  try {
    return new Intl.NumberFormat("en-IN", {
      style: "currency", currency: currency || "INR", maximumFractionDigits: 2
    }).format(amount);
  } catch (_) {
    return amount.toFixed(2) + " " + (currency || "");
  }
}

function displayDate(value) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "—" : new Intl.DateTimeFormat("en-IN", {
    day: "2-digit", month: "short", year: "numeric"
  }).format(date);
}

function setAuthTab(tab) {
  document.querySelectorAll("[data-auth-tab]").forEach(function (button) {
    button.classList.toggle("active", button.dataset.authTab === tab);
  });
  byId("loginForm").classList.toggle("hidden", tab !== "login");
  byId("registerForm").classList.toggle("hidden", tab !== "register");
  byId("authHeading").textContent = tab === "login" ? "Good to see you." : "Let’s get you started.";
  byId("authSub").textContent = tab === "login"
    ? "Sign in to your banking workspace."
    : "Create a customer profile for this demo.";
}

async function enterDashboard(token) {
  accessToken = token;
  try {
    currentCustomer = await api("/customers/me");
    accounts = await api("/accounts");
    await loadTransactions();
    renderDashboard();
    byId("authView").classList.add("hidden");
    byId("appView").classList.remove("hidden");
  } catch (error) {
    accessToken = null;
    throw error;
  }
}

async function loadTransactions() {
  const batches = await Promise.all(accounts.map(async function (account) {
    try {
      return await api("/accounts/" + encodeURIComponent(account.id) + "/transactions?limit=20&offset=0");
    } catch (_) {
      return [];
    }
  }));
  transactions = batches.flat().sort(function (left, right) {
    return new Date(right.created_at).getTime() - new Date(left.created_at).getTime();
  }).slice(0, 20);
}

function renderAccounts() {
  const list = byId("accountList");
  const select = byId("accountSelect");
  byId("accountCount").textContent = String(accounts.length);

  if (!accounts.length) {
    list.innerHTML = '<div class="empty-state">You don’t have an account yet. Open a savings account to get started.</div>';
    select.innerHTML = '<option value="">Open an account to begin</option>';
    select.disabled = true;
    byId("totalBalance").textContent = money(0, "INR");
    byId("balanceHint").textContent = "No accounts yet";
    return;
  }

  select.disabled = false;
  select.innerHTML = accounts.map(function (account) {
    return '<option value="' + escapeHtml(account.id) + '">' +
      escapeHtml(account.account_type) + " · •••• " +
      escapeHtml(String(account.account_number).slice(-4)) +
      " · " + escapeHtml(account.currency) + "</option>";
  }).join("");

  list.innerHTML = accounts.map(function (account) {
    return '<article class="account-card">' +
      '<div class="account-card-top"><div class="account-type">◈ &nbsp; ' + escapeHtml(account.account_type) + ' account</div>' +
      '<span class="status">' + escapeHtml(account.status) + '</span></div>' +
      '<div class="account-balance-label">Available balance</div>' +
      '<div class="account-balance">' + escapeHtml(money(account.balance, account.currency)) + '</div>' +
      '<div class="account-number">•••• &nbsp;' + escapeHtml(String(account.account_number).slice(-4)) + '</div>' +
      '</article>';
  }).join("");

  const currencies = Array.from(new Set(accounts.map(function (account) { return account.currency; })));
  if (currencies.length === 1) {
    const total = accounts.reduce(function (sum, account) { return sum + Number(account.balance); }, 0);
    byId("totalBalance").textContent = money(total, currencies[0]);
    byId("balanceHint").textContent = "Across " + accounts.length + (accounts.length === 1 ? " account" : " accounts");
  } else {
    byId("totalBalance").textContent = "Multiple currencies";
    byId("balanceHint").textContent = "See each account for its balance";
  }
}

function transactionLabel(type) {
  return {
    deposit: "Deposit received",
    withdrawal: "Cash withdrawal",
    transfer_in: "Transfer received",
    transfer_out: "Transfer sent"
  }[type] || "Account activity";
}

function renderTransactions() {
  const body = byId("activityRows");
  byId("activityCount").textContent = String(transactions.length);
  byId("emptyActivity").classList.toggle("hidden", transactions.length !== 0);
  body.innerHTML = transactions.map(function (item) {
    const account = accounts.find(function (candidate) { return candidate.id === item.account_id; });
    const incoming = item.transaction_type === "deposit" || item.transaction_type === "transfer_in";
    const sign = incoming ? "+" : "−";
    const icon = incoming ? "↓" : "↑";
    const reference = account ? String(account.account_number).slice(-4) : String(item.account_id);
    const currency = account ? account.currency : "INR";
    return "<tr>" +
      '<td><div class="activity-name"><span class="activity-icon">' + icon + '</span><span>' +
      escapeHtml(transactionLabel(item.transaction_type)) +
      '<div class="activity-sub">' + escapeHtml(item.description || "Account transaction") + "</div></span></div></td>" +
      "<td>•••• " + escapeHtml(reference) + "</td>" +
      "<td>" + escapeHtml(displayDate(item.created_at)) + "</td>" +
      '<td class="' + (incoming ? "amount-in" : "amount-out") + '">' +
      sign + escapeHtml(money(item.amount, currency)) + "</td>" +
      "<td>" + escapeHtml(money(item.balance_after, currency)) + "</td>" +
      "</tr>";
  }).join("");
}

function renderDashboard() {
  const firstName = currentCustomer.full_name.trim().split(/\s+/)[0] || "there";
  byId("customerName").textContent = firstName;
  byId("avatar").textContent = currentCustomer.full_name.trim().split(/\s+/).slice(0, 2)
    .map(function (part) { return part[0] || ""; }).join("").toUpperCase();
  byId("todayLabel").textContent = new Intl.DateTimeFormat("en-IN", {
    weekday: "short", day: "numeric", month: "short", year: "numeric"
  }).format(new Date());
  renderAccounts();
  renderTransactions();
}

async function refreshDashboard() {
  accounts = await api("/accounts");
  await loadTransactions();
  renderDashboard();
}

document.querySelectorAll("[data-auth-tab]").forEach(function (button) {
  button.addEventListener("click", function () { setAuthTab(button.dataset.authTab); });
});

byId("loginForm").addEventListener("submit", async function (event) {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button[type=submit]");
  button.disabled = true;
  try {
    const result = await api("/auth/login", {
      method: "POST",
      body: { email: byId("loginEmail").value.trim(), password: byId("loginPassword").value }
    });
    await enterDashboard(result.access_token);
    notify("Welcome back, " + currentCustomer.full_name.split(/\s+/)[0] + ".");
  } catch (error) {
    notify(error.message, true);
  } finally {
    button.disabled = false;
  }
});

byId("registerForm").addEventListener("submit", async function (event) {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button[type=submit]");
  button.disabled = true;
  try {
    const result = await api("/customers/register", {
      method: "POST",
      body: {
        full_name: byId("registerName").value.trim(),
        email: byId("registerEmail").value.trim(),
        phone: byId("registerPhone").value.trim() || null,
        password: byId("registerPassword").value
      }
    });
    byId("loginEmail").value = result.email;
    byId("registerPassword").value = "";
    setAuthTab("login");
    notify("Profile created. Sign in to continue.");
  } catch (error) {
    notify(error.message, true);
  } finally {
    button.disabled = false;
  }
});

byId("openAccountButton").addEventListener("click", async function (event) {
  const button = event.currentTarget;
  button.disabled = true;
  try {
    await api("/accounts", {
      method: "POST", body: { account_type: "savings", currency: "INR" }
    });
    await refreshDashboard();
    notify("Savings account opened.");
  } catch (error) {
    notify(error.message, true);
  } finally {
    button.disabled = false;
  }
});

document.querySelectorAll("[data-movement]").forEach(function (button) {
  button.addEventListener("click", function () {
    movementType = button.dataset.movement;
    document.querySelectorAll("[data-movement]").forEach(function (item) {
      item.classList.toggle("active", item === button);
    });
    byId("movementButton").innerHTML = movementType === "deposit"
      ? 'Continue to deposit <span>→</span>'
      : 'Continue to withdrawal <span>→</span>';
    byId("actionHelp").textContent = movementType === "deposit"
      ? "Add funds to your selected account."
      : "Withdraw available funds from your selected account.";
  });
});

byId("movementForm").addEventListener("submit", async function (event) {
  event.preventDefault();
  if (!accounts.length) {
    notify("Open a savings account first.", true);
    return;
  }
  const accountId = byId("accountSelect").value;
  const button = byId("movementButton");
  button.disabled = true;
  try {
    await api("/accounts/" + encodeURIComponent(accountId) + "/" + movementType, {
      method: "POST",
      body: {
        amount: byId("amountInput").value,
        description: byId("descriptionInput").value.trim() || null
      }
    });
    byId("amountInput").value = "";
    byId("descriptionInput").value = "";
    await refreshDashboard();
    notify(movementType === "deposit" ? "Deposit completed." : "Withdrawal completed.");
  } catch (error) {
    notify(error.message, true);
  } finally {
    button.disabled = false;
  }
});

byId("logoutButton").addEventListener("click", function () {
  accessToken = null;
  currentCustomer = null;
  accounts = [];
  transactions = [];
  byId("appView").classList.add("hidden");
  byId("authView").classList.remove("hidden");
  byId("loginPassword").value = "";
  notify("You have signed out.");
});
