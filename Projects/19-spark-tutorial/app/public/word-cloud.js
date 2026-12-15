window.SparkCloud = {
  render(words) {
    if (!words.length) return "<p>No words submitted.</p>";
    const largest = Math.max(...words.map(({ count }) => count));
    return words.map(({ word, count }) => {
      const label = document.createElement("span");
      label.className = "cloud-word";
      label.style.fontSize = `${1 + 1.8 * count / largest}rem`;
      label.textContent = word;
      label.setAttribute("aria-label", `${word}, ${count} ${count === 1 ? "response" : "responses"}`);
      const frequency = document.createElement("small");
      frequency.textContent = count;
      frequency.setAttribute("aria-hidden", "true");
      label.append(" ", frequency);
      return label.outerHTML;
    }).join("");
  },
};
