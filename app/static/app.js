const byId = (id) => document.getElementById(id);
const tabs = document.querySelectorAll(".tab");
const searchForm = byId("search-form");
const createForm = byId("create-form");
const lookupForm = byId("lookup-form");
const editForm = byId("edit-form");
const editor = byId("document-editor");
const deleteDialog = byId("delete-dialog");
const openCreatedButton = byId("open-created");
let activeDocumentId;
let createdDocumentId;

function showSection(id, focus = false) {
  for (const tab of tabs) {
    const active = tab.dataset.section === id;
    byId(tab.dataset.section).hidden = !active;
    if (active) {
      tab.setAttribute("aria-current", "true");
      if (focus) tab.focus();
    } else {
      tab.removeAttribute("aria-current");
    }
  }
}

function showStatus(id, message, state = "") {
  const status = byId(id + "-status");
  status.textContent = message;
  status.dataset.state = state;
  status.hidden = !message;
}

async function request(path, method = "GET", data) {
  const options = { method };
  if (data !== undefined) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(data);
  }

  const response = await fetch(path, options);
  const isJson = response.headers.get("content-type")?.includes("application/json");
  const body = isJson ? await response.json() : null;

  if (!response.ok) {
    const error = new Error(typeof body?.detail === "string" ? body.detail : "");
    error.status = response.status;
    throw error;
  }
  return body;
}

function displayError(section, error, fallback) {
  const message = error.status && error.status < 500 && error.message
    ? fallback + " " + error.message
    : fallback;
  showStatus(section, message, "error");
}

async function whileBusy(form, action) {
  const controls = Array.from(form.elements).filter((control) => !control.disabled);
  for (const control of controls) control.disabled = true;
  form.setAttribute("aria-busy", "true");
  try {
    await action();
  } finally {
    form.removeAttribute("aria-busy");
    for (const control of controls) control.disabled = false;
  }
}

function documentFields(form) {
  const values = new FormData(form);
  return {
    title: values.get("title").trim(),
    content: values.get("content").trim(),
    summary: values.get("summary").trim() || null,
  };
}

function validDocument(fields, section) {
  if (fields.title && fields.content) return true;
  showStatus(section, "عنوان و محتوا رو وارد کن.", "error");
  return false;
}

function renderResults(documents) {
  const list = byId("results-list");
  list.replaceChildren();
  byId("results").hidden = !documents.length;

  for (const doc of documents) {
    const item = document.createElement("li");
    item.className = "result";
    const header = document.createElement("div");
    header.className = "result-header";
    const title = document.createElement("h3");
    title.dir = "auto";
    title.textContent = doc.title;
    const score = document.createElement("span");
    score.className = "result-score";
    score.textContent = "امتیاز شباهت " + doc.score.toLocaleString("fa-IR", { maximumFractionDigits: 3 });
    const text = document.createElement("p");
    text.className = "result-content";
    text.dir = "auto";
    text.textContent = doc.content;
    const open = document.createElement("button");
    open.type = "button";
    open.className = "secondary";
    open.textContent = "باز کردن سند";
    open.addEventListener("click", () => openDocument(doc.doc_id));
    header.append(title, score);
    item.append(header, text, open);
    list.append(item);
  }
}

async function openDocument(id) {
  showSection("manage", true);
  if (!lookupForm.elements.docId.disabled) {
    lookupForm.elements.docId.value = id;
    await loadDocument(id);
  }
}

async function loadDocument(id) {
  if (editForm.getAttribute("aria-busy") === "true") return;
  await whileBusy(lookupForm, async () => {
    editor.hidden = true;
    activeDocumentId = undefined;
    showStatus("manage", "در حال خواندن سند…");
    try {
      const doc = await request("/get_doc/" + id);
      activeDocumentId = doc.id;
      editForm.elements.title.value = doc.title;
      editForm.elements.content.value = doc.content;
      editForm.elements.summary.value = doc.summary ?? "";
      byId("doc-meta").textContent = "سند " + doc.id.toLocaleString("fa-IR") + (doc.date ? " · " + doc.date : "");
      editor.hidden = false;
      showStatus("manage", "");
    } catch (error) {
      displayError("manage", error, "سند باز نشد.");
    }
  });
}

function updateDocument(action) {
  return whileBusy(lookupForm, () => whileBusy(editForm, action));
}

for (const tab of tabs) {
  tab.addEventListener("click", () => showSection(tab.dataset.section));
}

searchForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const inputText = searchForm.elements.query.value.trim();
  const limit = Number(searchForm.elements.limit.value);
  if (!inputText) {
    showStatus("search", "متن جست‌وجو رو وارد کن.", "error");
    return;
  }

  await whileBusy(searchForm, async () => {
    renderResults([]);
    showStatus("search", "در حال جست‌وجو…");
    try {
      const results = await request("/search_docs/", "POST", { input_text: inputText, limit });
      renderResults(results);
      showStatus("search", results.length ? "" : "سندی پیدا نشد.");
    } catch (error) {
      displayError("search", error, "جست‌وجو انجام نشد. بررسی کن Qdrant در دسترس باشه و حداقل یک سند بردار داشته باشه.");
    }
  });
});

createForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const fields = documentFields(createForm);
  const shouldIndex = createForm.elements.index.checked;
  if (!validDocument(fields, "create")) return;

  await whileBusy(createForm, async () => {
    showStatus("create", "در حال ثبت سند…");
    openCreatedButton.hidden = true;
    try {
      const doc = await request("/post_doc", "POST", fields);
      createdDocumentId = doc.id;
    } catch (error) {
      displayError("create", error, "ثبت سند انجام نشد.");
      return;
    }

    createForm.reset();
    openCreatedButton.hidden = false;
    const message = "سند شمارهٔ " + createdDocumentId.toLocaleString("fa-IR") + " ثبت شد.";
    showStatus("create", message + (shouldIndex ? " در حال ساخت بردار…" : ""), "success");
    if (shouldIndex) {
      try {
        await request("/post_embedding/" + createdDocumentId, "POST");
        showStatus("create", message + " بردار هم ذخیره شد.", "success");
      } catch {
        showStatus("create", message + " ساخت بردار ناموفق بود. از بخش مدیریت سند می‌تونی دوباره امتحان کنی.", "error");
      }
    }
  });
});

openCreatedButton.addEventListener("click", () => openDocument(createdDocumentId));

lookupForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = lookupForm.elements.docId.valueAsNumber;
  if (!Number.isSafeInteger(id) || id < 1) {
    showStatus("manage", "یک شناسهٔ صحیح و مثبت وارد کن.", "error");
    return;
  }
  await loadDocument(id);
});

editForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const fields = documentFields(editForm);
  if (!validDocument(fields, "manage")) return;

  await updateDocument(async () => {
    showStatus("manage", "در حال ذخیرهٔ تغییرات…");
    try {
      await request("/update_doc/" + activeDocumentId, "PUT", fields);
      showStatus("manage", "تغییرات ذخیره شد. اگر محتوا تغییر کرده، بردار رو به‌روزرسانی کن.", "success");
    } catch (error) {
      displayError("manage", error, "ذخیرهٔ تغییرات انجام نشد.");
    }
  });
});

byId("reindex").addEventListener("click", async () => {
  await updateDocument(async () => {
    showStatus("manage", "در حال ساخت بردار از متن ذخیره‌شده…");
    try {
      const result = await request("/post_embedding/" + activeDocumentId, "POST");
      showStatus("manage", "بردار " + result.vector_size.toLocaleString("fa-IR") + "بعدی ذخیره شد.", "success");
    } catch (error) {
      displayError("manage", error, "ذخیرهٔ بردار انجام نشد. اتصال Qdrant رو بررسی کن.");
    }
  });
});

byId("delete-doc").addEventListener("click", () => {
  deleteDialog.returnValue = "";
  deleteDialog.showModal();
});

deleteDialog.addEventListener("close", async () => {
  if (deleteDialog.returnValue !== "confirm") return;
  await updateDocument(async () => {
    showStatus("manage", "در حال حذف سند…");
    let vectorCleanupFailed = false;
    try {
      await request("/delete_embedding/" + activeDocumentId, "DELETE");
    } catch (error) {
      vectorCleanupFailed = error.status !== 404;
    }

    try {
      await request("/delete_doc/" + activeDocumentId, "DELETE");
      editor.hidden = true;
      activeDocumentId = undefined;
      lookupForm.reset();
      showStatus(
        "manage",
        vectorCleanupFailed ? "سند از SQLite حذف شد. حذف بردار در Qdrant تأیید نشد." : "سند حذف شد.",
        vectorCleanupFailed ? "error" : "success",
      );
    } catch (error) {
      displayError("manage", error, "سند از SQLite حذف نشد. در صورت نیاز بردارش رو دوباره بساز.");
    }
  });
});
