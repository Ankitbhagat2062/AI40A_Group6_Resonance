 (function () {
    const sectionsBox = document.getElementById("sections-box");
    const tocList = document.getElementById("live-toc-list");

    function refreshToc() {
      const headings = Array.from(document.querySelectorAll(".section-heading-input"))
        .map(el => el.value.trim())
        .filter(Boolean);

      tocList.innerHTML = "";
      if (headings.length === 0) {
        tocList.innerHTML = '<li class="font-bold text-[#0B1120]">Section 1 (type heading to update)</li>';
      } else {
        headings.forEach((h, idx) => {
          const li = document.createElement("li");
          li.className = idx === 0 ? "font-bold text-[#0B1120]" : "text-[#4B5563]";
          li.textContent = h;
          tocList.appendChild(li);
        });
      }
      const faqLi = document.createElement("li");
      faqLi.className = "text-[#6B7280] pt-1";
      faqLi.textContent = "Frequently Asked Questions";
      tocList.appendChild(faqLi);
    }

    sectionsBox.addEventListener("input", refreshToc);

    document.getElementById("add-section").addEventListener("click", function () {
      const card = document.createElement("div");
      card.className = "space-y-2";
      card.innerHTML = `
        <input name="section_heading[]" type="text" placeholder="Next Section Heading..."
               class="section-heading-input w-full text-lg sm:text-xl font-extrabold text-[#0B1120] bg-transparent border border-dashed border-[#D1D5DB] hover:border-[#10B981] focus:border-solid focus:border-[#10B981] focus:bg-[#FAFBFD] rounded-xl px-3.5 py-2 focus:outline-none" />
        <textarea name="section_body[]" rows="4" placeholder="Write the body paragraph for this section..."
                  class="w-full text-sm text-[#374151] leading-relaxed bg-transparent border border-dashed border-[#D1D5DB] hover:border-[#10B981] focus:border-solid focus:border-[#10B981] focus:bg-[#FAFBFD] rounded-xl px-3.5 py-2.5 focus:outline-none"></textarea>
      `;
      sectionsBox.appendChild(card);
      refreshToc();
    });

    document.getElementById("add-faq").addEventListener("click", function () {
      const row = document.createElement("div");
      row.className = "rounded-2xl bg-[#FAFBFD] border border-[#EEF0F4] p-4 space-y-2";
      row.innerHTML = `
        <input name="faq_q[]" type="text" placeholder="Question..."
               class="w-full px-3 py-1.5 rounded-lg bg-white border border-[#E5E7EB] focus:border-[#10B981] focus:outline-none text-xs sm:text-sm font-bold text-[#0B1120]" />
        <textarea name="faq_a[]" rows="2" placeholder="Answer..."
                  class="w-full px-3 py-1.5 rounded-lg bg-white border border-[#E5E7EB] focus:border-[#10B981] focus:outline-none text-xs sm:text-sm text-[#374151]"></textarea>
      `;
      document.getElementById("faqs-box").appendChild(row);
    });

    const dropzone = document.getElementById("cover-dropzone");
    const fileInput = document.getElementById("blog-image-file");
    const imgInput = document.getElementById("blog-image-input");
    const previewImg = document.getElementById("cover-preview-img");

    function handleSelectedFile(file) {
      if (!file || !file.type.startsWith("image/")) return;
      const reader = new FileReader();
      reader.onload = function (e) {
        previewImg.src = e.target.result;
      };
      reader.readAsDataURL(file);

      const cleanName = file.name.toLowerCase().replace(/[^a-z0-9.]+/g, "-").replace(/^-+|-+$/g, "");
      imgInput.value = "/static/images/blog/" + (cleanName || "upload.jpg");
    }

    dropzone.addEventListener("click", function () {
      fileInput.click();
    });

    dropzone.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        fileInput.click();
      }
    });

    fileInput.addEventListener("change", function () {
      if (this.files && this.files[0]) {
        handleSelectedFile(this.files[0]);
      }
    });

    ["dragenter", "dragover"].forEach(evt => {
      dropzone.addEventListener(evt, function (e) {
        e.preventDefault();
        dropzone.classList.add("ring-2", "ring-[#10B981]");
      });
    });

    ["dragleave", "drop"].forEach(evt => {
      dropzone.addEventListener(evt, function (e) {
        e.preventDefault();
        dropzone.classList.remove("ring-2", "ring-[#10B981]");
      });
    });

    dropzone.addEventListener("drop", function (e) {
      const files = e.dataTransfer && e.dataTransfer.files;
      if (files && files[0]) {
        const dt = new DataTransfer();
        dt.items.add(files[0]);
        fileInput.files = dt.files;
        handleSelectedFile(files[0]);
      }
    });

    imgInput.addEventListener("input", function () {
      const val = this.value.trim();
      if (val) previewImg.src = val;
    });
  })();