/* Follow a migrated Markdown page while keeping the reader's original anchor.
 * Author: fangtoast
 * Email: fangtoast@foxmail.com
 * Copyright (c) 2026 fangtoast. All rights reserved.
 */
const destination = document.querySelector("[data-phc-redirect] a[href]");
if (destination) {
  const url = new URL(destination.href);
  if (location.hash) url.hash = location.hash;
  location.replace(url.href);
}
