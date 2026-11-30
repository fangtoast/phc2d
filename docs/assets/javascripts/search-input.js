/* Material 9 reads the search field on keyup, focus and worker readiness.
 * Context-menu paste and some mobile keyboards deliver only an input event.
 * Author: fangtoast
 * Email: fangtoast@foxmail.com
 * Copyright (c) 2026 fangtoast. All rights reserved.
 */
(() => {
  const input = document.querySelector('[data-md-component="search-query"]');
  if (!input) return;

  let timer;
  function cancelRefresh() {
    clearTimeout(timer);
  }
  function queueRefresh() {
    cancelRefresh();
    // Give native keyup first opportunity to deliver this edit.
    timer = setTimeout(() => input.dispatchEvent(new Event("keyup")), 120);
  }

  input.addEventListener("keyup", cancelRefresh);
  input.addEventListener("compositionstart", cancelRefresh);
  input.addEventListener("input", event => {
    if (!event.isComposing) queueRefresh();
  });
  input.addEventListener("compositionend", queueRefresh);
})();
