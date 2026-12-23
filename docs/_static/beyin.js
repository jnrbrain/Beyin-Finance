(function () {
  "use strict";

  // Old addresses such as endpoints.html#get-result point to one long page.
  function followOldAddress() {
    const pages = window.bfLegacyAnchors;
    if (!pages || !location.hash) return;
    const page = location.pathname.split("/").pop().replace(".html", "");
    const anchor = decodeURIComponent(location.hash.slice(1));
    const target = pages[page] && pages[page][anchor];
    if (target && !document.getElementById(anchor)) location.replace(target);
  }

  // A long example shows its first lines and a button for the rest.
  function shortenLongExamples() {
    const limit = 34;
    const shown = 20;
    document.querySelectorAll("article div.highlight > pre").forEach(function (pre) {
      const lines = pre.textContent.replace(/\n$/, "").split("\n").length;
      if (lines <= limit) return;
      const box = pre.parentElement;
      const button = document.createElement("button");
      button.type = "button";
      button.className = "bf-expand";
      function set(open) {
        box.classList.toggle("bf-short", !open);
        button.setAttribute("aria-expanded", String(open));
        button.textContent = open ? "Show less" : "Show all " + lines + " lines";
      }
      box.style.setProperty("--bf-lines", shown);
      button.addEventListener("click", function () {
        const open = box.classList.contains("bf-short");
        set(open);
        if (!open && box.getBoundingClientRect().top < 0) box.scrollIntoView({ behavior: "instant" });
      });
      box.append(button);
      set(false);
    });
  }

  function offerPageCopy() {
    const button = document.querySelector(".bf-copy-page");
    if (!button || !navigator.clipboard) return;
    button.hidden = false;
    button.addEventListener("click", async function () {
      let text = "Copied";
      try {
        const answer = await fetch(button.dataset.markdown);
        if (!answer.ok) throw new Error(String(answer.status));
        await navigator.clipboard.writeText(await answer.text());
      } catch {
        text = "Could not copy";
      }
      button.textContent = text;
      setTimeout(function () { button.textContent = "Copy page"; }, 2000);
    });
  }

  function filterOperations() {
    const groups = Array.from(document.querySelectorAll(".bf-index-group"));
    if (!groups.length) return;
    const field = document.createElement("div");
    field.className = "bf-filter";
    field.innerHTML =
      '<label for="bf-filter">Filter operations</label>' +
      '<input id="bf-filter" type="search" autocomplete="off" spellcheck="false">' +
      '<p role="status"></p>';
    groups[0].before(field);
    const input = field.querySelector("input");
    const status = field.querySelector("p");
    const items = groups.flatMap(function (group) {
      const title = group.querySelector(".bf-index-title").textContent;
      return Array.from(group.querySelectorAll("li"), function (item) {
        return { item: item, group: group, text: (title + " " + item.textContent).toLowerCase() };
      });
    });
    function apply() {
      const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      let count = 0;
      groups.forEach(function (group) { group.hidden = true; });
      items.forEach(function (entry) {
        const match = words.every(function (word) { return entry.text.includes(word); });
        entry.item.hidden = !match;
        if (match) { entry.group.hidden = false; count += 1; }
      });
      status.textContent = words.length
        ? (count ? count + (count === 1 ? " operation" : " operations") : "No operation matches. Try a shorter word.")
        : items.length + " operations";
    }
    input.addEventListener("input", apply);
    apply();
  }

  // Keyboard users can scroll a wide table or a long line only if it takes focus.
  function labelScrollAreas() {
    const areas = document.querySelectorAll("article .table-wrapper, article div.highlight > pre");
    function update() {
      areas.forEach(function (area) {
        if (area.scrollWidth > area.clientWidth + 1) {
          area.tabIndex = 0;
          area.setAttribute("role", "region");
          area.setAttribute("aria-label", area.matches("pre") ? "Code example" : "Table");
        } else {
          area.removeAttribute("tabindex");
          area.removeAttribute("role");
          area.removeAttribute("aria-label");
        }
      });
    }
    update();
    window.addEventListener("resize", update);
    document.addEventListener("change", update);
  }

  followOldAddress();
  window.addEventListener("hashchange", followOldAddress);
  shortenLongExamples();
  offerPageCopy();
  filterOperations();
  labelScrollAreas();

  // Shortening the examples moves the page, so go back to the requested section.
  // The second call covers fonts that arrive late, unless the reader has moved on.
  function showRequestedSection() {
    if (!location.hash) return;
    const section = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (section) section.scrollIntoView({ behavior: "instant" });
  }
  let moved = false;
  ["wheel", "touchstart", "keydown", "pointerdown"].forEach(function (name) {
    window.addEventListener(name, function () { moved = true; }, { once: true, passive: true });
  });
  showRequestedSection();
  window.addEventListener("load", function () { if (!moved) showRequestedSection(); });
})();
