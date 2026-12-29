// Topic groups stay open on desktop and in the drawer. Keep the tab and TOC switches independent.
for (const group of document.querySelectorAll('.md-nav--primary nav[data-md-level="2"]')) {
  const heading = document.getElementById(group.getAttribute("aria-labelledby"));
  if (!heading?.control) continue;
  heading.control.checked = true;
  heading.control.disabled = true;
  heading.removeAttribute("tabindex");
  group.setAttribute("aria-expanded", "true");
}
