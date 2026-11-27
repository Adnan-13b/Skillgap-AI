// static/app.js - SkillGap AI Page 1 Controller
document.addEventListener('DOMContentLoaded', () => {
  // State
  let availableRoles = [];
  let selectedRoleIds = [];
  let currentFile = null;

  // DOM Elements
  const rolesGrid = document.getElementById('rolesGrid');
  const roleCountLabel = document.getElementById('roleCountLabel');
  const fileInput = document.getElementById('fileInput');
  const dropzone = document.getElementById('dropzone');
  const fileBanner = document.getElementById('fileBanner');
  const fileNameEl = document.getElementById('fileName');
  const fileSizeEl = document.getElementById('fileSize');
  const removeFileBtn = document.getElementById('removeFileBtn');
  const analyzeBtn = document.getElementById('analyzeBtn');
  const errorBanner = document.getElementById('errorBanner');
  const errorMessage = document.getElementById('errorMessage');
  const sampleBtns = document.querySelectorAll('.sample-btn');

  // Helper text under analyze button
  let analyzeHint = document.getElementById('analyzeHint');
  if (!analyzeHint) {
    analyzeHint = document.createElement('p');
    analyzeHint.id = 'analyzeHint';
    analyzeHint.className = 'text-12 text-muted';
    analyzeHint.style.marginTop = '8px';
    analyzeHint.style.textAlign = 'center';
    analyzeBtn.parentNode.appendChild(analyzeHint);
  }

  // Preloaded sample resumes with recommended target roles
  const SAMPLE_RESUMES = {
    swe: {
      name: "Alex_Taylor_SWE_Resume.pdf",
      defaultRoles: ["software_engineer", "backend_developer"],
      text: `Alex Taylor - Software Engineering Candidate\nEmail: alex.dev@example.com | Phone: (555) 019-2834\nEducation: B.S. in Computer Science, State University\n\nTechnical Skills: Python, TypeScript, React, Node.js, SQLite, Git, Docker\n\nExperience:\n- Developed robust RESTful API endpoints using FastAPI and PostgreSQL for a customer onboarding web service.\n- Architected relational database schemas and optimized complex SQL queries with indexing, improving response times by 30%.\n- Integrated automated unit testing using PyTest, achieving 85% code coverage across core business logic.\n- Managed collaborative version control using Git, actively participating in peer pull request code reviews.\n- Containerized full-stack web applications using Docker and Dockerfile for local development consistency.\n- Practiced data structures and algorithms including trees, graphs, and dynamic programming.`
    },
    ds: {
      name: "Jordan_Lee_DataScientist_Resume.pdf",
      defaultRoles: ["data_scientist", "ml_engineer"],
      text: `Jordan Lee - Data Science & ML Graduate\nEmail: jordan.ml@example.com | Phone: (555) 019-5829\nEducation: M.S. in Data Science, Tech Institute\n\nTechnical Skills: Python, SQL, Pandas, NumPy, Scikit-Learn, PyTorch, Matplotlib, Seaborn\n\nProjects & Experience:\n- Developed predictive classification models using Scikit-Learn (Random Forest and XGBoost) on clinical datasets.\n- Executed exploratory data analysis (EDA) and data wrangling using Pandas and NumPy, cleaning missing values and outliers.\n- Formulated statistical hypothesis testing (t-tests and ANOVA) to evaluate model performance metrics and p-values.\n- Implemented custom deep learning neural network architectures in PyTorch for image classification, tracking F1-score.\n- Formatted complex multi-table SQL queries with aggregate window functions to extract 100k+ historical patient records.\n- Created interactive visualization charts using Matplotlib and Seaborn for executive presentations.`
    },
    devops: {
      name: "Morgan_Smith_DevOps_Resume.pdf",
      defaultRoles: ["devops_engineer", "backend_developer"],
      text: `Morgan Smith - Cloud & DevOps Engineer\nEmail: morgan.ops@example.com | Phone: (555) 019-7811\nEducation: B.S. in Information Technology\n\nTechnical Skills: Linux, Bash, Docker, Kubernetes, CI/CD, GitHub Actions, AWS, Terraform\n\nExperience:\n- Containerized microservice applications using Docker and orchestrated multi-container deployments.\n- Built automated CI/CD deployment pipelines using GitHub Actions, automating linting, testing, and container registry publishing.\n- Managed Linux server environments, automating system administration tasks using Bash shell scripting and systemd services.\n- Provisioned scalable cloud infrastructure on AWS utilizing EC2, S3, VPC, and IAM role security policies.\n- Configured Prometheus and Grafana monitoring dashboards for real-time cluster metrics collection and alerting.`
    },
    scanned: {
      name: "Scanned_Image_Resume.pdf",
      defaultRoles: ["software_engineer", "backend_developer"],
      text: "1234" // Minimal text to trigger health check scanned-PDF rejection
    }
  };

  function updateAnalyzeButtonState() {
    const hasFile = currentFile !== null;
    const hasRoles = selectedRoleIds.length >= 2 && selectedRoleIds.length <= 3;
    analyzeBtn.disabled = !(hasFile && hasRoles);

    if (!hasFile && selectedRoleIds.length < 2) {
      analyzeHint.textContent = 'Upload a resume (or pick a sample) and choose 2–3 roles.';
      analyzeHint.style.color = 'var(--text-muted)';
    } else if (!hasFile) {
      analyzeHint.textContent = 'Upload a resume or select a sample above.';
      analyzeHint.style.color = 'var(--text-muted)';
    } else if (selectedRoleIds.length < 2) {
      analyzeHint.textContent = `Select at least 2 roles (${selectedRoleIds.length} currently selected).`;
      analyzeHint.style.color = 'var(--badge-partial-text)';
    } else {
      analyzeHint.textContent = 'Ready to analyse.';
      analyzeHint.style.color = 'var(--accent)';
      analyzeHint.style.fontWeight = '500';
    }
  }

  function showError(msg) {
    errorMessage.textContent = msg;
    errorBanner.style.display = 'block';
  }

  function hideError() {
    errorBanner.style.display = 'none';
  }

  const DEFAULT_ROLES = [
    {
      id: "software_engineer",
      title: "Software Engineer",
      skills: [{ name: "Data Structures & Algorithms" }, { name: "System Design & Architecture" }, { name: "REST API & Web Services" }]
    },
    {
      id: "data_scientist",
      title: "Data Scientist",
      skills: [{ name: "Exploratory Data Analysis" }, { name: "Machine Learning (Scikit-Learn/XGBoost)" }, { name: "Statistical Inference & Hypothesis Testing" }]
    },
    {
      id: "ml_engineer",
      title: "Machine Learning Engineer",
      skills: [{ name: "Deep Learning (PyTorch / TensorFlow)" }, { name: "Model Deployment & Serving" }, { name: "MLOps & Feature Stores" }]
    },
    {
      id: "backend_developer",
      title: "Backend Systems Engineer",
      skills: [{ name: "High-Throughput APIs & Microservices" }, { name: "Database Systems & SQL" }, { name: "Containerization (Docker)" }]
    },
    {
      id: "devops_engineer",
      title: "Cloud & DevOps Engineer",
      skills: [{ name: "CI/CD Pipeline Automation" }, { name: "Containerization & Orchestration" }, { name: "Cloud Infrastructure (AWS/GCP/Azure)" }]
    },
    {
      id: "data_engineer",
      title: "Data Engineer",
      skills: [{ name: "Distributed Data Processing (Spark)" }, { name: "ETL & Pipeline Orchestration" }, { name: "Data Warehousing & SQL" }]
    }
  ];

  // Load roles taxonomy from backend (with immediate fallback)
  async function loadRoles() {
    try {
      const res = await fetch('/api/roles');
      if (res.ok) {
        const data = await res.json();
        availableRoles = (data.roles && data.roles.length > 0) ? data.roles : DEFAULT_ROLES;
      } else {
        availableRoles = DEFAULT_ROLES;
      }
    } catch (e) {
      availableRoles = DEFAULT_ROLES;
    }
    renderRoles();
  }

  function renderRoles() {
    rolesGrid.innerHTML = '';
    availableRoles.forEach(role => {
      const card = document.createElement('div');
      card.className = 'role-card' + (selectedRoleIds.includes(role.id) ? ' selected' : '');
      card.tabIndex = 0;
      card.setAttribute('role', 'checkbox');
      card.setAttribute('aria-checked', selectedRoleIds.includes(role.id));

      const keySkills = role.skills ? role.skills.slice(0, 3).map(s => s.name).join(', ') : '';

      card.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px;">
          <p style="font-weight: 600; font-size: 13px; color: var(--text); padding-right: 6px;">${role.title}</p>
          <div class="role-card-check">✓</div>
        </div>
        <p class="text-12 text-muted" style="line-height: 1.4;">${keySkills}...</p>
      `;

      card.addEventListener('click', () => toggleRole(role.id));
      card.addEventListener('keydown', (e) => {
        if (e.key === ' ' || e.key === 'Enter') {
          e.preventDefault();
          toggleRole(role.id);
        }
      });

      rolesGrid.appendChild(card);
    });
  }

  function toggleRole(roleId) {
    hideError();
    if (selectedRoleIds.includes(roleId)) {
      selectedRoleIds = selectedRoleIds.filter(id => id !== roleId);
    } else {
      if (selectedRoleIds.length >= 3) {
        showError('You can select a maximum of 3 roles for comparison.');
        return;
      }
      selectedRoleIds.push(roleId);
    }
    roleCountLabel.textContent = `${selectedRoleIds.length} of 3 selected (choose 2–3)`;
    renderRoles();
    updateAnalyzeButtonState();
  }

  // File Upload Handlers
  dropzone.addEventListener('click', () => fileInput.click());
  dropzone.addEventListener('keydown', (e) => {
    if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault();
      fileInput.click();
    }
  });

  dropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropzone.classList.add('dragover');
  });

  dropzone.addEventListener('dragleave', () => {
    dropzone.classList.remove('dragover');
  });

  dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelected(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener('change', (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelected(e.target.files[0]);
    }
  });

  function handleFileSelected(file) {
    hideError();
    const ext = file.name.split('.').pop().toLowerCase();
    if (!['pdf', 'docx'].includes(ext)) {
      showError('Please upload a PDF or DOCX file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      showError('File size exceeds the 5.0 MB limit.');
      return;
    }

    currentFile = file;
    fileNameEl.textContent = file.name;
    fileSizeEl.textContent = `${(file.size / 1024).toFixed(1)} KB`;
    fileBanner.style.display = 'flex';
    updateAnalyzeButtonState();
  }

  removeFileBtn.addEventListener('click', () => {
    currentFile = null;
    fileInput.value = '';
    fileBanner.style.display = 'none';
    sampleBtns.forEach(b => b.classList.remove('selected-sample'));
    hideError();
    updateAnalyzeButtonState();
  });

  // Preloaded sample buttons
  sampleBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const sampleKey = btn.getAttribute('data-sample');
      const sample = SAMPLE_RESUMES[sampleKey];
      if (!sample) return;

      sampleBtns.forEach(b => b.classList.remove('selected-sample'));
      btn.classList.add('selected-sample');

      // Pre-select appropriate default roles if fewer than 2 roles currently selected
      if (selectedRoleIds.length < 2 && sample.defaultRoles) {
        selectedRoleIds = [...sample.defaultRoles];
        roleCountLabel.textContent = `${selectedRoleIds.length} of 3 selected (choose 2–3)`;
        renderRoles();
      }

      const blob = new Blob([sample.text], { type: 'application/pdf' });
      const file = new File([blob], sample.name, { type: 'application/pdf' });
      handleFileSelected(file);
    });
  });

  // Analyse Resume Action
  analyzeBtn.addEventListener('click', async () => {
    if (!currentFile || selectedRoleIds.length < 2 || selectedRoleIds.length > 3) {
      return;
    }

    hideError();
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = 'Analysing resume...';

    // Get selected hours per week
    const hoursRadio = document.querySelector('input[name="hours_per_week"]:checked');
    const hoursVal = hoursRadio ? parseInt(hoursRadio.value, 10) : 5;

    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('roles', JSON.stringify(selectedRoleIds));
    formData.append('hours_per_week', hoursVal.toString());

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        body: formData
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || 'Analysis request failed.');
      }

      // Save analysis results to localStorage and redirect to /report
      localStorage.setItem('skillgap_analysis', JSON.stringify(result));
      window.location.href = '/report';

    } catch (err) {
      showError(err.message || 'Analysis failed. Please check the uploaded file and try again.');
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = 'Analyse resume';
      updateAnalyzeButtonState();
    }
  });

  // Init
  loadRoles();
  updateAnalyzeButtonState();
});
