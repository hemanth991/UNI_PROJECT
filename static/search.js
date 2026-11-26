/**
 * Chanakya Connect - Frontend Scripts
 * Handles Trie live search autocomplete, image upload previews, and reply toggling.
 */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Live Search Autocomplete (Trie)
  const searchInput = document.getElementById("navSearchInput");
  const searchDropdown = document.getElementById("searchDropdown");

  let debounceTimer = null;

  if (searchInput && searchDropdown) {
    searchInput.addEventListener("input", (e) => {
      const query = e.target.value.trim();
      clearTimeout(debounceTimer);

      if (query.length < 1) {
        searchDropdown.classList.remove("open");
        searchDropdown.innerHTML = "";
        return;
      }

      debounceTimer = setTimeout(async () => {
        try {
          const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
          if (!res.ok) return;
          const matches = await res.json();

          if (matches.length === 0) {
            searchDropdown.innerHTML = '<div style="padding:10px 14px;color:#94a3b8;font-size:0.85rem;">No students found matching "' + escapeHtml(query) + '"</div>';
            searchDropdown.classList.add("open");
            return;
          }

          let html = "";
          matches.forEach((student) => {
            const initial = (student.name || student.username)[0].toUpperCase();
            html += `
              <a href="${student.url}" class="search-item">
                <span class="avatar avatar-sm">${initial}</span>
                <div>
                  <strong>${escapeHtml(student.name)}</strong>
                  <small>@${escapeHtml(student.username)} · ${escapeHtml(student.programme || "Chanakya Univ")}</small>
                </div>
              </a>
            `;
          });

          searchDropdown.innerHTML = html;
          searchDropdown.classList.add("open");
        } catch (err) {
          console.error("Search error:", err);
        }
      }, 150);
    });

    // Close dropdown on click outside
    document.addEventListener("click", (e) => {
      if (!searchInput.contains(e.target) && !searchDropdown.contains(e.target)) {
        searchDropdown.classList.remove("open");
      }
    });
  }

  // 2. Post Image File Upload Preview
  const imageInput = document.getElementById("postImageInput");
  const previewBox = document.getElementById("imagePreviewBox");
  const previewImg = document.getElementById("imagePreviewImg");
  const removeImageBtn = document.getElementById("removeImageBtn");

  if (imageInput && previewBox && previewImg) {
    imageInput.addEventListener("change", () => {
      const file = imageInput.files[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
          previewImg.src = e.target.result;
          previewBox.style.display = "block";
        };
        reader.readAsDataURL(file);
      }
    });

    if (removeImageBtn) {
      removeImageBtn.addEventListener("click", () => {
        imageInput.value = "";
        previewBox.style.display = "none";
        previewImg.src = "";
      });
    }
  }

  // 3. Helper to toggle inline reply forms in Comment Tree
  window.toggleReplyForm = function (commentId) {
    const form = document.getElementById("reply-form-" + commentId);
    if (form) {
      form.classList.toggle("active");
      if (form.classList.contains("active")) {
        const input = form.querySelector("input[name='body']");
        if (input) input.focus();
      }
    }
  };
});

function escapeHtml(text) {
  if (!text) return "";
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
