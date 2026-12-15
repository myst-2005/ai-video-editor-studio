// Sections stay visible without JavaScript or when motion is reduced.
const motionPreference = matchMedia("(prefers-reduced-motion: reduce)");
if (!motionPreference.matches && "IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(({ target, isIntersecting }) => {
      if (!isIntersecting) return;
      target.classList.add("product-in-view");
      observer.unobserve(target);
    });
  }, { threshold: 0.16 });
  document.querySelectorAll("[data-product-reveal]").forEach((section) => observer.observe(section));
  motionPreference.addEventListener("change", ({ matches }) => {
    if (matches) observer.disconnect();
  });
}
