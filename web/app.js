(() => {
  const TIMES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30"];
  const config = window.APP_CONFIG || { apiBaseUrl: "" };
  const apiBase = (config.apiBaseUrl || "").replace(/\/$/, "");
  const dateInput = document.querySelector("#booking-date");
  const slotsElement = document.querySelector("#slots");
  const slotMessage = document.querySelector("#slot-message");
  const form = document.querySelector("#booking-form");
  const confirmButton = document.querySelector("#confirm-button");
  const confirmation = document.querySelector("#confirmation");
  const summary = document.querySelector("#selection-summary");
  const summaryValue = document.querySelector("#summary-value");
  const modeLabel = document.querySelector("#mode-label");
  let selectedTime = null;
  let bookedTimes = [];
  let timesForDate = TIMES;

  const localKey = (date) => `slotly-bookings-${date}`;
  const localBookings = (date) => {
    try { return JSON.parse(localStorage.getItem(localKey(date)) || "[]"); }
    catch { return []; }
  };

  function todayLocal() {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
  }

  function prettyDate(value) {
    return new Date(`${value}T12:00:00`).toLocaleDateString("en-US", {
      weekday: "long", month: "long", day: "numeric", year: "numeric"
    });
  }

  function prettyTime(value) {
    const [hours, minutes] = value.split(":").map(Number);
    const suffix = hours >= 12 ? "PM" : "AM";
    return `${hours % 12 || 12}:${String(minutes).padStart(2, "0")} ${suffix}`;
  }

  async function loadSlots() {
    const date = dateInput.value;
    slotsElement.replaceChildren();
    slotMessage.textContent = "Loading available times…";
    slotMessage.classList.remove("error-text");
    try {
      if (apiBase) {
        const response = await fetch(`${apiBase}/api/slots?date=${encodeURIComponent(date)}`);
        const data = await response.json();
        if (!response.ok) throw new Error(data.message || "Could not load times.");
        bookedTimes = data.bookedTimes || [];
        timesForDate = data.times || TIMES;
      } else {
        bookedTimes = localBookings(date).map((item) => item.time);
        const now = new Date();
        const currentTime = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
        timesForDate = date === todayLocal()
          ? TIMES.filter((time) => time > currentTime || bookedTimes.includes(time))
          : TIMES;
      }
      renderSlots();
    } catch (error) {
      slotMessage.textContent = error.message || "Could not load times. Please try again.";
      slotMessage.classList.add("error-text");
    }
  }

  function renderSlots() {
    slotsElement.replaceChildren();
    let availableCount = 0;
    for (const time of timesForDate) {
      const isBooked = bookedTimes.includes(time);
      const button = document.createElement("button");
      button.type = "button";
      button.className = `slot-button${isBooked ? " is-booked" : ""}${selectedTime === time ? " is-selected" : ""}`;
      button.disabled = isBooked;
      button.setAttribute("aria-pressed", String(selectedTime === time));
      button.innerHTML = `<span class="slot-time">${prettyTime(time)}</span><span class="slot-state">${isBooked ? "Booked" : "Available"}</span>`;
      if (!isBooked) {
        availableCount += 1;
        button.addEventListener("click", () => selectTime(time));
      }
      slotsElement.append(button);
    }
    slotMessage.textContent = availableCount ? `${availableCount} times available` : "No times left for this date. Choose another day.";
    slotMessage.classList.toggle("error-text", availableCount === 0);
  }

  function selectTime(time) {
    selectedTime = time;
    confirmation.hidden = true;
    form.hidden = false;
    summary.classList.remove("empty-summary");
    summaryValue.textContent = `${prettyDate(dateInput.value)} · ${prettyTime(time)}`;
    renderSlots();
    document.querySelector("#customer-name").focus();
  }

  function showConfirmation(name, time) {
    const firstName = name.trim().split(/\s+/)[0];
    confirmation.innerHTML = `<span class="confirm-check" aria-hidden="true">✓</span><div><strong>Booking confirmed, ${escapeHtml(firstName)}!</strong><span>${prettyDate(dateInput.value)} at ${prettyTime(time)}</span><small>Your time is now reserved.</small></div>`;
    confirmation.hidden = false;
    form.hidden = true;
    selectedTime = null;
    summary.classList.add("empty-summary");
    summaryValue.textContent = "Booking complete";
    loadSlots();
  }

  function escapeHtml(value) {
    return value.replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!selectedTime) return;
    const name = document.querySelector("#customer-name").value.trim();
    const email = document.querySelector("#customer-email").value.trim();
    confirmButton.disabled = true;
    confirmButton.textContent = "Saving booking…";
    confirmation.hidden = true;
    try {
      if (apiBase) {
        const response = await fetch(`${apiBase}/api/bookings`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ date: dateInput.value, time: selectedTime, name, email })
        });
        const data = await response.json();
        if (response.status === 409) {
          bookedTimes = [...bookedTimes, selectedTime];
          selectedTime = null;
          form.hidden = true;
          summary.classList.add("empty-summary");
          summaryValue.textContent = "No time selected";
          renderSlots();
          throw new Error(data.message || "That time was just booked. Please choose another.");
        }
        if (!response.ok) throw new Error(data.message || "Could not save the booking.");
      } else {
        const current = localBookings(dateInput.value);
        if (current.some((item) => item.time === selectedTime)) throw new Error("That time was just booked. Please choose another.");
        current.push({ time: selectedTime, name, email, createdAt: new Date().toISOString() });
        localStorage.setItem(localKey(dateInput.value), JSON.stringify(current));
      }
      showConfirmation(name, selectedTime);
      form.reset();
    } catch (error) {
      confirmation.innerHTML = `<span class="error-icon" aria-hidden="true">!</span><div><strong>Booking not completed</strong><span>${escapeHtml(error.message || "Please try again.")}</span></div>`;
      confirmation.classList.add("confirmation-error");
      confirmation.hidden = false;
      window.setTimeout(() => confirmation.classList.remove("confirmation-error"), 250);
    } finally {
      confirmButton.disabled = false;
      confirmButton.innerHTML = 'Confirm booking <span aria-hidden="true">→</span>';
    }
  });

  dateInput.min = todayLocal();
  dateInput.value = todayLocal();
  dateInput.addEventListener("change", () => {
    selectedTime = null;
    form.hidden = true;
    confirmation.hidden = true;
    summary.classList.add("empty-summary");
    summaryValue.textContent = "No time selected";
    loadSlots();
  });
  modeLabel.textContent = apiBase ? "Live AWS booking API" : "Local demo mode · bookings saved in this browser";
  loadSlots();
})();
