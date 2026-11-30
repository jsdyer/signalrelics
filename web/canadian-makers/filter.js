const input = document.querySelector("#maker-search");
const items = Array.from(document.querySelectorAll(".maker-object"), element => ({
  element,
  text: normalize(element.innerText),
}));

function normalize(value) {
  return value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

document.querySelector(".maker-tools").hidden = false;
input.addEventListener("input", () => {
  const words = normalize(input.value.trim()).split(/\s+/);
  let count = 0;
  for (const {element, text} of items) {
    element.hidden = !words.every(word => text.includes(word));
    if (!element.hidden) count++;
  }
  document.querySelector("#maker-count").textContent = count
    ? `${count} ${count === 1 ? "object" : "objects"} shown.`
    : "No objects match. Try a city, year or maker, or open the full catalogue.";
});
