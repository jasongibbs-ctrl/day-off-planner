const chat = document.getElementById("chat");
const moodRow = document.getElementById("moodRow");
const energyRow = document.getElementById("energyRow");
const generateBtn = document.getElementById("generateBtn");
const weatherMainEl = document.getElementById("weatherMain");
const weatherLocEl = document.getElementById("weatherLoc");
const notesSection = document.getElementById("notesSection");
const stickyBoard = document.getElementById("stickyBoard");
const groceryPanel = document.getElementById("groceryPanel");
const groceryListEl = document.getElementById("groceryList");
const addGroceryBtn = document.getElementById("addGroceryBtn");
const clockEl = document.getElementById("clock");

let selectedMood = "calm";
let selectedEnergy = "medium";

function tickClock() {
  const now = new Date();
  clockEl.dateTime = now.toISOString();
  clockEl.textContent = now.toLocaleTimeString(undefined, {
    hour: "numeric",
    minute: "2-digit",
    second: "2-digit",
  });
}

tickClock();
setInterval(tickClock, 1000);

const WEATHER_EMOJI = {
  sunny: "☀️",
  rainy: "🌧️",
  cloudy: "☁️",
  unknown: "🌤️",
};

async function refreshWeather() {
  if (!weatherMainEl) return;
  try {
    const res = await fetch("/api/weather");
    if (!res.ok) throw new Error("bad");
    const w = await res.json();
    const icon = WEATHER_EMOJI[w.code] || WEATHER_EMOJI.unknown;
    let line = `${icon} ${w.summary || "Weather"}`;
    if (w.temp_c) {
      line += ` · ${w.temp_c}°C`;
      if (w.feels_like_c && w.feels_like_c !== w.temp_c) {
        line += ` (feels ${w.feels_like_c}°C)`;
      }
    }
    weatherMainEl.textContent = line;
    if (weatherLocEl && w.location) {
      weatherLocEl.textContent = w.location;
      weatherLocEl.hidden = false;
    } else if (weatherLocEl) {
      weatherLocEl.textContent = "";
      weatherLocEl.hidden = true;
    }
  } catch {
    weatherMainEl.textContent = "🌤️ Weather unavailable right now";
    if (weatherLocEl) {
      weatherLocEl.textContent = "";
      weatherLocEl.hidden = true;
    }
  }
}

refreshWeather();
setInterval(refreshWeather, 15 * 60 * 1000);

moodRow?.addEventListener("click", (e) => {
  const btn = e.target.closest(".mood-btn[data-mood]");
  if (!btn) return;
  selectedMood = btn.dataset.mood;
  moodRow.querySelectorAll(".mood-btn[data-mood]").forEach((b) => {
    b.classList.toggle("mood-btn--selected", b === btn);
    b.setAttribute("aria-pressed", b === btn ? "true" : "false");
  });
});

energyRow?.addEventListener("click", (e) => {
  const btn = e.target.closest(".mood-btn[data-energy]");
  if (!btn) return;
  selectedEnergy = btn.dataset.energy;
  energyRow.querySelectorAll(".mood-btn[data-energy]").forEach((b) => {
    b.classList.toggle("mood-btn--selected", b === btn);
    b.setAttribute("aria-pressed", b === btn ? "true" : "false");
  });
});

function moodEmoji(mood) {
  const map = {
    tired: "😴",
    focused: "🎯",
    unmotivated: "😮‍💨",
    good: "😊",
    calm: "🌿",
  };
  return map[mood] || "🌿";
}

function energyEmoji(energy) {
  const map = { low: "💤", medium: "🔋", high: "⚡" };
  return map[energy] || "🔋";
}

function energyLabel(energy) {
  const map = { low: "Low", medium: "Medium", high: "High" };
  return map[energy] || energy;
}

function appendBubble(role, html) {
  const div = document.createElement("div");
  div.className = `bubble bubble--${role} animate-in`;
  div.innerHTML = html;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

function clearStickies() {
  stickyBoard.innerHTML = "";
}

function addSticky(text, index) {
  const wrap = document.createElement("div");
  wrap.className = "sticky";
  wrap.style.animationDelay = `${index * 0.06}s`;
  wrap.innerHTML = `
    <div class="sticky__text" contenteditable="true" spellcheck="true">${escapeHtml(text)}</div>
    <div class="sticky__actions">
      <button type="button" class="sticky__btn" data-action="done">Done</button>
      <button type="button" class="sticky__btn" data-action="edit">Edit</button>
      <button type="button" class="sticky__btn" data-action="remove">Remove</button>
    </div>
  `;
  const textEl = wrap.querySelector(".sticky__text");
  wrap.addEventListener("click", (e) => {
    const action = e.target.closest("[data-action]")?.dataset.action;
    if (action === "done") {
      wrap.classList.toggle("sticky--done");
    } else if (action === "remove") {
      wrap.classList.add("sticky--exit");
      setTimeout(() => wrap.remove(), 220);
    } else if (action === "edit") {
      textEl.focus();
      const range = document.createRange();
      range.selectNodeContents(textEl);
      range.collapse(false);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
    }
  });
  stickyBoard.appendChild(wrap);
}

function escapeHtml(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

function renderGrocery(items) {
  groceryListEl.innerHTML = "";
  items.forEach((item, i) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <input type="text" value="${escapeHtml(item)}" aria-label="Grocery item ${i + 1}" />
      <button type="button" class="remove" aria-label="Remove item">×</button>
    `;
    li.querySelector(".remove").addEventListener("click", () => li.remove());
    groceryListEl.appendChild(li);
  });
}

addGroceryBtn?.addEventListener("click", () => {
  const li = document.createElement("li");
  li.innerHTML = `
    <input type="text" value="" placeholder="New item" aria-label="New grocery item" />
    <button type="button" class="remove" aria-label="Remove item">×</button>
  `;
  li.querySelector(".remove").addEventListener("click", () => li.remove());
  groceryListEl.appendChild(li);
  li.querySelector("input").focus();
});

generateBtn?.addEventListener("click", async () => {
  generateBtn.disabled = true;
  const prevLabel = generateBtn.textContent;
  generateBtn.textContent = "Gathering ideas…";
  const ee = energyEmoji(selectedEnergy);
  const me = moodEmoji(selectedMood);
  appendBubble(
    "user",
    `<p><strong>${me}</strong> Mood · <strong>${ee}</strong> ${energyLabel(selectedEnergy)} energy</p>`
  );

  try {
    const res = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        energy: selectedEnergy,
        mood: selectedMood,
      }),
    });
    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();

    const refHtml = `<p>${escapeHtml(data.reflection).replace(/\n/g, "<br/>")}</p>`;
    appendBubble("assistant", `<span class="bubble__emoji" aria-hidden="true">💬</span>${refHtml}`);

    clearStickies();
    data.suggestions.forEach((s, i) => addSticky(s, i));
    notesSection.hidden = false;

    if (data.grocery_list && data.grocery_list.length) {
      groceryPanel.hidden = false;
      renderGrocery(data.grocery_list);
    } else {
      groceryPanel.hidden = true;
    }

    chat.scrollTop = chat.scrollHeight;
  } catch {
    appendBubble(
      "assistant",
      `<span class="bubble__emoji">🌧️</span><p>Something went wrong fetching ideas. You could take a quiet minute and try again — there's no rush.</p>`
    );
  } finally {
    generateBtn.disabled = false;
    generateBtn.textContent = prevLabel;
  }
});
