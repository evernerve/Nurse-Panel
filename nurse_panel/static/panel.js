const LABEL = { pain: "Pain", drink: "Drink", chat: "Chat", schedule: "Schedule", orientation: "Directions" };
const $ = (id) => document.getElementById(id);
let shown = "";

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

const waited = (s) => (s < 60 ? `${s} s` : `${Math.floor(s / 60)} min`);
const tint = (node, need) => node.style.setProperty("--c", `var(--${need})`);

async function done(bed) {
  const response = await fetch(`/api/beds/${bed}/done`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: "{}",
  });
  if (response.ok) render(await response.json());
}

function render(board) {
  const signature = JSON.stringify(board, (key, value) => (key === "seconds" ? waited(value) : value));
  if (signature === shown) return; // don't rebuild buttons under the nurse's finger
  shown = signature;

  $("summary").textContent = board.queue.length
    ? `${board.queue.length} of ${board.beds.length} beds waiting` : "No open requests";

  $("beds").replaceChildren(...board.beds.map(({ bed, requests }) => {
    const card = el("article", "", requests.length ? "bed waiting" : "bed");
    card.append(el("b", `Bed ${bed}`));
    if (!requests.length) card.append(el("span", "No requests", "calm"));
    else tint(card, requests[0].need);
    for (const { need } of requests) {
      const tag = el("span", LABEL[need], "tag");
      tint(tag, need);
      card.append(tag);
    }
    if (requests.length) {
      const button = el("button", "Done");
      button.addEventListener("click", () => done(bed));
      card.append(button);
    }
    return card;
  }));

  $("queue").replaceChildren(...board.queue.map((number) => {
    const first = board.beds[number - 1].requests[0];
    const item = el("li", `Bed ${number}: ${LABEL[first.need]}`);
    item.append(el("span", `waiting ${waited(first.seconds)}`));
    tint(item, first.need);
    return item;
  }));
}

async function poll() {
  try {
    render(await (await fetch("/api/board")).json());
  } catch {
    shown = "";
    $("summary").textContent = "Connection lost. Retrying…";
  }
}
poll();
setInterval(poll, 1000);
