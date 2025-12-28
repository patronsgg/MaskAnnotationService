const API_BASE = "/api/v1";

const state = {
  token: localStorage.getItem("token") || "",
  username: localStorage.getItem("username") || "",
  activeProject: null,
  classesByProject: {},
  imagesByProject: {},
  tasksByProject: {},
  showBoxes: true,
  fitImage: true,
  currentImageId: null,
};

const elements = {
  navButtons: document.querySelectorAll(".nav-btn"),
  views: {
    auth: document.getElementById("view-auth"),
    projects: document.getElementById("view-projects"),
    upload: document.getElementById("view-upload"),
    gallery: document.getElementById("view-gallery"),
    tasks: document.getElementById("view-tasks"),
    classes: document.getElementById("view-classes"),
  },
  sessionUser: document.getElementById("sessionUser"),
  activeProjectName: document.getElementById("activeProjectName"),
  toast: document.getElementById("toast"),
  logoutBtn: document.getElementById("logoutBtn"),
  refreshBtn: document.getElementById("refreshBtn"),
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),
  projectForm: document.getElementById("projectForm"),
  projectsList: document.getElementById("projectsList"),
  loadProjectsBtn: document.getElementById("loadProjectsBtn"),
  uploadForm: document.getElementById("uploadForm"),
  uploadImagesList: document.getElementById("uploadImagesList"),
  loadImagesBtn: document.getElementById("loadImagesBtn"),
  galleryList: document.getElementById("galleryList"),
  refreshGalleryBtn: document.getElementById("refreshGalleryBtn"),
  imageCanvas: document.getElementById("imageCanvas"),
  viewerMeta: document.getElementById("viewerMeta"),
  viewerStats: document.getElementById("viewerStats"),
  toggleBoxesBtn: document.getElementById("toggleBoxesBtn"),
  fitImageBtn: document.getElementById("fitImageBtn"),
  classForm: document.getElementById("classForm"),
  classColorPreview: document.getElementById("classColorPreview"),
  classesList: document.getElementById("classesList"),
  loadClassesBtn: document.getElementById("loadClassesBtn"),
  runTaskBtn: document.getElementById("runTaskBtn"),
  lastTaskHint: document.getElementById("lastTaskHint"),
  taskStatusForm: document.getElementById("taskStatusForm"),
  taskIdInput: document.getElementById("taskIdInput"),
  taskStatusOutput: document.getElementById("taskStatusOutput"),
  tasksList: document.getElementById("tasksList"),
  refreshTasksBtn: document.getElementById("refreshTasksBtn"),
};

const storedProject = localStorage.getItem("activeProject");
if (storedProject) {
  try {
    state.activeProject = JSON.parse(storedProject);
  } catch (error) {
    state.activeProject = null;
  }
}

function showToast(message, isError = false) {
  elements.toast.textContent = message;
  elements.toast.classList.toggle("error", isError);
  elements.toast.classList.add("show");
  clearTimeout(showToast._timeout);
  showToast._timeout = setTimeout(() => {
    elements.toast.classList.remove("show");
  }, 2600);
}

function updateAuthState() {
  const isAuthed = Boolean(state.token);
  elements.sessionUser.textContent = isAuthed ? state.username : "Гость";
  elements.navButtons.forEach((btn) => {
    btn.disabled = !isAuthed;
  });
  if (!isAuthed) {
    showView("auth");
  }
}

function updateActiveProjectView() {
  if (state.activeProject) {
    elements.activeProjectName.textContent = `${state.activeProject.name} (#${state.activeProject.id})`;
  } else {
    elements.activeProjectName.textContent = "не выбран";
  }
}

function setActiveProject(project) {
  state.activeProject = project;
  localStorage.setItem("activeProject", JSON.stringify(project));
  updateActiveProjectView();
  loadImages();
  loadClasses();
  renderTasksList();
}

function clearActiveProject() {
  state.activeProject = null;
  localStorage.removeItem("activeProject");
  updateActiveProjectView();
}

function showView(name) {
  Object.entries(elements.views).forEach(([key, view]) => {
    view.classList.toggle("active", key === name);
  });
  elements.navButtons.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === name);
  });
  if (name !== "auth" && !state.token) {
    showView("auth");
    return;
  }
  if (name === "projects") {
    loadProjects();
  }
  if (name === "upload") {
    loadImages();
  }
  if (name === "gallery") {
    loadImages();
  }
  if (name === "classes") {
    loadClasses();
  }
  if (name === "tasks") {
    renderTasksList();
  }
}

async function fetchJSON(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (options.json) {
    headers.set("Content-Type", "application/json");
  }
  if (state.token) {
    headers.set("Authorization", `Bearer ${state.token}`);
  }
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!response.ok) {
    const text = await response.text();
    let message = text || response.statusText;
    try {
      const parsed = JSON.parse(text);
      message = parsed.detail || JSON.stringify(parsed);
    } catch (error) {}
    if (response.status === 401) {
      logout();
    }
    throw new Error(message);
  }
  const contentType = response.headers.get("Content-Type") || "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return response.text();
}

async function login(username, password) {
  const body = new URLSearchParams({ username, password });
  const response = await fetchJSON("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  state.token = response.access_token;
  state.username = username;
  localStorage.setItem("token", state.token);
  localStorage.setItem("username", state.username);
  updateAuthState();
  showView("projects");
  showToast("Вход выполнен");
}

async function register(username, password) {
  await fetchJSON("/auth/register", {
    method: "POST",
    json: true,
    body: JSON.stringify({ username, password_hash: password }),
  });
  showToast("Регистрация успешна, войдите");
}

function logout() {
  state.token = "";
  state.username = "";
  localStorage.removeItem("token");
  localStorage.removeItem("username");
  clearActiveProject();
  updateAuthState();
}

function formatDate(value) {
  if (!value) {
    return "";
  }
  const date = new Date(value);
  return date.toLocaleString("ru-RU");
}

async function loadProjects() {
  if (!state.token) {
    return;
  }
  elements.projectsList.innerHTML = "";
  try {
    const projects = await fetchJSON("/projects");
    if (!projects.length) {
      elements.projectsList.innerHTML = "<div class='muted'>Проекты еще не созданы.</div>";
      return;
    }
    projects.forEach((project) => {
      const item = document.createElement("div");
      item.className = "list-item";
      item.innerHTML = `
        <div class="title">${project.name}</div>
        <div class="row"><span>ID: ${project.id}</span><span>${formatDate(project.created_at)}</span></div>
        <div class="row"><span>${project.description || "Без описания"}</span></div>
        <div class="list-actions">
          <button class="ghost-btn select-project-btn">Сделать активным</button>
        </div>
      `;
      item.querySelector(".select-project-btn").addEventListener("click", () => {
        setActiveProject(project);
        showToast(`Проект "${project.name}" активирован`);
      });
      elements.projectsList.appendChild(item);
    });
  } catch (error) {
    showToast(`Ошибка загрузки проектов: ${error.message}`, true);
  }
}

async function createProject(form) {
  const formData = new FormData(form);
  const payload = {
    name: formData.get("name"),
    description: formData.get("description") || null,
  };
  try {
    const result = await fetchJSON("/projects", {
      method: "POST",
      json: true,
      body: JSON.stringify(payload),
    });
    showToast(`Проект создан: ID ${result.project_id}`);
    form.reset();
    await loadProjects();
  } catch (error) {
    showToast(`Не удалось создать проект: ${error.message}`, true);
  }
}

async function loadImages() {
  elements.uploadImagesList.innerHTML = "";
  elements.galleryList.innerHTML = "";
  if (!state.activeProject) {
    const message = "<div class='muted'>Сначала выберите проект.</div>";
    elements.uploadImagesList.innerHTML = message;
    elements.galleryList.innerHTML = message;
    return;
  }
  try {
    const images = await fetchJSON(`/projects/${state.activeProject.id}/images`);
    state.imagesByProject[state.activeProject.id] = images;
    const renderTarget = (listEl, withOpen) => {
      listEl.innerHTML = "";
      if (!images.length) {
        listEl.innerHTML = "<div class='muted'>Изображения пока не загружены.</div>";
        return;
      }
      images.forEach((image) => {
        const item = document.createElement("div");
        item.className = "list-item";
        item.innerHTML = `
          <div class="title">Изображение #${image.id}</div>
          <div class="row"><span>${formatDate(image.created_at)}</span><span>Проект ${image.project_id}</span></div>
          ${withOpen ? "<div class='list-actions'><button class='ghost-btn open-image-btn'>Открыть</button></div>" : ""}
        `;
        if (withOpen) {
          item.querySelector(".open-image-btn").addEventListener("click", () => {
            openImage(image.id);
          });
        }
        listEl.appendChild(item);
      });
    };
    renderTarget(elements.uploadImagesList, false);
    renderTarget(elements.galleryList, true);
  } catch (error) {
    showToast(`Ошибка загрузки изображений: ${error.message}`, true);
  }
}

async function uploadImages(form) {
  if (!state.activeProject) {
    showToast("Сначала выберите проект.", true);
    return;
  }
  const formData = new FormData(form);
  try {
    const result = await fetchJSON(`/projects/${state.activeProject.id}/images`, {
      method: "POST",
      body: formData,
    });
    showToast(`Файлы загружены, ID ${result.image_id}`);
    form.reset();
    await loadImages();
  } catch (error) {
    showToast(`Ошибка загрузки: ${error.message}`, true);
  }
}

async function loadClasses() {
  elements.classesList.innerHTML = "";
  if (!state.activeProject) {
    elements.classesList.innerHTML = "<div class='muted'>Сначала выберите проект.</div>";
    return;
  }
  try {
    const classes = await fetchJSON(`/project/${state.activeProject.id}/classes`);
    state.classesByProject[state.activeProject.id] = classes;
    if (!classes.length) {
      elements.classesList.innerHTML = "<div class='muted'>Классы еще не добавлены.</div>";
      return;
    }
    classes.forEach((cls) => {
      const item = document.createElement("div");
      item.className = "list-item";
      const color = `rgb(${cls.red}, ${cls.green}, ${cls.blue})`;
      item.innerHTML = `
        <div class="title">${cls.name}</div>
        <div class="row"><span>ID: ${cls.id}</span><span>${color}</span></div>
        <div class="row"><span>RGB: ${cls.red}, ${cls.green}, ${cls.blue}</span></div>
        <div class="list-actions">
          <button class="ghost-btn delete-class-btn">Удалить</button>
        </div>
      `;
      item.querySelector(".delete-class-btn").addEventListener("click", () => {
        deleteClass(cls.id);
      });
      elements.classesList.appendChild(item);
    });
  } catch (error) {
    showToast(`Ошибка загрузки классов: ${error.message}`, true);
  }
}

async function addClass(form) {
  if (!state.activeProject) {
    showToast("Сначала выберите проект.", true);
    return;
  }
  const formData = new FormData(form);
  const payload = [
    {
      name: formData.get("name"),
      red: Number(formData.get("red")),
      green: Number(formData.get("green")),
      blue: Number(formData.get("blue")),
    },
  ];
  try {
    await fetchJSON(`/project/${state.activeProject.id}/classes`, {
      method: "POST",
      json: true,
      body: JSON.stringify(payload),
    });
    showToast("Класс добавлен");
    form.reset();
    updateClassPreview();
    await loadClasses();
  } catch (error) {
    showToast(`Ошибка добавления класса: ${error.message}`, true);
  }
}

async function deleteClass(classId) {
  if (!state.activeProject) {
    return;
  }
  try {
    await fetchJSON(`/project/${state.activeProject.id}/classes/${classId}`, {
      method: "DELETE",
    });
    showToast("Класс удален");
    await loadClasses();
  } catch (error) {
    showToast(`Ошибка удаления класса: ${error.message}`, true);
  }
}

function getTasksForProject(projectId) {
  return state.tasksByProject[projectId] || [];
}

function upsertTask(projectId, task) {
  const tasks = getTasksForProject(projectId);
  const index = tasks.findIndex((item) => item.id === task.id);
  if (index >= 0) {
    tasks[index] = { ...tasks[index], ...task };
  } else {
    tasks.unshift(task);
  }
  state.tasksByProject[projectId] = tasks;
}

function renderTasksList() {
  elements.tasksList.innerHTML = "";
  if (!state.activeProject) {
    elements.tasksList.innerHTML = "<div class='muted'>Сначала выберите проект.</div>";
    elements.lastTaskHint.textContent = "Последняя задача: —";
    return;
  }
  const tasks = getTasksForProject(state.activeProject.id);
  if (!tasks.length) {
    elements.tasksList.innerHTML = "<div class='muted'>Задачи еще не запускались.</div>";
    elements.lastTaskHint.textContent = "Последняя задача: —";
    return;
  }
  elements.lastTaskHint.textContent = `Последняя задача: #${tasks[0].id}`;
  tasks.forEach((task) => {
    const item = document.createElement("div");
    item.className = "list-item";
    item.innerHTML = `
      <div class="title">Задача #${task.id}</div>
      <div class="row"><span>Статус: ${task.status ?? "unknown"}</span><span>${formatDate(task.created_at)}</span></div>
      <div class="list-actions">
        <button class="ghost-btn check-task-btn">Проверить</button>
      </div>
    `;
    item.querySelector(".check-task-btn").addEventListener("click", () => {
      refreshTaskStatus(task.id, false);
    });
    elements.tasksList.appendChild(item);
  });
}

async function createTask() {
  if (!state.activeProject) {
    showToast("Сначала выберите проект.", true);
    return;
  }
  elements.runTaskBtn.disabled = true;
  try {
    const result = await fetchJSON(`/projects/${state.activeProject.id}/tasks`, {
      method: "POST",
    });
    const task = {
      id: result.task_id,
      project_id: state.activeProject.id,
      status: null,
      created_at: new Date().toISOString(),
    };
    upsertTask(state.activeProject.id, task);
    elements.taskIdInput.value = result.task_id;
    renderTasksList();
    elements.taskStatusOutput.textContent = `Задача #${result.task_id} создана.`;
    showToast("Задача запущена");
    await refreshTaskStatus(result.task_id, true);
  } catch (error) {
    showToast(`Ошибка запуска: ${error.message}`, true);
  } finally {
    elements.runTaskBtn.disabled = false;
  }
}

async function refreshTaskStatus(taskId, silent) {
  if (!taskId) {
    showToast("Введите ID задачи.", true);
    return;
  }
  try {
    const task = await fetchJSON(`/tasks/${taskId}/status`);
    upsertTask(task.project_id, task);
    if (state.activeProject && state.activeProject.id === task.project_id) {
      renderTasksList();
    }
    elements.taskStatusOutput.textContent = `Задача #${task.id}: status=${task.status}, создана ${formatDate(task.created_at)}`;
    if (!silent) {
      showToast("Статус обновлен");
    }
  } catch (error) {
    elements.taskStatusOutput.textContent = `Ошибка: ${error.message}`;
    if (!silent) {
      showToast(`Ошибка статуса: ${error.message}`, true);
    }
  }
}

async function refreshAllTasks() {
  if (!state.activeProject) {
    showToast("Сначала выберите проект.", true);
    return;
  }
  const tasks = getTasksForProject(state.activeProject.id);
  if (!tasks.length) {
    showToast("Нет задач для обновления.", true);
    return;
  }
  for (const task of tasks) {
    await refreshTaskStatus(task.id, true);
  }
  showToast("Статусы обновлены");
}

function updateClassPreview() {
  const red = Number(elements.classForm.red.value || 0);
  const green = Number(elements.classForm.green.value || 0);
  const blue = Number(elements.classForm.blue.value || 0);
  elements.classColorPreview.style.background = `rgb(${red}, ${green}, ${blue})`;
}

async function openImage(imageId) {
  if (!state.activeProject) {
    return;
  }
  state.currentImageId = imageId;
  try {
    const imageUrl = await fetchImageFile(imageId, "image");
    const img = new Image();
    img.onload = async () => {
      const annotations = await loadAnnotations(imageId);
      drawImageWithAnnotations(img, annotations);
      elements.viewerMeta.textContent = `Изображение #${imageId} — ${img.naturalWidth}x${img.naturalHeight}`;
      URL.revokeObjectURL(imageUrl);
    };
    img.src = imageUrl;
  } catch (error) {
    showToast(`Не удалось открыть изображение: ${error.message}`, true);
  }
}

async function fetchImageFile(imageId, kind) {
  const response = await fetch(`${API_BASE}/images/${imageId}/file?kind=${kind}`, {
    headers: {
      Authorization: `Bearer ${state.token}`,
    },
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Ошибка загрузки файла");
  }
  const blob = await response.blob();
  return URL.createObjectURL(blob);
}

async function loadAnnotations(imageId) {
  try {
    return await fetchJSON(`/images/${imageId}/annotations`);
  } catch (error) {
    showToast(`Ошибка загрузки аннотаций: ${error.message}`, true);
    return [];
  }
}

function getClassMap() {
  const classes = state.activeProject ? state.classesByProject[state.activeProject.id] || [] : [];
  return classes.reduce((map, cls) => {
    map[cls.id] = {
      name: cls.name,
      color: `rgb(${cls.red}, ${cls.green}, ${cls.blue})`,
    };
    return map;
  }, {});
}

function drawImageWithAnnotations(img, annotations) {
  const canvas = elements.imageCanvas;
  const ctx = canvas.getContext("2d");
  canvas.width = img.naturalWidth;
  canvas.height = img.naturalHeight;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(img, 0, 0);

  if (!state.showBoxes) {
    updateCanvasFit();
    elements.viewerStats.textContent = "Боксы скрыты.";
    return;
  }

  const classMap = getClassMap();
  annotations.forEach((annotation) => {
    const region = annotation.data?.region;
    if (!region || !region.origin || !region.size) {
      return;
    }
    const { x, y } = region.origin;
    const { width, height } = region.size;
    const cls = classMap[annotation.class_id];
    const color = cls ? cls.color : "#111111";

    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = Math.max(2, Math.round(canvas.width / 500));
    ctx.fillStyle = color;
    ctx.globalAlpha = 0.12;
    ctx.fillRect(x, y, width, height);
    ctx.globalAlpha = 1;
    ctx.strokeRect(x, y, width, height);
    if (cls) {
      ctx.font = "14px Manrope";
      ctx.fillStyle = color;
      ctx.fillText(cls.name, x + 4, Math.max(16, y - 6));
    }
    ctx.restore();
  });
  elements.viewerStats.textContent = `Аннотаций: ${annotations.length}`;
  updateCanvasFit();
}

function updateCanvasFit() {
  if (state.fitImage) {
    elements.imageCanvas.style.width = "100%";
    elements.imageCanvas.style.height = "auto";
  } else {
    elements.imageCanvas.style.width = `${elements.imageCanvas.width}px`;
    elements.imageCanvas.style.height = `${elements.imageCanvas.height}px`;
  }
}

function handleRefresh() {
  const active = document.querySelector(".nav-btn.active");
  if (!active) {
    return;
  }
  showView(active.dataset.view);
}

elements.navButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    showView(btn.dataset.view);
  });
});

elements.logoutBtn.addEventListener("click", logout);
elements.refreshBtn.addEventListener("click", handleRefresh);

elements.loginForm.addEventListener("submit", (event) => {
  event.preventDefault();
  login(event.target.username.value.trim(), event.target.password.value.trim());
});

elements.registerForm.addEventListener("submit", (event) => {
  event.preventDefault();
  register(event.target.username.value.trim(), event.target.password.value.trim());
});

elements.projectForm.addEventListener("submit", (event) => {
  event.preventDefault();
  createProject(event.target);
});

elements.loadProjectsBtn.addEventListener("click", loadProjects);
elements.uploadForm.addEventListener("submit", (event) => {
  event.preventDefault();
  uploadImages(event.target);
});
elements.loadImagesBtn.addEventListener("click", loadImages);
elements.refreshGalleryBtn.addEventListener("click", loadImages);

elements.toggleBoxesBtn.addEventListener("click", () => {
  state.showBoxes = !state.showBoxes;
  elements.toggleBoxesBtn.textContent = state.showBoxes ? "Скрыть боксы" : "Показать боксы";
  if (state.currentImageId) {
    openImage(state.currentImageId);
  }
});

elements.fitImageBtn.addEventListener("click", () => {
  state.fitImage = !state.fitImage;
  elements.fitImageBtn.textContent = state.fitImage ? "Вписать" : "Реальный размер";
  updateCanvasFit();
});

elements.classForm.addEventListener("input", updateClassPreview);
elements.classForm.addEventListener("submit", (event) => {
  event.preventDefault();
  addClass(event.target);
});
elements.loadClassesBtn.addEventListener("click", loadClasses);
elements.runTaskBtn.addEventListener("click", createTask);
elements.taskStatusForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const taskId = Number(elements.taskIdInput.value);
  refreshTaskStatus(taskId, false);
});
elements.refreshTasksBtn.addEventListener("click", refreshAllTasks);

window.addEventListener("resize", updateCanvasFit);

updateAuthState();
updateActiveProjectView();
if (state.token) {
  showView("projects");
} else {
  showView("auth");
}
updateClassPreview();
