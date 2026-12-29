/* Use the official logo file from the repo; fall back to the vector
   version only if that file is not present in this copy. */
document.querySelectorAll("img[data-fallback]").forEach((img) => {
  img.addEventListener("error", () => {
    if (img.src !== img.dataset.fallback) img.src = img.dataset.fallback;
  }, { once: true });
  if (img.complete && img.naturalWidth === 0) img.src = img.dataset.fallback;
});
