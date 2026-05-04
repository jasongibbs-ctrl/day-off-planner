(function () {
  var phrases = [
    "Unwind your day",
    "Reset your day",
    "Maximize your day",
  ];
  var index = 0;
  var el = document.getElementById("rotate-line");
  var btn = document.getElementById("plan-btn");

  function showNext() {
    if (!el) return;
    el.classList.add("is-fading");
    window.setTimeout(function () {
      index = (index + 1) % phrases.length;
      el.textContent = phrases[index];
      el.classList.remove("is-fading");
    }, 180);
  }

  if (el) {
    el.textContent = phrases[0];
    window.setInterval(showNext, 2500);
  }

  if (btn) {
    btn.addEventListener("click", function () {
      window.location.href = "index.html";
    });
  }
})();
