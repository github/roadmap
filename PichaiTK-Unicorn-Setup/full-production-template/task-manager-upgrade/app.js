// ADVANCED TASK MANAGER MODULE

let tasks = [];
let users = ["Alice","Bob","Admin"];

function addTask(){
  const title = document.getElementById("tTitle").value;
  const desc = document.getElementById("tDesc").value;
  const priority = document.getElementById("tPriority").value;
  const status = document.getElementById("tStatus").value;
  const due = document.getElementById("tDue").value;
  const assigned = document.getElementById("tAssign").value;

  tasks.push({
    id: Date.now(),
    title, desc, priority, status, due, assigned,
    created: new Date().toISOString()
  });

  renderTasks();
}

function renderTasks(){
  const q = document.getElementById("searchTask").value?.toLowerCase() || "";
  const filterStatus = document.getElementById("filterStatus").value;
  const filterPriority = document.getElementById("filterPriority").value;
  const sort = document.getElementById("sortBy").value;

  let list = tasks.filter(t=>
    (t.title.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q)) &&
    (filterStatus==="" || t.status===filterStatus) &&
    (filterPriority==="" || t.priority===filterPriority)
  );

  if(sort==="due") list.sort((a,b)=> new Date(a.due)-new Date(b.due));
  if(sort==="priority") list.sort((a,b)=> a.priority.localeCompare(b.priority));
  if(sort==="created") list.sort((a,b)=> new Date(b.created)-new Date(a.created));

  document.getElementById("taskList").innerHTML = list.map(t=>{
    const today = new Date().toISOString().split("T")[0];
    let highlight = "";
    if(t.due <= today) highlight = "style='border:2px solid red'";

    return `
      <div class="card" ${highlight}>
        <b>${t.title}</b> (${t.priority})<br>
        ${t.desc}<br>
        Status: ${t.status}<br>
        Due: ${t.due}<br>
        Assigned: ${t.assigned}
      </div>
    `;
  }).join("");
}

function renderTaskUI(){
  return `
  <div class="card">
    <h2>Task Manager</h2>

    <input id="searchTask" placeholder="Search tasks..." oninput="renderTasks()" />

    <select id="filterStatus" onchange="renderTasks()">
      <option value="">All Status</option>
      <option>Todo</option>
      <option>In Progress</option>
      <option>Review</option>
      <option>Done</option>
    </select>

    <select id="filterPriority" onchange="renderTasks()">
      <option value="">All Priority</option>
      <option>Low</option>
      <option>Medium</option>
      <option>High</option>
    </select>

    <select id="sortBy" onchange="renderTasks()">
      <option value="">Sort</option>
      <option value="due">Due Date</option>
      <option value="priority">Priority</option>
      <option value="created">Created</option>
    </select>

    <hr>

    <input id="tTitle" placeholder="Title" />
    <input id="tDesc" placeholder="Description" />

    <select id="tPriority">
      <option>Low</option>
      <option>Medium</option>
      <option>High</option>
    </select>

    <select id="tStatus">
      <option>Todo</option>
      <option>In Progress</option>
      <option>Review</option>
      <option>Done</option>
    </select>

    <input id="tDue" type="date" />

    <select id="tAssign">
      ${users.map(u=>`<option>${u}</option>`).join("")}
    </select>

    <button onclick="addTask()">Add Task</button>

    <div id="taskList"></div>
  </div>
  `;
}
