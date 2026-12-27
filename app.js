// DEMO FRONT-END ONLY. localStorage bukan database aman untuk produksi.
const STORAGE_KEY = "g6_demo_registered_users";
const readUsers = () => JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
const saveUsers = users => localStorage.setItem(STORAGE_KEY, JSON.stringify(users));

const registerForm = document.getElementById("registerForm");
if (registerForm) {
  registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(registerForm).entries());
    const message = document.getElementById("message");
    if (data.password.length < 8) { message.textContent = "Password minimal 8 karakter."; return; }
    if (data.password !== data.confirm) { message.textContent = "Konfirmasi password tidak sama."; return; }
    const users = readUsers();
    const nim = data.nim.trim().toLowerCase();
    const email = data.email.trim().toLowerCase();
    if (users.some(u => u.nim.toLowerCase() === nim || u.email.toLowerCase() === email)) {
      message.textContent = "NIM atau email sudah terdaftar."; return;
    }
    // Demo only: never store plaintext passwords in a real application.
    // A production app must send credentials over HTTPS to a secure auth provider.
    users.push({name:data.name.trim(), nim:data.nim.trim(), email, study:data.study.trim(), demoPassword:data.password, createdAt:new Date().toISOString()});
    saveUsers(users);
    message.textContent = "Akun demo berhasil dibuat. Silakan login.";
    registerForm.reset();
  });
}
const loginForm = document.getElementById("loginForm");
if (loginForm) {
  loginForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(loginForm).entries());
    const identity = data.identity.trim().toLowerCase();
    const user = readUsers().find(u => (u.nim.toLowerCase() === identity || u.email.toLowerCase() === identity) && u.demoPassword === data.password);
    document.getElementById("message").textContent = user ? `Login demo berhasil. Selamat datang, ${user.name}.` : "Akun tidak ditemukan atau password salah.";
  });
}
function renderUsers() {
  const body = document.getElementById("users");
  if (!body) return;
  const users = readUsers();
  body.innerHTML = "";
  if (!users.length) { body.innerHTML = '<tr><td colspan="4">Belum ada akun terdaftar di browser ini.</td></tr>'; return; }
  users.forEach(user => {
    const tr = document.createElement("tr");
    [user.name,user.nim,user.email,user.study].forEach(value => {
      const td = document.createElement("td"); td.textContent = value; tr.appendChild(td);
    });
    body.appendChild(tr);
  });
}
renderUsers();
document.getElementById("refresh")?.addEventListener("click", renderUsers);
