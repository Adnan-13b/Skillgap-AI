// static/report.js - SkillGap AI Page 2 Controller
document.addEventListener('DOMContentLoaded', () => {
  // 1. Check for analysis data (fallback to rich demo analysis if empty)
  const rawData = localStorage.getItem('skillgap_analysis');
  let data;
  if (!rawData) {
    data = {
      filename: "Alex_Taylor_SWE_Resume.pdf",
      selected_roles: ["software_engineer", "backend_developer"],
      verdict: "Strong foundation in REST APIs and SQL databases. Prioritize Docker containerization and System Design to unlock both target engineering roles.",
      timeline_estimate: "About 3 weeks to cover your top 2 gaps at 10 hrs/week (Estimate)",
      hours_per_week: 10,
      role_scores: {
        software_engineer: {
          role_id: "software_engineer",
          title: "Software Engineer",
          icon: "💻",
          match_percentage: 75,
          matched_weight: 75,
          total_possible_weight: 100,
          coverage_fraction: "5 of 6 skills",
          skills_summary: { strong_count: 3, partial_count: 2, missing_count: 1 }
        },
        backend_developer: {
          role_id: "backend_developer",
          title: "Backend Systems Engineer",
          icon: "⚙️",
          match_percentage: 68,
          matched_weight: 68,
          total_possible_weight: 100,
          coverage_fraction: "4 of 6 skills",
          skills_summary: { strong_count: 3, partial_count: 1, missing_count: 2 }
        }
      },
      ranked_gaps: [
        {
          skill_name: "Containerization (Docker)",
          category: "DevOps & Infrastructure",
          role_count: 2,
          roles_needing: ["Software Engineer", "Backend Systems Engineer"],
          is_linchpin: true,
          linchpin_badge: "⭐ Linchpin Skill (Unlocks 2 Roles)",
          effort_hours: 8,
          priority_score: 96,
          resources: [
            { title: "Docker Get Started Official Guide", url: "https://docs.docker.com/get-started/", type: "Doc" },
            { title: "Play with Docker Hands-on Labs", url: "https://labs.play-with-docker.com/", type: "Lab" }
          ],
          mini_project: "Containerize a multi-service FastAPI app with Redis caching and Docker Compose."
        },
        {
          skill_name: "System Design & Scalable Architecture",
          category: "Architecture & Systems",
          role_count: 2,
          roles_needing: ["Software Engineer", "Backend Systems Engineer"],
          is_linchpin: true,
          linchpin_badge: "⭐ Linchpin Skill (Unlocks 2 Roles)",
          effort_hours: 12,
          priority_score: 90,
          resources: [
            { title: "System Design Primer by Donne Martin", url: "https://github.com/donnemartin/system-design-primer", type: "Guide" }
          ],
          mini_project: "Draft architecture diagram & load-balancer design for a 10k RPS URL shortener."
        }
      ],
      skill_evaluations: {
        "REST API & Web Services": { rating: "Strong", score_factor: 1.0, quote: "Developed robust RESTful API endpoints using FastAPI", grounded: true, is_inferred: false },
        "Database Systems & SQL": { rating: "Strong", score_factor: 1.0, quote: "Architected relational database schemas and optimized complex SQL queries", grounded: true, is_inferred: false },
        "Containerization (Docker)": { rating: "Partial", score_factor: 0.5, quote: "Containerized full-stack web applications using Docker", grounded: true, is_inferred: false },
        "System Design & Scalable Architecture": { rating: "Missing", score_factor: 0.0, quote: null, grounded: false, is_inferred: false }
      }
    };
  } else {
    try {
      data = JSON.parse(rawData);
    } catch (e) {
      window.location.href = '/';
      return;
    }
  }

  const roleScores = data.role_scores || {};
  const rankedGaps = data.ranked_gaps || [];
  const rolesList = Object.values(roleScores);

  // DOM Elements
  const verdictText = document.getElementById('verdictText');
  const reportSubheader = document.getElementById('reportSubheader');
  const downloadPdfBtn = document.getElementById('downloadPdfBtn');
  const horizontalBarsContainer = document.getElementById('horizontalBarsContainer');
  const roleCardsGrid = document.getElementById('roleCardsGrid');
  const evidenceRolePills = document.getElementById('evidenceRolePills');
  const evidenceTableBody = document.getElementById('evidenceTableBody');
  const roadmapProgressCounter = document.getElementById('roadmapProgressCounter');
  const timelineEstimateBox = document.getElementById('timelineEstimateBox');
  const roadmapList = document.getElementById('roadmapList');

  // Tabs
  const tabOverviewBtn = document.getElementById('tabOverviewBtn');
  const tabEvidenceBtn = document.getElementById('tabEvidenceBtn');
  const tabRoadmapBtn = document.getElementById('tabRoadmapBtn');
  const tabOverview = document.getElementById('tabOverview');
  const tabEvidence = document.getElementById('tabEvidence');
  const tabRoadmap = document.getElementById('tabRoadmap');

  // Drawer
  const drawerOverlay = document.getElementById('drawerOverlay');
  const drawerCloseBtn = document.getElementById('drawerCloseBtn');
  const drawerSkillName = document.getElementById('drawerSkillName');
  const drawerContent = document.getElementById('drawerContent');

  // State
  let activeRoleTabId = rolesList.length > 0 ? rolesList[0].role_id : null;
  const analysisKey = `sg_done_${(data.filename || 'default').replace(/[^a-zA-Z0-9]/g, '_')}`;

  // Read saved completed roadmap items from localStorage
  function getCompletedSkills() {
    try {
      const saved = localStorage.getItem(analysisKey);
      return saved ? JSON.parse(saved) : [];
    } catch (e) {
      return [];
    }
  }

  function setSkillCompleted(skillName, isDone) {
    let completed = getCompletedSkills();
    if (isDone) {
      if (!completed.includes(skillName)) completed.push(skillName);
    } else {
      completed = completed.filter(s => s !== skillName);
    }
    localStorage.setItem(analysisKey, JSON.stringify(completed));
    updateProgressCounter();
  }

  function updateProgressCounter() {
    const completed = getCompletedSkills();
    const totalGaps = rankedGaps.length;
    roadmapProgressCounter.textContent = `${completed.length} of ${totalGaps} done`;
  }

  // 2. Verdict Banner (Part 2 Feature 1)
  verdictText.textContent = data.verdict || "Analysis completed across selected target roles.";

  // Subheader
  const roleCount = rolesList.length;
  const filename = data.filename || "Resume";
  reportSubheader.textContent = `${filename} · Evaluated across ${roleCount} roles in ${data.elapsed_seconds || 0.3}s`;

  // 3. Tab Navigation
  function switchTab(activeTab) {
    [tabOverviewBtn, tabEvidenceBtn, tabRoadmapBtn].forEach(btn => {
      btn.classList.remove('active');
      btn.setAttribute('aria-selected', 'false');
    });
    [tabOverview, tabEvidence, tabRoadmap].forEach(sec => sec.style.display = 'none');

    if (activeTab === 'overview') {
      tabOverviewBtn.classList.add('active');
      tabOverviewBtn.setAttribute('aria-selected', 'true');
      tabOverview.style.display = 'block';
    } else if (activeTab === 'evidence') {
      tabEvidenceBtn.classList.add('active');
      tabEvidenceBtn.setAttribute('aria-selected', 'true');
      tabEvidence.style.display = 'block';
    } else if (activeTab === 'roadmap') {
      tabRoadmapBtn.classList.add('active');
      tabRoadmapBtn.setAttribute('aria-selected', 'true');
      tabRoadmap.style.display = 'block';
    }
  }

  tabOverviewBtn.addEventListener('click', () => switchTab('overview'));
  tabEvidenceBtn.addEventListener('click', () => switchTab('evidence'));
  tabRoadmapBtn.addEventListener('click', () => switchTab('roadmap'));

  // 4. Render Overview: Horizontal Match Bars & Best Fit Highlight (Part 4)
  function renderOverview() {
    horizontalBarsContainer.innerHTML = '';
    roleCardsGrid.innerHTML = '';

    // Find highest match score
    const highestScore = Math.max(...rolesList.map(r => r.match_percentage), 0);

    rolesList.forEach(role => {
      const isBestFit = role.match_percentage === highestScore && highestScore > 0;

      // Horizontal Bar Row
      const row = document.createElement('div');
      row.style.display = 'flex';
      row.style.flexDirection = 'column';
      row.style.gap = '6px';

      row.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: baseline;">
          <div style="display: flex; align-items: center; gap: 8px;">
            <span style="font-weight: 600; font-size: 14px;">${role.title}</span>
            ${isBestFit ? '<span style="font-size: 11px; font-weight: 600; text-transform: uppercase; background-color: var(--text); color: #FFF; padding: 1px 6px; border-radius: 3px;">Best fit</span>' : ''}
          </div>
          <span style="font-weight: 600; font-size: 14px; font-family: 'JetBrains Mono', monospace;">${role.match_percentage}%</span>
        </div>
        <div class="match-bar-track">
          <div class="match-bar-fill" style="width: ${role.match_percentage}%;"></div>
        </div>
      `;
      horizontalBarsContainer.appendChild(row);

      // Role Card Below
      const card = document.createElement('div');
      card.className = 'card-sm' + (isBestFit ? ' best-fit-card' : '');
      if (isBestFit) {
        const badge = document.createElement('span');
        badge.className = 'best-fit-badge';
        badge.textContent = 'Best fit';
        card.appendChild(badge);
      }

      card.innerHTML += `
        <h4 style="font-size: 15px; font-weight: 600; margin-bottom: 6px;">${role.title}</h4>
        <p class="text-12 text-muted" style="margin-bottom: 12px; line-height: 1.4;">${role.description}</p>
        <div style="display: flex; justify-content: space-between; font-size: 13px; padding-top: 10px; border-top: 1px solid var(--border);">
          <span class="text-muted">Earned weight</span>
          <span style="font-weight: 600;">${role.earned_weight} / ${role.total_weight} pts</span>
        </div>
      `;
      roleCardsGrid.appendChild(card);
    });
  }

  // 5. Render Evidence Tab: Per-Skill Inspector & Resume Tips
  function renderEvidence() {
    evidenceRolePills.innerHTML = '';

    rolesList.forEach(role => {
      const pill = document.createElement('button');
      pill.type = 'button';
      pill.className = 'btn btn-sm ' + (role.role_id === activeRoleTabId ? 'btn-primary' : 'btn-secondary');
      pill.textContent = role.title.split('(')[0].trim();
      pill.addEventListener('click', () => {
        activeRoleTabId = role.role_id;
        renderEvidence();
      });
      evidenceRolePills.appendChild(pill);
    });

    const activeRole = rolesList.find(r => r.role_id === activeRoleTabId) || rolesList[0];
    if (!activeRole) return;

    evidenceTableBody.innerHTML = '';
    activeRole.breakdown.forEach(item => {
      const tr = document.createElement('tr');
      tr.style.cursor = 'pointer';

      let statusClass = 'status-missing';
      if (item.rating === 'Strong') statusClass = 'status-strong';
      else if (item.rating === 'Partial') statusClass = 'status-partial';

      const quoteText = item.quote ? item.quote : 'No direct project evidence found.';
      const quoteDisplay = item.is_inferred ? `[Inferred from ${item.inferred_from || 'framework'}] ${quoteText}` : quoteText;

      let tipHtml = '';
      if (item.resume_tip) {
        tipHtml = `
          <div style="margin-top: 6px; padding: 6px 10px; background-color: var(--badge-partial-bg); border-left: 3px solid var(--badge-partial-text); font-size: 12px; color: var(--badge-partial-text); border-radius: 0 4px 4px 0;">
            <strong style="font-weight: 600;">Resume Tip:</strong> ${item.resume_tip}
          </div>
        `;
      }

      tr.innerHTML = `
        <td>
          <div style="font-weight: 600; color: var(--text);">${item.skill}</div>
          <div class="text-12 text-muted">${item.category}</div>
        </td>
        <td style="text-align: center; font-family: 'JetBrains Mono', monospace; font-size: 12px;">
          ${item.weight} pts
        </td>
        <td style="text-align: center;">
          <span class="status-badge ${statusClass}">${item.rating}</span>
        </td>
        <td>
          <div class="font-mono text-12 text-muted" style="line-height: 1.4; word-break: break-word;">
            ${escapeHtml(quoteDisplay)}
          </div>
          ${tipHtml}
        </td>
      `;

      tr.addEventListener('click', () => openDrawer(item));
      evidenceTableBody.appendChild(tr);
    });
  }

  // 6. Render Roadmap Tab: Ranked Gaps, Progress Tracking, Timeline Estimate
  function renderRoadmap() {
    timelineEstimateBox.textContent = data.timeline_estimate || "";
    roadmapList.innerHTML = '';

    const completed = getCompletedSkills();
    updateProgressCounter();

    if (rankedGaps.length === 0) {
      roadmapList.innerHTML = `
        <div class="card text-center text-muted" style="padding: 32px;">
          No skill gaps identified across your selected roles.
        </div>
      `;
      return;
    }

    rankedGaps.forEach((gap, index) => {
      const isDone = completed.includes(gap.skill);
      const row = document.createElement('div');
      row.className = 'card' + (isDone ? ' completed-row' : '');
      row.style.padding = '16px 20px';

      let statusBadgeClass = gap.current_rating === 'Missing' ? 'status-missing' : 'status-partial';

      // Linchpin text (Part 4: small plain text with green dot)
      let linchpinHtml = '';
      if (gap.is_linchpin) {
        linchpinHtml = `
          <span class="linchpin-tag">
            <span class="linchpin-dot"></span>
            Linchpin · unlocks ${gap.role_count} roles
          </span>
        `;
      } else {
        const roleName = gap.roles_needing && gap.roles_needing[0] ? gap.roles_needing[0].role_title.split('(')[0].trim() : '1 role';
        linchpinHtml = `<span class="text-12 text-muted">${roleName}</span>`;
      }

      // Priority score tooltip (Part 1 Fix 3)
      const priorityCalc = gap.priority_calculation || `${gap.total_weight} pts × ${gap.role_count} roles × ${Math.round(gap.deficiency * 100)}% gap = ${gap.priority_score}`;

      row.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
          <div style="display: flex; align-items: center; gap: 14px; flex: 1; min-width: 260px;">
            <input type="checkbox" class="roadmap-checkbox" data-skill="${escapeHtml(gap.skill)}" ${isDone ? 'checked' : ''} style="width: 18px; height: 18px; cursor: pointer; accent-color: var(--accent);" aria-label="Mark ${escapeHtml(gap.skill)} as done" />
            <div>
              <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <span class="text-12 text-muted" style="font-family: 'JetBrains Mono', monospace;">#${gap.rank || (index + 1)}</span>
                <span class="roadmap-skill-title" style="font-weight: 600; font-size: 14px; ${isDone ? 'text-decoration: line-through; opacity: 0.7;' : ''}">${gap.skill}</span>
                <span class="status-badge ${statusBadgeClass}">${gap.current_rating}</span>
                ${linchpinHtml}
              </div>
              <div class="text-12 text-muted" style="margin-top: 3px;">
                Effort: ${gap.effort_hours || 8} hrs · Category: ${gap.category}
              </div>
            </div>
          </div>

          <div style="display: flex; align-items: center; gap: 16px;">
            <div class="tooltip-wrapper" tabindex="0">
              <span style="font-weight: 600; font-size: 13px; font-family: 'JetBrains Mono', monospace;">${gap.priority_score}</span>
              <span class="tooltip-icon" aria-label="Score calculation info">ⓘ</span>
              <div class="tooltip-box">${escapeHtml(priorityCalc)}</div>
            </div>
            <button type="button" class="btn btn-secondary btn-sm toggle-accordion-btn">
              Details ▼
            </button>
          </div>
        </div>

        <!-- Expandable Details -->
        <div class="accordion-body" style="margin-top: 14px;">
          <div style="display: flex; flex-direction: column; gap: 12px; font-size: 13px;">
            ${gap.resume_tip ? `
              <div style="padding: 10px 14px; background-color: var(--badge-partial-bg); border-left: 3px solid var(--badge-partial-text); color: var(--badge-partial-text); border-radius: 0 4px 4px 0;">
                <strong style="font-weight: 600;">Resume Tip:</strong> ${escapeHtml(gap.resume_tip)}
              </div>
            ` : ''}

            ${gap.learning && gap.learning.mini_project ? `
              <div>
                <strong style="font-weight: 600; display: block; margin-bottom: 2px;">Portfolio Mini-Project:</strong>
                <p style="margin-bottom: 2px;">${escapeHtml(gap.learning.mini_project.title || '')} — ${escapeHtml(gap.learning.mini_project.description || '')}</p>
                <p class="text-12 text-muted"><strong>Proof benefit:</strong> ${escapeHtml(gap.learning.mini_project.proof_benefit || '')}</p>
              </div>
            ` : ''}

            ${gap.learning && gap.learning.resources && gap.learning.resources.length > 0 ? `
              <div>
                <strong style="font-weight: 600; display: block; margin-bottom: 4px;">Curated Learning Resources:</strong>
                <ul style="padding-left: 18px; margin: 0;">
                  ${gap.learning.resources.map(r => `
                    <li style="margin-bottom: 4px;">
                      <a href="${escapeHtml(r.url)}" target="_blank" rel="noopener noreferrer" style="color: var(--accent); text-decoration: underline; font-weight: 500;">
                        ${escapeHtml(r.title)}
                      </a>
                      <span class="text-12 text-muted">(${escapeHtml(r.type || 'Guide')}${r.estimated_hours ? ' · ' + r.estimated_hours + ' hrs' : ''})</span>
                    </li>
                  `).join('')}
                </ul>
              </div>
            ` : ''}
          </div>
        </div>
      `;

      // Checkbox listener
      const checkbox = row.querySelector('.roadmap-checkbox');
      const skillTitleEl = row.querySelector('.roadmap-skill-title');
      checkbox.addEventListener('change', (e) => {
        setSkillCompleted(gap.skill, e.target.checked);
        if (skillTitleEl) {
          skillTitleEl.style.textDecoration = e.target.checked ? 'line-through' : 'none';
          skillTitleEl.style.opacity = e.target.checked ? '0.7' : '1';
        }
        row.classList.toggle('completed-row', e.target.checked);
      });

      // Accordion toggle listener
      const toggleBtn = row.querySelector('.toggle-accordion-btn');
      const body = row.querySelector('.accordion-body');
      toggleBtn.addEventListener('click', () => {
        const isOpen = body.classList.contains('open');
        body.classList.toggle('open');
        toggleBtn.textContent = isOpen ? 'Details ▼' : 'Details ▲';
      });

      roadmapList.appendChild(row);
    });
  }

  // 7. Drawer Functionality
  function openDrawer(item) {
    drawerSkillName.textContent = item.skill;
    drawerContent.innerHTML = `
      <div>
        <span class="text-12 text-muted" style="text-transform: uppercase; font-weight: 600;">Status & Category</span>
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 4px;">
          <span class="status-badge ${item.rating === 'Strong' ? 'status-strong' : (item.rating === 'Partial' ? 'status-partial' : 'status-missing')}">${item.rating}</span>
          <span class="text-13 text-muted">${item.category}</span>
          <span class="text-12 font-mono text-muted">(${item.weight} pts)</span>
        </div>
      </div>

      <div>
        <span class="text-12 text-muted" style="text-transform: uppercase; font-weight: 600;">Grounded Resume Evidence</span>
        <div class="card-sm font-mono text-12" style="margin-top: 4px; background-color: var(--bg); line-height: 1.5; word-break: break-word;">
          ${escapeHtml(item.quote || "No direct project evidence found in resume.")}
        </div>
      </div>

      ${item.resume_tip ? `
        <div style="padding: 10px 14px; background-color: var(--badge-partial-bg); border-left: 3px solid var(--badge-partial-text); color: var(--badge-partial-text); border-radius: 0 4px 4px 0;">
          <strong style="font-weight: 600;">Resume Tip:</strong>
          <p style="margin-top: 2px; font-size: 13px;">${escapeHtml(item.resume_tip)}</p>
        </div>
      ` : ''}

      <div>
        <span class="text-12 text-muted" style="text-transform: uppercase; font-weight: 600;">Analysis Rationale</span>
        <p class="text-13" style="margin-top: 4px;">${escapeHtml(item.rationale || "Evaluated by evidence matcher.")}</p>
      </div>
    `;
    drawerOverlay.style.display = 'flex';
  }

  function closeDrawer() {
    drawerOverlay.style.display = 'none';
  }

  drawerCloseBtn.addEventListener('click', closeDrawer);
  drawerOverlay.addEventListener('click', (e) => {
    if (e.target === drawerOverlay) closeDrawer();
  });

  // 8. Download PDF Button
  downloadPdfBtn.addEventListener('click', async () => {
    downloadPdfBtn.disabled = true;
    downloadPdfBtn.textContent = 'Generating PDF...';

    try {
      const response = await fetch('/api/export-pdf', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ analysis_data: data })
      });

      if (!response.ok) {
        throw new Error('Failed to generate PDF report.');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'SkillGap_AI_Report.pdf';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

    } catch (err) {
      alert(err.message || 'Could not download PDF report.');
    } finally {
      downloadPdfBtn.disabled = false;
      downloadPdfBtn.textContent = 'Download PDF';
    }
  });

  // Utility
  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // Initialize Views
  renderOverview();
  renderEvidence();
  renderRoadmap();
});
