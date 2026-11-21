// Embedded in the review document so search works when the HTML is opened offline.
const search = document.querySelector("#rule-search");
const summary = document.querySelector("#matches");
const sections = Array.from(document.querySelectorAll("main > section"), section => ({
  heading: section.querySelector("h2"),
  title: section.querySelector("h2").textContent.split(" (")[0],
  entries: Array.from(section.querySelectorAll("article"), article => ({
    article,
    text: article.textContent.toLowerCase(),
    pages: new Set(Array.from(article.querySelectorAll(".source a"), link => link.hash.slice(6)))
  }))
}));

function filterEntries() {
  const query = search.value.trim().toLowerCase();
  const page = /^(?:p\.?|page)\s*(\d+)$/.exec(query);
  const words = query.split(/\s+/);
  let total = 0;
  for (const section of sections) {
    let matches = 0;
    for (const entry of section.entries) {
      const visible = page ? entry.pages.has(page[1]) : words.every(word => entry.text.includes(word));
      entry.article.hidden = !visible;
      if (visible) matches++;
    }
    section.heading.textContent = section.title + " (" + matches + ")";
    total += matches;
  }
  summary.textContent = query ? total + (total === 1 ? " matching entry" : " matching entries") : "";
}

search.addEventListener("input", filterEntries);
document.addEventListener("click", event => {
  const link = event.target.closest('a[href^="#"]');
  if (!link || !search.value) return;
  const target = document.getElementById(link.hash.slice(1));
  if (target?.closest("article")?.hidden) {
    search.value = "";
    filterEntries();
  }
});
document.querySelector("#search-tools").hidden = false;
