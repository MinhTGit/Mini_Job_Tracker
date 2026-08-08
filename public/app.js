const form = document.getElementById("job-form");
const jobsBody = document.getElementById("jobs-body");
const tableWrapper = document.getElementById("table-wrapper");
const emptyMessage = document.getElementById("empty-message");
const loadingMessage = document.getElementById("loading-message");
const formMessage = document.getElementById("form-message");
const statusFilter = document.getElementById("status-filter");

let jobs = [];
const statusOptions = ["Applied", "Interview", "Offer", "Rejected"];

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function updateStats() {
  document.getElementById("total-count").textContent = jobs.length;
  document.getElementById("applied-count").textContent =
    jobs.filter(job => job.status === "Applied").length;
  document.getElementById("interview-count").textContent =
    jobs.filter(job => job.status === "Interview").length;
  document.getElementById("offer-count").textContent =
    jobs.filter(job => job.status === "Offer").length;
}

function renderJobs() {
  const filter = statusFilter.value;
  const visibleJobs =
    filter === "All" ? jobs : jobs.filter(job => job.status === filter);

  jobsBody.innerHTML = "";

  if (jobs.length === 0) {
    tableWrapper.hidden = true;
    emptyMessage.hidden = false;
    return;
  }

  if (visibleJobs.length === 0) {
    tableWrapper.hidden = true;
    emptyMessage.hidden = false;
    emptyMessage.textContent = `No ${filter.toLowerCase()} applications.`;
    return;
  }

  emptyMessage.hidden = true;
  emptyMessage.textContent = "No applications yet. Add your first application above.";
  tableWrapper.hidden = false;

  for (const job of visibleJobs) {
    const row = document.createElement("tr");

    const options = statusOptions.map(status =>
      `<option value="${status}" ${job.status === status ? "selected" : ""}>${status}</option>`
    ).join("");

    row.innerHTML = `
      <td>${escapeHtml(job.company)}</td>
      <td>${escapeHtml(job.position)}</td>
      <td>${escapeHtml(job.date_applied || "-")}</td>
      <td>
        <select class="status-select" data-id="${job.id}" aria-label="Update status">
          ${options}
        </select>
      </td>
      <td class="notes-cell">${escapeHtml(job.notes || "-")}</td>
      <td>
        <button class="delete-button" data-id="${job.id}" type="button">Delete</button>
      </td>
    `;

    jobsBody.appendChild(row);
  }

  document.querySelectorAll(".status-select").forEach(select => {
    select.addEventListener("change", async () => {
      await updateStatus(Number(select.dataset.id), select.value);
    });
  });

  document.querySelectorAll(".delete-button").forEach(button => {
    button.addEventListener("click", async () => {
      if (window.confirm("Delete this job application?")) {
        await deleteJob(Number(button.dataset.id));
      }
    });
  });
}

async function loadJobs() {
  loadingMessage.hidden = false;
  tableWrapper.hidden = true;
  emptyMessage.hidden = true;

  try {
    const response = await fetch("/api/jobs");
    if (!response.ok) throw new Error("Could not load applications.");

    const data = await response.json();
    jobs = data.jobs ?? [];
    updateStats();
    renderJobs();
  } catch (error) {
    emptyMessage.hidden = false;
    emptyMessage.textContent =
      "Could not load applications. Check the D1 database configuration.";
  } finally {
    loadingMessage.hidden = true;
  }
}

async function updateStatus(jobId, status) {
  const response = await fetch(`/api/jobs/${jobId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status })
  });

  if (!response.ok) {
    window.alert("Could not update the status.");
  }

  await loadJobs();
}

async function deleteJob(jobId) {
  const response = await fetch(`/api/jobs/${jobId}`, {
    method: "DELETE"
  });

  if (!response.ok) {
    window.alert("Could not delete the application.");
    return;
  }

  await loadJobs();
}

form.addEventListener("submit", async event => {
  event.preventDefault();

  const submitButton = form.querySelector('button[type="submit"]');
  submitButton.disabled = true;
  formMessage.classList.remove("error");
  formMessage.textContent = "Saving…";

  const payload = {
    company: document.getElementById("company").value,
    position: document.getElementById("position").value,
    status: document.getElementById("status").value,
    date_applied: document.getElementById("date_applied").value,
    notes: document.getElementById("notes").value
  };

  try {
    const response = await fetch("/api/jobs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Could not add application.");

    form.reset();
    document.getElementById("status").value = "Applied";
    formMessage.textContent = "Application added.";
    await loadJobs();
  } catch (error) {
    formMessage.classList.add("error");
    formMessage.textContent = error.message;
  } finally {
    submitButton.disabled = false;
  }
});

statusFilter.addEventListener("change", renderJobs);
loadJobs();
