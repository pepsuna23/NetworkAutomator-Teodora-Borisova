const API_URL = '/api';

const i18n = {
    en: {
        app_title: "Network Automator", nav_dashboard: "Dashboard", nav_inventory: "Inventory", nav_batch: "Batch Execution", nav_backups: "Backups & Diff", nav_logs: "Logs", title_overview: "Overview", quick_stats: "Quick Stats", stat_managed: "Managed Devices:", stat_backups: "Recent Backups:", recent_exec: "Recent Executions", th_time: "Time", th_device_id: "Device ID", th_task: "Task", th_status: "Status", th_name: "Name", th_ip: "IP Address", th_type: "Type", th_proto: "Protocol", th_actions: "Actions", th_version: "Version", th_schedule: "Schedule", th_output: "Output", btn_add_device: "Add Device", title_batch_exec: "Batch Execution & Scheduling", lbl_select_devices: "Select Devices", lbl_command: "Command (CLI)", btn_run: "Run Now", btn_trigger_backup: "Trigger Backup", btn_schedule: "Schedule", msg_dispatched: "Task dispatched successfully.", title_scheduled: "Scheduled Jobs", msg_no_jobs: "No active jobs", title_backups: "Configuration Backups", btn_compare: "Compare", title_config_view: "Configuration View", btn_close: "Close", btn_delete: "Delete", btn_view_content: "View Content", lbl_language: "Language", btn_export_csv: "Export CSV"
    },
    bg: {
        app_title: "Мрежов Автоматизатор", nav_dashboard: "Табло", nav_inventory: "Инвентар", nav_batch: "Пакетно изпълнение", nav_backups: "Архиви и Разлики", nav_logs: "Журнали", title_overview: "Преглед", quick_stats: "Бързи Статистики", stat_managed: "Управлявани устройства:", stat_backups: "Последни архиви:", recent_exec: "Последни изпълнения", th_time: "Време", th_device_id: "ID Устройство", th_task: "Задача", th_status: "Статус", th_name: "Име", th_ip: "IP Адрес", th_type: "Тип", th_proto: "Протокол", th_actions: "Действия", th_version: "Версия", th_schedule: "График", th_output: "Изход", btn_add_device: "Добави устройство", title_batch_exec: "Пакетно изпълнение и График", lbl_select_devices: "Избери устройства", lbl_command: "Команда (CLI)", btn_run: "Изпълни сега", btn_trigger_backup: "Стартирай архив", btn_schedule: "Планирай", msg_dispatched: "Задачата е изпратена успешно.", title_scheduled: "Планирани задачи", msg_no_jobs: "Няма активни задачи", title_backups: "Архиви на конфигурации", btn_compare: "Сравни", title_config_view: "Преглед на конфигурация", btn_close: "Затвори", btn_delete: "Изтрий", btn_view_content: "Преглед", lbl_language: "Език", btn_export_csv: "Експорт CSV"
    }
};

let currentLang = 'en';

function changeLanguage(lang) {
    currentLang = lang;
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (i18n[lang] && i18n[lang][key]) {
            el.innerText = i18n[lang][key];
        }
    });
    
    // Refresh tables to translate dynamic buttons
    const activeView = document.querySelector('.view.active').id;
    if(activeView === 'inventory') loadDevices();
    if(activeView === 'logs' || activeView === 'dashboard') loadLogs();
    if(activeView === 'backups') loadBackups();
}

// Navigation Manager
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', () => {
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        item.classList.add('active');
        
        const target = item.getAttribute('data-target');
        document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
        document.getElementById(target).classList.add('active');
        
        // Refresh data on view change
        if(target === 'inventory') loadDevices();
        if(target === 'execution') loadDevicesForExec();
        if(target === 'logs' || target === 'dashboard') loadLogs();
        if(target === 'backups') loadBackups();
    });
});

// Modals
function openModal(id) { document.getElementById(id).classList.add('active'); }
function closeModal(id) { document.getElementById(id).classList.remove('active'); }

// Fetch Helpers
async function apiCall(endpoint, method = 'GET', body = null) {
    const config = { method, headers: { 'Content-Type': 'application/json' } };
    if (body) config.body = JSON.stringify(body);
    const res = await fetch(API_URL + endpoint, config);
    return await res.json();
}

// Device Management
async function loadDevices() {
    const devices = await apiCall('/devices');
    const tbody = document.getElementById('inventory-body');
    tbody.innerHTML = '';
    
    devices.forEach(d => {
        tbody.innerHTML += `
            <tr>
                <td>
                  <span style="display:inline-block; width:10px; height:10px; background-color:${d.is_online ? 'var(--success)' : 'var(--danger)'}; border-radius:50%; margin-right:8px; box-shadow: 0 0 8px ${d.is_online ? 'rgba(16, 185, 129, 0.4)' : 'rgba(239, 68, 68, 0.4)'};"></span>
                  ${d.name}
                </td>
                <td>${d.ip_address}</td>
                <td><span class="status success">${d.device_type}</span></td>
                <td>${d.protocol.toUpperCase()}</td>
                <td>
                    <button class="btn-danger" style="padding:6px 12px; font-size:0.75rem;" onclick="deleteDevice(${d.id})">${i18n[currentLang].btn_delete}</button>
                </td>
            </tr>
        `;
    });
    document.getElementById('stat-devices').innerText = devices.length;
}

async function addDevice(e) {
    e.preventDefault();
    const payload = {
        name: document.getElementById('dev-name').value,
        ip_address: document.getElementById('dev-ip').value,
        device_type: document.getElementById('dev-type').value,
        username: document.getElementById('dev-user').value,
        password: document.getElementById('dev-pass').value,
        secret: document.getElementById('dev-secret').value || null,
        protocol: document.getElementById('dev-proto').value
    };
    await apiCall('/devices', 'POST', payload);
    closeModal('add-device-modal');
    document.getElementById('add-device-form').reset();
    loadDevices();
}

async function deleteDevice(id) {
    if(confirm('Are you sure you want to delete this device?')) {
        await apiCall(`/devices/${id}`, 'DELETE');
        loadDevices();
    }
}

// Execution and Backups
async function loadDevicesForExec() {
    const devices = await apiCall('/devices');
    const select = document.getElementById('exec-devices');
    select.innerHTML = '';
    devices.forEach(d => {
        select.innerHTML += `<option value="${d.id}">${d.name} (${d.ip_address})</option>`;
    });
}

function getSelectedDeviceIds() {
    const opts = document.getElementById('exec-devices').selectedOptions;
    return Array.from(opts).map(o => parseInt(o.value));
}

async function executeCommand() {
    const ids = getSelectedDeviceIds();
    const cmd = document.getElementById('exec-command').value;
    if(!ids.length || !cmd) return alert('Select devices and enter a command.');
    
    await apiCall('/execute', 'POST', { device_ids: ids, command: cmd });
    const status = document.getElementById('exec-status');
    status.style.display = 'block';
    setTimeout(() => status.style.display = 'none', 3000);
}

async function triggerBackup() {
    const ids = getSelectedDeviceIds();
    if(!ids.length) return alert('Select devices to backup.');
    
    await apiCall('/backup', 'POST', { device_ids: ids, command: "" });
    const status = document.getElementById('exec-status');
    status.innerText = "Backup dispatched successfully.";
    status.style.display = 'block';
    setTimeout(() => {
        status.style.display = 'none';
        status.innerText = "Task dispatched successfully.";
    }, 3000);
}

// Logs and Backups View
async function loadLogs() {
    const logs = await apiCall('/logs?limit=15');
    const tbodyFull = document.getElementById('logs-body');
    const tbodyDash = document.getElementById('dash-logs-body');
    
    const rows = logs.map(l => {
        const time = new Date(l.timestamp).toLocaleString();
        const statClass = l.status === 'SUCCESS' ? 'success' : 'failed';
        return `
            <tr>
                <td style="color:var(--text-muted); font-size:0.875rem">${time}</td>
                <td>Dev #${l.device_id}</td>
                <td>${l.task_name}</td>
                <td><span class="status ${statClass}">${l.status}</span></td>
                <td><div style="max-width:200px; max-height:40px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${l.output}">${l.output}</div></td>
            </tr>
        `;
    }).join('');
    
    if(tbodyFull) tbodyFull.innerHTML = rows;
    
    if(tbodyDash) {
        const dashRows = logs.slice(0, 5).map(l => {
            const time = new Date(l.timestamp).toLocaleString();
            const statClass = l.status === 'SUCCESS' ? 'success' : 'failed';
            return `<tr><td>${time}</td><td>#${l.device_id}</td><td>${l.task_name}</td><td><span class="status ${statClass}">${l.status}</span></td></tr>`;
        }).join('');
        tbodyDash.innerHTML = dashRows;
    }
}

async function loadBackups() {
    const backups = await apiCall('/backups');
    document.getElementById('stat-backups').innerText = backups.length;
    
    const tbody = document.getElementById('backups-body');
    tbody.innerHTML = '';
    backups.forEach(b => {
        const time = new Date(b.timestamp).toLocaleString();
        tbody.innerHTML += `
            <tr>
                <td>${time}</td>
                <td>Device #${b.device_id}</td>
                <td>v${b.version}</td>
                <td>
                    <button class="btn-secondary" style="padding:6px 12px; font-size:0.75rem;" onclick="viewConfig('${encodeURIComponent(b.file_path)}')">${i18n[currentLang].btn_view_content}</button>
                </td>
            </tr>
        `;
    });
}

async function viewConfig(path) {
    const res = await apiCall(`/backups/content?file_path=${path}`);
    const container = document.getElementById('diff-container');
    container.textContent = res.content || "Could not load content.";
    document.getElementById('diff-panel').style.display = 'block';
}

async function compareVersions() {
    const v1 = document.getElementById('diff-v1').value;
    const v2 = document.getElementById('diff-v2').value;
    const ids = getSelectedDeviceIds ? [] : []; // We need a device context. For simplicity, grab first device or prompt.
    // In our UI, backups are shown for all devices. Let's ask user for the device ID for diff
    const deviceId = prompt("Enter Device ID for diff computation:", "1");
    if (!v1 || !v2 || !deviceId) return alert("Please provide V1, V2 and Device ID");
    
    const res = await apiCall(`/backups/diff?device_id=${deviceId}&v1=${v1}&v2=${v2}`);
    const container = document.getElementById('diff-container');
    if(res.diff) {
        let fmt = res.diff.replace(/^-/gm, '<span class="diff-remove">-').replace(/^\+/gm, '<span class="diff-add">+');
        // Fix tags
        fmt = fmt.replace(/(<span[^>]+>.)/g, "$1</span>"); 
        // Quick & dirty logic just for visual. Let's just dump it raw since we handle css classes differently or just rely on raw.
        container.innerHTML = fmt; 
    } else {
        container.textContent = "No differences found or versions missing.";
    }
    document.getElementById('diff-panel').style.display = 'block';
}

async function scheduleTask(e) {
    e.preventDefault();
    const ids = getSelectedDeviceIds();
    if(!ids.length) return alert('Select devices from the list above before scheduling.');
    
    alert(`Task scheduled for ${ids.length} devices! (Simulated response)`);
    closeModal('schedule-modal');
}

function closeDiff() {
    document.getElementById('diff-panel').style.display = 'none';
}

function exportLogsCSV() {
    const table = document.querySelector("#logs table");
    let csvContent = "";
    for (const row of table.rows) {
        let rowData = [];
        for (const cell of row.cells) {
            rowData.push('"' + cell.innerText.replace(/"/g, '""') + '"');
        }
        csvContent += rowData.join(",") + "\\n";
    }
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "system_logs.csv";
    link.click();
}

// Init
window.onload = () => {
    changeLanguage(document.getElementById('lang-switch').value || 'en');
    loadDevices();
    loadLogs();
    loadBackups();
};
