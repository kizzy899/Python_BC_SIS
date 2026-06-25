const fallbackStudentsText = `张三:20:男:90
赵颖丽:21:女:85
王五:19:男:92`;

let mode = "add";
let students = [];
let blocks = [];

const elements = {
  studentCount: document.querySelector("#student-count"),
  blockCount: document.querySelector("#block-count"),
  studentsBody: document.querySelector("#students-body"),
  blockchain: document.querySelector("#blockchain"),
  form: document.querySelector("#student-form"),
  message: document.querySelector("#message"),
  id: document.querySelector("#student-id"),
  name: document.querySelector("#name"),
  age: document.querySelector("#age"),
  gender: document.querySelector("#gender"),
  score: document.querySelector("#score"),
};

function hashText(text) {
  let hash = 0;
  for (let index = 0; index < text.length; index += 1) {
    hash = (hash << 5) - hash + text.charCodeAt(index);
    hash |= 0;
  }
  return Math.abs(hash).toString(16).padStart(8, "0");
}

function createBlock(action, data) {
  const previousHash = blocks.length ? blocks[blocks.length - 1].hash : "0";
  const payload = JSON.stringify({ index: blocks.length, action, data, previousHash });
  return {
    index: blocks.length,
    action,
    data,
    previousHash,
    hash: hashText(payload),
  };
}

function resetBlocks() {
  blocks = [createBlock("Genesis Block", { message: "Student system started" })];
}

function parseStudents(text) {
  return text
    .trim()
    .split(/\r?\n/)
    .filter(Boolean)
    .map((line, index) => {
      const parts = line.split(":");
      if (parts.length === 5) {
        return {
          id: parts[0],
          name: parts[1],
          age: Number(parts[2]),
          gender: parts[3],
          score: Number(parts[4]),
        };
      }
      return {
        id: String(index + 1),
        name: parts[0],
        age: Number(parts[1]),
        gender: parts[2],
        score: Number(parts[3]),
      };
    });
}

function renderStudents() {
  elements.studentsBody.innerHTML = students
    .map(
      (student) => `<tr>
        <td>${student.id}</td>
        <td>${student.name}</td>
        <td>${student.age}</td>
        <td>${student.gender}</td>
        <td>${student.score}</td>
      </tr>`
    )
    .join("");
  elements.studentCount.textContent = students.length;
}

function renderBlocks() {
  elements.blockchain.innerHTML = blocks
    .map(
      (block) => `<article class="block">
        <strong>Block ${block.index} · ${block.action}</strong>
        <dl>
          <dt>Previous</dt><dd>${block.previousHash}</dd>
          <dt>Hash</dt><dd>${block.hash}</dd>
          <dt>Data</dt><dd>${JSON.stringify(block.data)}</dd>
        </dl>
      </article>`
    )
    .join("");
  elements.blockCount.textContent = blocks.length;
}

function render() {
  renderStudents();
  renderBlocks();
}

function setMessage(text, type = "ok") {
  elements.message.textContent = text;
  elements.message.style.color = type === "error" ? "#c75522" : "#287d52";
}

function getFormStudent() {
  return {
    id: elements.id.value.trim(),
    name: elements.name.value.trim(),
    age: Number(elements.age.value),
    gender: elements.gender.value.trim(),
    score: Number(elements.score.value),
  };
}

function addStudent(student) {
  if (students.some((item) => item.id === student.id)) {
    setMessage("该学生 ID 已存在。", "error");
    return;
  }
  students.push(student);
  blocks.push(createBlock("Add Student", student));
  setMessage("已添加学生，并生成新区块。可以继续切换功能菜单演示。 ");
}

function updateStudent(student) {
  const index = students.findIndex((item) => item.id === student.id);
  if (index === -1) {
    setMessage("未找到该学生，无法更新。", "error");
    return;
  }
  const before = students[index];
  students[index] = student;
  blocks.push(createBlock("Update Student", { before, after: student }));
  setMessage("已更新学生，并生成新区块。 ");
}

function deleteStudent(studentId) {
  const index = students.findIndex((item) => item.id === studentId);
  if (index === -1) {
    setMessage("未找到该学生，无法删除。", "error");
    return;
  }
  const [removed] = students.splice(index, 1);
  blocks.push(createBlock("Delete Student", removed));
  setMessage("已删除学生，并生成新区块。 ");
}

function selectMode(nextMode) {
  mode = nextMode;
  if (mode === "reset") {
    initialize(fallbackStudentsText);
    setMessage("演示数据已重置。 ");
    return;
  }
  setMessage(`当前模式：${mode === "add" ? "添加" : mode === "update" ? "更新" : "删除"}。`);
}

async function loadStudentsText() {
  try {
    const response = await fetch("../docs/students.txt", { cache: "no-store" });
    if (!response.ok) {
      throw new Error("cannot load docs/students.txt");
    }
    return await response.text();
  } catch (error) {
    return fallbackStudentsText;
  }
}

function initialize(text) {
  students = parseStudents(text);
  resetBlocks();
  render();
}

document.querySelectorAll("[data-action]").forEach((button) => {
  button.addEventListener("click", () => selectMode(button.dataset.action));
});

elements.form.addEventListener("submit", (event) => {
  event.preventDefault();
  const student = getFormStudent();
  if (!student.id || !student.name || !student.age || !student.gender || Number.isNaN(student.score)) {
    setMessage("请填写完整的学生信息。", "error");
    return;
  }

  if (mode === "add") {
    addStudent(student);
  } else if (mode === "update") {
    updateStudent(student);
  } else if (mode === "delete") {
    deleteStudent(student.id);
  }
  render();
});

loadStudentsText().then(initialize);
