// Generator Logic
const generatorForm = document.getElementById('generator-form');
if (generatorForm) {
    generatorForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = document.getElementById('generate-btn');
        const resultSection = document.getElementById('email-result');
        
        btn.disabled = true;
        btn.innerText = 'Generating with AI...';

        const data = {
            recipient_name: document.getElementById('recipient_name').value,
            recipient_email: document.getElementById('recipient_email').value,
            tone: document.getElementById('tone').value,
            purpose: document.getElementById('purpose').value,
            key_points: document.getElementById('key_points').value
        };

        try {
            const response = await fetch('/generate-email', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            const result = await response.json();

            document.getElementById('res-subject').value = result.subject;
            document.getElementById('res-body').innerHTML = result.body.replace(/\n/g, '<br>');
            
            // Store the pixel tag in a global or data attribute for the copy function
            document.getElementById('email-result').dataset.pixelTag = result.pixel_tag;
            
            resultSection.style.display = 'block';
            resultSection.scrollIntoView({ behavior: 'smooth' });
        } catch (error) {
            alert('Error generating email. Please try again.');
        } finally {
            btn.disabled = false;
            btn.innerText = 'Generate Email';
        }
    });
}

function copyEmail() {
    const el = document.getElementById('res-body');
    const pixelTag = document.getElementById('email-result').dataset.pixelTag || '';
    
    const fullHtml = el.innerHTML + pixelTag;
    
    // Create a temporary contenteditable area to copy HTML properly
    const type = "text/html";
    const blob = new Blob([fullHtml], { type });
    const data = [new ClipboardItem({ [type]: blob })];

    navigator.clipboard.write(data).then(() => {
        alert('Email body (including tracking pixel) copied to clipboard! You can now paste it into Gmail.');
    }, () => {
        // Fallback for browsers that don't support Clipboard API with text/html
        const range = document.createRange();
        range.selectNode(el);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        document.execCommand('copy');
        alert('Email copied to clipboard!');
    });
}

let dashboardData = [];

function openModal(index) {
    const item = dashboardData[index];
    const modal = document.getElementById('details-modal');
    document.getElementById('modal-subject').innerText = item.subject;
    document.getElementById('modal-body-text').innerHTML = item.body.replace(/\n/g, '<br>');
    
    const historyList = document.getElementById('modal-history-list');
    historyList.innerHTML = '';
    
    if (!item.history || item.history.length === 0) {
        historyList.innerHTML = '<li>No opens recorded yet.</li>';
    } else {
        [...item.history].reverse().forEach(time => {
            const li = document.createElement('li');
            li.innerText = `Opened at: ${new Date(time + 'Z').toLocaleString()}`;
            historyList.appendChild(li);
        });
    }
    
    modal.style.display = 'block';
}

function closeModal() {
    document.getElementById('details-modal').style.display = 'none';
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('details-modal');
    if (event.target == modal) {
        closeModal();
    }
}

// Dashboard Logic
async function loadDashboardData() {
    try {
        const response = await fetch('/dashboard-data');
        const data = await response.json();
        
        const tbody = document.getElementById('emails-body');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        dashboardData = data; // Store globally for modal access
        
        const labels = [];
        const openCounts = [];

        data.forEach((item, index) => {
            const formatTime = (isoStr) => {
                if (!isoStr) return 'N/A';
                return new Date(isoStr + 'Z').toLocaleString(); // Assuming server sends UTC
            };

            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${item.subject}</td>
                <td>${item.recipient}</td>
                <td><span style="background: var(--primary); padding: 0.2rem 0.6rem; border-radius: 1rem; font-size: 0.8rem;">${item.total_opens}</span></td>
                <td>${formatTime(item.first_open)}</td>
                <td>${formatTime(item.last_open)}</td>
                <td><button class="btn btn-primary btn-sm" onclick="openModal(${index})">View Details</button></td>
            `;
            tbody.appendChild(tr);
            
            labels.push(item.subject.substring(0, 15) + '...');
            openCounts.push(item.total_opens);
        });

        renderChart(labels, openCounts);
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

let opensChart = null;

function renderChart(labels, data) {
    const ctx = document.getElementById('opensChart');
    if (!ctx) return;

    if (opensChart) {
        opensChart.data.labels = labels;
        opensChart.data.datasets[0].data = data;
        opensChart.update('none'); // Update without animation for smoother polling
        return;
    }

    opensChart = new Chart(ctx.getContext('2d'), {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Total Opens',
                data: data,
                backgroundColor: 'rgba(99, 102, 241, 0.5)',
                borderColor: 'rgba(99, 102, 241, 1)',
                borderWidth: 1,
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}
