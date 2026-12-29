/* Compare a dimensionless frequency with two fixed, numerically sampled gaps.
 * Author: fangtoast
 * Email: fangtoast@foxmail.com
 * Copyright (c) 2026 fangtoast. All rights reserved.
 */
(() => {
  const demo = document.querySelector(".phc-demo");
  if (!demo) return;

  const slider = demo.querySelector("input");
  const samples = Array.from(demo.querySelectorAll(".phc-sample"));
  const start = Number(slider.min) / 1000;
  const span = Number(slider.max) / 1000 - start;
  const position = (frequency) => ((frequency - start) / span * 100) + "%";
  for (const sample of samples) {
    sample.style.setProperty("--lower", position(Number(sample.dataset.low)));
    sample.style.setProperty("--upper", position(Number(sample.dataset.high)));
  }
  function compare() {
    const frequency = Number(slider.value) / 1000;
    const label = frequency.toFixed(3);
    slider.setAttribute("aria-valuetext", label);
    demo.querySelector("output").textContent = label;
    demo.style.setProperty("--target", position(frequency));
    const covered = [];
    for (const sample of samples) {
      const hit = Number(sample.dataset.low) < frequency && frequency < Number(sample.dataset.high);
      sample.querySelector("strong").textContent = hit ? "覆盖" : "隙外";
      sample.classList.toggle("is-miss", !hit);
      if (hit) covered.push(sample.querySelector("b").textContent);
    }
    for (const choice of demo.querySelectorAll("button")) {
      choice.setAttribute("aria-pressed", String(choice.dataset.set === slider.value));
    }
    const verdict = covered.length === 0 ? "两个晶胞都不覆盖目标" :
      covered.length === samples.length ? "两个晶胞都覆盖目标" : "只有" + covered.join("、") + " 覆盖目标";
    demo.querySelector(".phc-answer").textContent = "在 " + label + "，" + verdict + "。";
  }
  slider.addEventListener("input", compare);
  for (const choice of demo.querySelectorAll("button")) {
    choice.addEventListener("click", () => {
      slider.value = choice.dataset.set;
      compare();
    });
  }
  compare();
  demo.querySelector(".phc-control").hidden = false;
  demo.classList.add("is-ready");
})();
