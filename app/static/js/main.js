// CSRF Token setup for AJAX
const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');

// Fetch and render students with highlighting and popovers
async function fetchStudents() {
    const query = document.getElementById('search-input').value;
    const course = document.getElementById('course-filter').value;
    
    // Show skeleton loaders
    const tbody = document.getElementById('students-tbody');
    if (tbody) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5">
                    <div class="skeleton skeleton-text" style="height: 40px; margin-bottom: 10px;"></div>
                    <div class="skeleton skeleton-text" style="height: 40px; margin-bottom: 10px;"></div>
                    <div class="skeleton skeleton-text" style="height: 40px;"></div>
                </td>
            </tr>
        `;
    }
    
    try {
        const url = `${EduTrack.endpoints.getStudents}?q=${encodeURIComponent(query)}&course=${encodeURIComponent(course)}`;
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.success && tbody) {
            renderStudentsTable(data.data, query);
            document.getElementById('dynamic-total').innerText = data.data.length;
        } else {
            console.error(data.message);
        }
    } catch(err) {
        console.error("Fetch error:", err);
    }
}

function highlightText(text, term) {
    if(!term || !text) return text || '';
    const regex = new RegExp(`(${term})`, 'gi');
    return text.toString().replace(regex, `<mark class="bg-warning p-0">$1</mark>`);
}

function renderStudentsTable(students, term) {
    const tbody = document.getElementById('students-tbody');
    tbody.innerHTML = '';
    
    if(students.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" class="text-center py-5 text-muted"><i class="fas fa-search fa-3x mb-3"></i><br>No matching records found.</td></tr>`;
        return;
    }
    
    students.forEach(student => {
        const tr = document.createElement('tr');
        tr.style.transition = "background-color 0.2s ease";
        
        // Predictive Analytics - Risk Assessment
        let riskHtml = '';
        if(student.marks < 40 || student.attendance_pct < 75) {
            riskHtml = `<span class="badge bg-danger ms-2"><i class="fas fa-exclamation-triangle"></i> At Risk</span>`;
        } else if (student.marks > 85) {
            riskHtml = `<span class="badge bg-success ms-2"><i class="fas fa-star"></i> Top Performer</span>`;
        }

        // Popover content (Quick Hover Preview)
        const popoverContent = `
            <strong>Course:</strong> ${student.course}<br>
            <strong>Marks:</strong> <span class="text-${student.marks < 40 ? 'danger' : 'success'}">${student.marks}%</span><br>
            <strong>Attendance:</strong> <span class="text-${student.attendance_pct < 75 ? 'danger' : 'success'}">${student.attendance_pct}%</span>
        `;
        
        tr.innerHTML = `
            <td class="fw-bold text-secondary">#${student.id}</td>
            <td>
                <div class="fw-bold text-primary" data-bs-toggle="popover" data-bs-trigger="hover focus" data-bs-html="true" title="Student Quick Preview" data-bs-content='${popoverContent}' style="cursor: help;">
                    ${highlightText(student.name, term)} ${riskHtml}
                </div>
                <div class="small text-muted"><i class="fas fa-id-badge me-1"></i>${highlightText(student.roll_no, term)}</div>
                <div class="small text-muted"><i class="fas fa-envelope me-1"></i>${highlightText(student.email, term)}</div>
            </td>
            <td><span class="badge bg-secondary">${student.course}</span></td>
            <td>
                <div class="d-flex align-items-center gap-2">
                    <div class="progress flex-grow-1" style="height: 6px;">
                        <div class="progress-bar ${student.attendance_pct < 75 ? 'bg-danger' : 'bg-success'}" style="width: ${student.attendance_pct}%"></div>
                    </div>
                    <span class="small fw-bold">${student.attendance_pct}%</span>
                </div>
            </td>
            <td>
                <a href="/admin/student/${student.id}" class="btn btn-sm btn-outline-primary rounded-pill"><i class="fas fa-eye"></i> View</a>
                <button onclick="deleteStudent(${student.id})" class="btn btn-sm btn-outline-danger rounded-pill"><i class="fas fa-trash"></i></button>
            </td>
        `;
        tbody.appendChild(tr);
    });
    
    // Re-initialize Bootstrap Popovers
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    [...popoverTriggerList].map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));
}

async function deleteStudent(id) {
    if(confirm("Are you sure you want to delete this student record?")) {
        const res = await fetch(`${EduTrack.endpoints.deleteStudent}${id}`, { 
            method: 'DELETE',
            headers: {
                'X-CSRFToken': EduTrack.csrfToken
            }
        });
        if(res.ok) {
            if (typeof showToast !== 'undefined') showToast("Student deleted successfully", "success");
            fetchStudents();
        }
    }
}

// Setup Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    // Read URL params (from dashboard click)
    const urlParams = new URLSearchParams(window.location.search);
    if(urlParams.has('course')) document.getElementById('course-filter').value = urlParams.get('course');
    if(urlParams.has('q')) document.getElementById('search-input').value = urlParams.get('q');
    
    document.getElementById('search-input').addEventListener('input', fetchStudents);
    document.getElementById('course-filter').addEventListener('change', fetchStudents);
    
    fetchStudents();
});
