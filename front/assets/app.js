"use strict";

const $ = selector => document.querySelector(selector);
const roleNames = { Friend: "Друг", Enemy: "Ворог" };
const symbols = {
  plus: "M12 5v14M5 12h14",
  close: "m6 6 12 12M6 18 18 6",
  search: "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0ZM16 16l5 5",
  filter: "M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 0 1 4 0Zm6 10a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z",
  down: "m6 9 6 6 6-6", right: "m9 6 6 6-6 6", left: "m15 6-6 6 6 6",
  refresh: "M3 11a9 9 0 0 1 16-5l2 3m0-6v6h-6m6 4a9 9 0 0 1-16 5l-2-3m0 6v-6h6",
  sort: "M8 4v16m-4-4 4 4 4-4m4 4V4m-4 4 4-4 4 4",
  asc: "M12 20V4m-6 6 6-6 6 6", desc: "M12 4v16m-6-6 6 6 6-6",
  copy: "M10 8h9q2 0 2 2v9q0 2-2 2h-9q-2 0-2-2v-9q0-2 2-2ZM15 5q0-2-2-2H5Q3 3 3 5v8q0 2 2 2",
  trash: "M3 6h18M9 6V3h6v3M5 6l1.5 15h11L19 6m-9 4v7m4-7v7",
  user: "M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM5 21v-1a6 5 0 0 1 6-5h2a6 5 0 0 1 6 5v1",
  friend: "M12 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM2 20a6 5 0 0 1 6-5h2q3 0 4 2m1-6 2 2 5-6",
  enemy: "M12 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM2 20a6 5 0 0 1 6-5h2q3 0 4 2m2-10 6 6m-6 0 6-6",
  moon: "M20.8 14.7A9 9 0 0 1 9.3 3.2 9 9 0 1 0 20.8 14.7Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1",
};

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS(svg.namespaceURI, "path");
  path.setAttribute("d", symbols[name]);
  svg.append(path);
  return svg;
}

function button(label, symbol) {
  const btn = element("button", "icon-button");
  btn.type = "button";
  btn.title = label;
  btn.setAttribute("aria-label", label);
  btn.append(icon(symbol));
  return btn;
}

document.querySelectorAll(".fields").forEach(node => node.append($("#fields").content.cloneNode(true)));
document.querySelectorAll("[data-icon]").forEach(node => node.replaceWith(icon(node.dataset.icon)));

function setTheme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  $("#theme").replaceChildren(icon(dark ? "sun" : "moon"));
  $("#theme").title = dark ? "Світла тема" : "Темна тема";
}
setTheme(localStorage.getItem("theme") === "dark");
$("#theme").onclick = () => {
  const dark = !document.documentElement.classList.contains("dark");
  setTheme(dark);
  localStorage.setItem("theme", dark ? "dark" : "light");
};

// A stable pixel character for each ID, independent of the username.
function avatar(id) {
  let hash = 0;
  for (const char of id) hash = (Math.imul(hash, 31) + char.charCodeAt(0)) >>> 0;
  const colors = ["#5265ed", "#9a51e1", "#0b9d86", "#e77830", "#df5187", "#168ed0", "#8360cf"];
  const sprites = [
    [0x42,0x24,0x7e,0xff,0xdb,0x7e,0x42,0x24],
    [0x24,0x66,0xff,0xff,0x99,0xff,0x7e,0x24],
    [0x18,0x3c,0x7e,0xff,0xdb,0xff,0x5a,0x81],
    [0x00,0x3c,0x7e,0xdb,0xff,0xff,0xbd,0x81],
    [0x81,0xc3,0xff,0xdb,0xff,0x7e,0x66,0x42],
    [0x3c,0x18,0x7e,0xff,0x99,0xff,0x3c,0x66],
  ];
  const canvas = element("canvas", "avatar");
  canvas.setAttribute("aria-hidden", "true");
  canvas.width = canvas.height = 12;
  canvas.style.color = colors[hash % colors.length];
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = canvas.style.color;
  sprites[(hash >>> 8) % sprites.length].forEach((row, y) => {
    for (let x = 0; x < 8; x++) if (row & (1 << x)) ctx.fillRect(x + 2, y + 2, 1, 1);
  });
  return canvas;
}

function badge(role) {
  const known = Object.hasOwn(roleNames, role);
  const pill = element("span", known ? "badge " + role : "badge", known ? roleNames[role] : "Без ролі");
  pill.prepend(icon(known ? role.toLowerCase() : "user"));
  return pill;
}

function identifier(id) {
  const box = element("div", "identifier");
  const copy = button("Скопіювати ID", "copy");
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(id);
      toast("ID скопійовано");
    } catch {
      toast("Не вдалося скопіювати ID");
    }
  };
  box.append(element("code", "", id), copy);
  return box;
}

let timer;
function toast(text) {
  clearTimeout(timer);
  $("#toast").textContent = text;
  $("#toast").hidden = false;
  timer = setTimeout(() => $("#toast").hidden = true, 3000);
}

function connection(online) {
  $("#connection").textContent = online ? "API підключено" : "Немає зв’язку з API";
  $("#connection").className = online ? "online" : "offline";
}

async function api(path, method = "GET", body) {
  let response;
  try {
    response = await fetch("http://0.0.0.0:8000/user" + path, {
      method, cache: "no-store", signal: AbortSignal.timeout(15000),
      headers: body ? { "Content-Type": "application/json" } : {},
      body: JSON.stringify(body),
    });
  } catch {
    connection(false);
    throw new Error("Сервер не відповідає. Перевірте підключення та спробуйте ще раз.");
  }
  connection(true);
  const data = await response.json().catch(() => null);
  if (response.ok && data !== null) return data;
  if (data?.detail === "User already exists") throw new Error("Це ім’я вже зайняте.");
  if (response.status === 404) throw new Error("Користувача не знайдено.");
  if (response.status === 422) throw new Error("Перевірте ім’я та вибрану роль.");
  if (method === "PATCH" && response.status === 500) {
    throw new Error("Не вдалося зберегти зміни. Можливо, це ім’я вже зайняте.");
  }
  throw new Error("Помилка API (" + response.status + "). Спробуйте ще раз.");
}

const profileId = location.pathname.split("/")[2];
const params = new URLSearchParams(location.search);
const query = $("#query");
const searchEnabled = !query.closest(".search").hidden;
const filter = $("#filter");
const edit = $("#edit-form");
const create = $("#create-form");
const pageSize = 10;
const collator = new Intl.Collator("uk", { numeric: true, sensitivity: "base" });
let page = Math.max(1, parseInt(params.get("page"), 10) || 1);
let sort = ["asc", "desc"].includes(params.get("sort")) ? params.get("sort") : "";
let users = [];
let current;

function pagination(total) {
  const pages = Math.ceil(total / pageSize);
  page = Math.min(page, pages || 1);
  const start = (page - 1) * pageSize;
  const nav = $("#pages");
  nav.replaceChildren();
  if (!total) return 0;
  $("#range").textContent = (start + 1) + "–" + Math.min(start + pageSize, total) + " з " + total;
  function add(btn, target) {
    btn.disabled = target < 1 || target > pages;
    btn.onclick = () => {
      page = target;
      render();
      window.scrollTo(0, 0);
    };
    nav.append(btn);
  }
  add(button("Назад", "left"), page - 1);
  let last = 0;
  for (let n = 1; n <= pages; n++) {
    if (n > 1 && n < pages && Math.abs(n - page) > 1) continue;
    if (n > last + 1) nav.append(element("span", "", "…"));
    const btn = element("button", "", n);
    if (page === n) btn.setAttribute("aria-current", "page");
    add(btn, n);
    last = n;
  }
  add(button("Уперед", "right"), page + 1);
  nav.hidden = pages < 2;
  return start;
}

function render() {
  const needle = searchEnabled ? query.value.trim().toLocaleLowerCase() : "";
  const filtered = users.filter(u => (!filter.value || filter.value === u.role) &&
    u.username.toLocaleLowerCase().includes(needle));
  if (sort) filtered.sort((a, b) => collator.compare(a.username, b.username) * (sort === "asc" ? 1 : -1));
  $("#sort svg").replaceWith(icon(sort || "sort"));
  $("#name-heading").setAttribute("aria-sort", sort === "asc" ? "ascending" : sort ? "descending" : "none");
  const start = pagination(filtered.length);
  const state = new URLSearchParams();
  if (searchEnabled && query.value) state.set("q", query.value);
  if (filter.value) state.set("role", filter.value);
  if (sort) state.set("sort", sort);
  if (page > 1) state.set("page", page);
  history.replaceState(null, "", state.size ? "/?" + state : "/");
  $("#count").textContent = users.length;
  $("#count").hidden = false;
  $("#footer").hidden = filtered.length === 0;
  $("#empty").hidden = filtered.length !== 0;
  $("#empty h2").textContent = users.length ? "Нікого не знайдено" : "Користувачів поки немає";
  $("#reset").hidden = !users.length;
  const rows = $("#rows");
  rows.replaceChildren();
  for (const user of filtered.slice(start, start + pageSize)) {
    const row = rows.insertRow();
    const link = element("a", "name");
    link.href = "/users/" + encodeURIComponent(user.id) + location.search;
    link.append(avatar(user.id), element("span", "", user.username));
    row.insertCell().append(link);
    const id = row.insertCell();
    id.className = "id-cell";
    id.append(identifier(user.id));
    row.insertCell().append(badge(user.role));
    row.insertCell().append(icon("right"));
    row.onclick = event => {
      if (!event.target.closest("button,a") && !window.getSelection().toString()) link.click();
    };
  }
}

function showProfile(user) {
  current = user;
  document.title = user.username + " · KMAN";
  $("#avatar").replaceChildren(avatar(user.id));
  $("#profile-name").textContent = user.username;
  $("#profile-id").replaceChildren(identifier(user.id));
  $("#profile-role").replaceChildren(badge(user.role));
  edit.elements.username.value = user.username;
  for (const option of edit.elements.role) option.checked = option.value === user.role;
  $("#details").hidden = false;
  updateSaveButton();
}

function updateSaveButton() {
  const { username, role } = edit.elements;
  edit.querySelector("[type=submit]").disabled = username.value.trim() === current.username &&
    (!role.value || role.value === current.role);
}

async function load() {
  $("#status").hidden = !$("#directory").hidden;
  $("#status h2").textContent = "Завантаження…";
  $("#status p").textContent = "";
  $("#retry").hidden = true;
  $("#refresh").disabled = true;
  try {
    if (profileId) {
      showProfile(await api("/" + profileId));
    } else {
      // SQLite LIMIT -1 returns every row. The default endpoint only returns five.
      users = await api("?limit=-1");
      render();
      $("#directory").hidden = false;
    }
    $("#status").hidden = true;
  } catch (error) {
    $("#status").hidden = false;
    $("#status h2").textContent = "Не вдалося завантажити дані";
    $("#status p").textContent = error.message;
    $("#retry").hidden = false;
    $("#directory").hidden = true;
  } finally {
    $("#refresh").disabled = false;
  }
}

function openDialog(id) {
  const dialog = $(id);
  dialog.querySelector(".error").textContent = "";
  dialog.showModal();
}

$("#add").onclick = () => {
  create.reset();
  openDialog("#create");
  create.elements.username.focus();
};
$("#remove").onclick = () => {
  $("#warning strong").textContent = current.username;
  openDialog("#confirm");
};
document.querySelectorAll(".close").forEach(btn => btn.onclick = () => btn.closest("dialog").close());
document.querySelectorAll("dialog").forEach(dialog => {
  dialog.oncancel = event => {
    if (dialog.querySelector("[aria-busy=true]")) event.preventDefault();
  };
});

function goTo(url, message) {
  sessionStorage.setItem("notice", message);
  location.assign(url);
}

async function submit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const error = form.querySelector(".error");
  error.textContent = "";
  const username = form.elements.username?.value.trim();
  if (username !== undefined && ([...username].length < 4 || [...username].length > 20)) {
    error.textContent = "Введіть ім’я завдовжки від 4 до 20 символів.";
    form.elements.username.focus();
    return;
  }
  const role = form.elements.role?.value;
  if (form === create && !role) {
    error.textContent = "Виберіть роль «Друг» або «Ворог».";
    form.elements.role[0].focus();
    return;
  }
  form.setAttribute("aria-busy", "true");
  for (const control of form.elements) control.disabled = true;
  try {
    if (form === create) {
      const added = await api("/users", "POST", { username, role });
      goTo("/users/" + encodeURIComponent(added.id) + location.search, "Користувача додано");
    } else if (form === edit) {
      const changes = {};
      if (username !== current.username) changes.username = username;
      if (role && role !== current.role) changes.role = role;
      const updated = await api("/" + profileId, "PATCH", changes);
      showProfile(updated);
      toast("Зміни збережено");
    } else {
      await api("/users/" + profileId, "DELETE");
      goTo($("#back").href, "Користувача видалено");
    }
  } catch (reason) {
    error.textContent = reason.message;
  } finally {
    form.removeAttribute("aria-busy");
    for (const control of form.elements) control.disabled = false;
    if (form === edit) updateSaveButton();
  }
}

document.querySelectorAll("form").forEach(form => {
  form.onsubmit = submit;
  form.oninput = () => {
    form.querySelector(".error").textContent = "";
    if (form === edit) updateSaveButton();
  };
});
query.value = searchEnabled ? params.get("q") || "" : "";
filter.value = Object.hasOwn(roleNames, params.get("role")) ? params.get("role") : "";
query.oninput = filter.onchange = () => { page = 1; render(); };
$("#sort").onclick = () => {
  sort = sort === "asc" ? "desc" : sort === "desc" ? "" : "asc";
  page = 1;
  render();
};
$("#reset").onclick = () => {
  query.value = filter.value = "";
  page = 1;
  render();
  (searchEnabled ? query : filter).focus();
};
$("#back").href = "/" + location.search;
$("#profile").hidden = !profileId;
$("#retry").onclick = $("#refresh").onclick = load;
const notice = sessionStorage.getItem("notice");
if (notice) {
  sessionStorage.removeItem("notice");
  toast(notice);
}
window.addEventListener("pageshow", event => { if (event.persisted) location.reload(); });
load();
