  (function () {
    const selectAll = document.getElementById("select-all-blogs");
    const checkboxes = Array.from(document.querySelectorAll(".blog-checkbox"));
    const bulkTrigger = document.getElementById("bulk-delete-trigger");
    const countSpan = document.getElementById("selected-count");
    const bulkForm = document.getElementById("bulk-delete-form");

    const modal = document.getElementById("delete-confirm-modal");
    const modalTitle = document.getElementById("delete-modal-title");
    const modalSubtitle = document.getElementById("delete-modal-subtitle");
    const modalTargets = document.getElementById("delete-modal-targets");
    const cancelBtn = document.getElementById("delete-modal-cancel");
    const confirmBtn = document.getElementById("delete-modal-confirm");

    let pendingAction = null;

    function updateSelectionState() {
      const checked = checkboxes.filter(cb => cb.checked);
      if (countSpan) countSpan.textContent = String(checked.length);
      if (bulkTrigger) bulkTrigger.disabled = checked.length === 0;
      if (selectAll) {
        selectAll.checked = checkboxes.length > 0 && checked.length === checkboxes.length;
        selectAll.indeterminate = checked.length > 0 && checked.length < checkboxes.length;
      }
    }

    function openModal({ title, subtitle, items, confirmLabel, onConfirm }) {
      pendingAction = onConfirm;
      if (modalTitle) modalTitle.textContent = title;
      if (modalSubtitle) modalSubtitle.textContent = subtitle;
      if (confirmBtn) confirmBtn.textContent = confirmLabel || "Yes, Delete";

      if (modalTargets) {
        modalTargets.innerHTML = "";
        items.forEach(item => {
          const row = document.createElement("div");
          row.className = "flex items-center gap-2.5 py-1 px-2 rounded-lg bg-white border border-[#F1F5F9]";

          const dot = document.createElement("span");
          dot.className = "w-2 h-2 rounded-full bg-[#E11D48] shrink-0";

          const label = document.createElement("span");
          label.className = "font-semibold text-[#0B1120] truncate";
          label.textContent = item;

          row.appendChild(dot);
          row.appendChild(label);
          modalTargets.appendChild(row);
        });
      }

      if (modal) {
        modal.classList.remove("hidden");
        modal.classList.add("flex");
      }
      if (cancelBtn) cancelBtn.focus();
    }

    function closeModal() {
      pendingAction = null;
      if (modal) {
        modal.classList.add("hidden");
        modal.classList.remove("flex");
      }
    }

    if (selectAll) {
      selectAll.addEventListener("change", function () {
        checkboxes.forEach(cb => { cb.checked = selectAll.checked; });
        updateSelectionState();
      });
    }

    checkboxes.forEach(cb => {
      cb.addEventListener("change", updateSelectionState);
    });

    if (bulkTrigger && bulkForm) {
      bulkTrigger.addEventListener("click", function () {
        const checked = checkboxes.filter(cb => cb.checked);
        if (checked.length === 0) return;

        const titles = checked.map(cb => cb.dataset.blogTitle || cb.value);
        openModal({
          title: `Delete ${checked.length} Selected Blog${checked.length > 1 ? "s" : ""}?`,
          subtitle: "These selected blog articles will be permanently removed from the database.",
          items: titles,
          confirmLabel: `Delete ${checked.length} Blog${checked.length > 1 ? "s" : ""}`,
          onConfirm: function () {
            bulkForm.submit();
          }
        });
      });
    }

    document.querySelectorAll(".single-delete-trigger").forEach(btn => {
      btn.addEventListener("click", function () {
        const form = btn.closest(".single-delete-form");
        if (!form) return;
        const title = form.dataset.blogTitle || "this blog";
        openModal({
          title: "Delete Blog Article?",
          subtitle: "This action cannot be undone once confirmed.",
          items: [title],
          confirmLabel: "Yes, Delete",
          onConfirm: function () {
            form.submit();
          }
        });
      });
    });

    if (cancelBtn) cancelBtn.addEventListener("click", closeModal);

    if (confirmBtn) {
      confirmBtn.addEventListener("click", function () {
        const action = pendingAction;
        closeModal();
        if (typeof action === "function") {
          action();
        }
      });
    }

    if (modal) {
      modal.addEventListener("click", function (e) {
        if (e.target === modal) {
          closeModal();
        }
      });
    }

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && modal && !modal.classList.contains("hidden")) {
        closeModal();
      }
    });

    updateSelectionState();
  })();