/**
 * QA AI Storage — persist QA-Sentinel analysis results in localStorage
 * so they appear alongside regular QA Analysis projects on the /qa page.
 */

// ── Types ────────────────────────────────────────────────────────────

export interface QAAiTestCase {
  id: string; // e.g. "TC-UI-001"
  title: string;
  priority: string; // "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
  description?: string;
  steps?: string;
  expected?: string;
  status?: "pending" | "passed" | "failed" | "blocked" | "skipped";
  actualResult?: string;
  notes?: string;
}

export interface QAAiCategory {
  id: string; // "ui" | "api" | "security" | "e2e" | "performance" | "regression" | "data" | "mobile"
  prefix: string; // "TC-UI" | "TC-API" etc.
  label: string;
  emoji: string;
  color: string; // tailwind gradient class
  count: number;
  cases: QAAiTestCase[];
}

export interface QAAiGap {
  id: number;
  text: string;
}

export interface QAAiStoredProject {
  id: string; // unique UUID
  name: string;
  mode: string; // "spec" | "bug" | "security" | "api" | "custom"
  created_at: string; // ISO date string
  session_id: string;
  categories: QAAiCategory[];
  gaps: QAAiGap[];
  stats: {
    test_cases: number;
    gaps: number;
    word_count: number;
    categories: number;
  };
  rawAnswer: string;
}

// ── Category config ──────────────────────────────────────────────────

const CATEGORY_CONFIG: Record<
  string,
  { label: string; emoji: string; color: string; prefix: string }
> = {
  ui: {
    label: "UI Testing",
    emoji: "🖥️",
    color: "from-blue-500 to-cyan-500",
    prefix: "TC-UI",
  },
  api: {
    label: "API Testing",
    emoji: "🔌",
    color: "from-purple-500 to-violet-500",
    prefix: "TC-API",
  },
  security: {
    label: "Security",
    emoji: "🔒",
    color: "from-red-500 to-rose-600",
    prefix: "TC-SEC",
  },
  performance: {
    label: "Performance",
    emoji: "⚡",
    color: "from-pink-500 to-rose-500",
    prefix: "TC-PERF",
  },
  data: {
    label: "Data Validation",
    emoji: "📊",
    color: "from-teal-500 to-cyan-500",
    prefix: "TC-DATA",
  },
  e2e: {
    label: "End-to-End",
    emoji: "🔄",
    color: "from-emerald-500 to-green-500",
    prefix: "TC-E2E",
  },
  regression: {
    label: "Regression",
    emoji: "🔁",
    color: "from-indigo-500 to-blue-500",
    prefix: "TC-REG",
  },
  mobile: {
    label: "Mobile / Responsive",
    emoji: "📱",
    color: "from-amber-500 to-orange-500",
    prefix: "TC-MOB",
  },
  integration: {
    label: "Integration",
    emoji: "🔗",
    color: "from-violet-500 to-purple-500",
    prefix: "TC-INT",
  },
  workflow: {
    label: "Workflow / Business Logic",
    emoji: "🔀",
    color: "from-indigo-500 to-blue-600",
    prefix: "TC-WF",
  },
  database: {
    label: "Database / Data Integrity",
    emoji: "🗄️",
    color: "from-amber-600 to-orange-500",
    prefix: "TC-DB",
  },
  accessibility: {
    label: "Accessibility",
    emoji: "♿",
    color: "from-green-500 to-emerald-600",
    prefix: "TC-ACC",
  },
};

function headerToId(header: string): string | null {
  const h = header.toLowerCase();
  if (h.includes("ui") || h.includes("frontend") || h.includes("interface"))
    return "ui";
  if (h.includes("api") || h.includes("backend")) return "api";
  if (h.includes("security") || h.includes("sec")) return "security";
  if (h.includes("performance") || h.includes("perf") || h.includes("load"))
    return "performance";
  if (h.includes("database") || h.includes("data integrity")) return "database";
  if (h.includes("data validation") || h.includes("file upload") || h.includes("upload"))
    return "data";
  if (h.includes("end-to-end") || h.includes("e2e") || h.includes("end to end"))
    return "e2e";
  if (h.includes("workflow") || h.includes("business logic") || h.includes("state machine")) return "workflow";
  if (h.includes("accessibility") || h.includes("a11y") || h.includes("wcag")) return "accessibility";
  if (h.includes("integration")) return "integration";
  if (h.includes("regression")) return "regression";
  if (h.includes("mobile") || h.includes("responsive")) return "mobile";
  return null;
}

/** Strip emoji and clean text for display */
function cleanPriority(raw: string): string {
  const cleaned = raw.replace(/[🔴🟠🟡🟢]/g, "").trim();
  if (cleaned.includes("CRITICAL")) return "CRITICAL";
  if (cleaned.includes("HIGH")) return "HIGH";
  if (cleaned.includes("MEDIUM")) return "MEDIUM";
  if (cleaned.includes("LOW")) return "LOW";
  return cleaned || "MEDIUM";
}

// ── Parser ───────────────────────────────────────────────────────────

/**
 * Parse the demo server markdown response into structured categories.
 *
 * Expected format per test case:
 *   **TC-UI-001: Title Here**
 *   - **Priority:** 🟠 HIGH
 *   - **Description:** ...
 *   - **Steps:** 1. ... 2. ...
 *   - **Expected:** ...
 */
export function parseQAAiResponse(answer: string): {
  categories: QAAiCategory[];
  gaps: QAAiGap[];
} {
  const lines = answer.split("\n");
  const categories: QAAiCategory[] = [];
  const gaps: QAAiGap[] = [];

  let currentId: string | null = null;
  let currentCases: QAAiTestCase[] = [];
  let currentCase: Partial<QAAiTestCase> | null = null;
  let inGapsSection = false;
  let inRecommendations = false;

  function finishCase() {
    if (currentCase?.id) {
      currentCases.push(currentCase as QAAiTestCase);
    }
    currentCase = null;
  }

  function finishCategory() {
    finishCase();
    if (currentId && currentCases.length > 0) {
      const cfg = CATEGORY_CONFIG[currentId] ?? {
        label: currentId,
        emoji: "🧪",
        color: "from-slate-500 to-slate-600",
        prefix: "TC",
      };
      // Merge into existing category if same ID already exists (prevents duplicates)
      const existing = categories.find((c) => c.id === currentId);
      if (existing) {
        existing.cases.push(...currentCases);
        existing.count = existing.cases.length;
      } else {
        categories.push({
          id: currentId,
          prefix: cfg.prefix,
          label: cfg.label,
          emoji: cfg.emoji,
          color: cfg.color,
          count: currentCases.length,
          cases: [...currentCases],
        });
      }
    }
    currentCases = [];
    currentCase = null;
    currentId = null;
  }

  for (const line of lines) {
    const trimmed = line.trim();

    // ── Section headers ──────────────────────────────────────────────
    if (trimmed.startsWith("## ")) {
      finishCategory();
      inGapsSection = false;
      inRecommendations = false;

      const headerText = trimmed
        .replace(/^##\s*/, "")
        .replace(/[🖥️🔌🔒⚡📊🔄🔁📱🔗♿]/g, "")
        .trim();

      if (/gap|missing|requirement/i.test(headerText)) {
        inGapsSection = true;
      } else if (/recommend/i.test(headerText)) {
        inRecommendations = true;
      } else {
        const catId = headerToId(headerText);
        if (catId) currentId = catId;
      }
      continue;
    }

    // ── Test case header ─────────────────────────────────────────────
    if (currentId && trimmed.match(/^\*\*TC-[A-Z]+-\d+/)) {
      finishCase();
      const match = trimmed.match(/^\*\*(TC-[A-Z]+-\d+)[:\s]+([^*]+)\*\*/);
      if (match) {
        currentCase = {
          id: match[1],
          title: match[2].trim(),
          priority: "MEDIUM",
          description: "",
          steps: "",
          expected: "",
        };
      }
      continue;
    }

    // ── Priority ─────────────────────────────────────────────────────
    if (currentCase && /\*\*Priority[:\s]/i.test(trimmed)) {
      const m = trimmed.match(/Priority[:\s*]+\*?\*?(.+)/i);
      if (m) currentCase.priority = cleanPriority(m[1]);
      continue;
    }

    // ── Description ──────────────────────────────────────────────────
    if (currentCase && /\*\*Description[:\s]/i.test(trimmed)) {
      const m = trimmed.match(/Description[:\s*]+\*?\*?(.+)/i);
      if (m) currentCase.description = m[1].trim();
      continue;
    }

    // ── Steps ────────────────────────────────────────────────────────
    if (currentCase && /\*\*Steps?[:\s]/i.test(trimmed)) {
      const m = trimmed.match(/Steps?[:\s*]+\*?\*?(.+)/i);
      if (m) currentCase.steps = m[1].trim();
      continue;
    }

    // ── Expected ─────────────────────────────────────────────────────
    if (currentCase && /\*\*Expected[:\s]/i.test(trimmed)) {
      const m = trimmed.match(/Expected[^:]*[:\s*]+\*?\*?(.+)/i);
      if (m) currentCase.expected = m[1].trim();
      continue;
    }

    // ── Gap lines ────────────────────────────────────────────────────
    if (
      inGapsSection &&
      trimmed &&
      !trimmed.startsWith("#") &&
      !trimmed.startsWith("---")
    ) {
      const m = trimmed.match(
        /^(?:Gap\s*\d+[:\s]+|\d+[.:\s]+|[-•]\s*)(.{15,})/i,
      );
      if (m) {
        gaps.push({ id: gaps.length + 1, text: m[1].trim() });
      }
    }
  }

  // Finish any remaining category
  finishCategory();

  return { categories, gaps };
}

// ── LocalStorage helpers ─────────────────────────────────────────────

const STORAGE_KEY = "qa_ai_projects_v2";

export function getQAAiProjects(): QAAiStoredProject[] {
  if (typeof window === "undefined") return [];
  try {
    const data = localStorage.getItem(STORAGE_KEY);
    return data ? (JSON.parse(data) as QAAiStoredProject[]) : [];
  } catch {
    return [];
  }
}

export function saveQAAiProject(project: QAAiStoredProject): void {
  if (typeof window === "undefined") return;
  const existing = getQAAiProjects();
  // Replace if same id, else prepend
  const idx = existing.findIndex((p) => p.id === project.id);
  if (idx >= 0) existing[idx] = project;
  else existing.unshift(project);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(existing));
}

/** Deduplicate categories in a project — merges cases of same-ID categories and refreshes config */
function deduplicateCategories(project: QAAiStoredProject): QAAiStoredProject {
  const seen = new Map<string, QAAiCategory>();
  for (const cat of project.categories) {
    // Always refresh config from CATEGORY_CONFIG (fixes old stored data missing colors/icons)
    const cfg = CATEGORY_CONFIG[cat.id] ?? {
      label: cat.label,
      emoji: cat.emoji || "🧪",
      color: cat.color || "from-slate-500 to-slate-600",
      prefix: cat.prefix,
    };

    if (seen.has(cat.id)) {
      const existing = seen.get(cat.id)!;
      // Merge cases, avoiding duplicate TC IDs
      const existingIds = new Set(existing.cases.map((c) => c.id));
      for (const tc of cat.cases) {
        if (!existingIds.has(tc.id)) existing.cases.push(tc);
      }
      existing.count = existing.cases.length;
    } else {
      seen.set(cat.id, {
        ...cat,
        label: cfg.label,
        emoji: cfg.emoji,
        color: cfg.color,
        prefix: cfg.prefix,
        cases: [...cat.cases],
      });
    }
  }
  const deduped = Array.from(seen.values());
  return { ...project, categories: deduped, stats: { ...project.stats, categories: deduped.length } };
}

export function getQAAiProject(id: string): QAAiStoredProject | null {
  const project = getQAAiProjects().find((p) => p.id === id) ?? null;
  return project ? deduplicateCategories(project) : null;
}

export function deleteQAAiProject(id: string): void {
  if (typeof window === "undefined") return;
  const updated = getQAAiProjects().filter((p) => p.id !== id);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
}

/**
 * Update a single test case's status/actual result/notes.
 * Returns the updated project or null if not found.
 */
export function updateQAAiTestCase(
  projectId: string,
  categoryId: string,
  tcId: string,
  updates: Partial<Pick<QAAiTestCase, "status" | "actualResult" | "notes">>,
): QAAiStoredProject | null {
  if (typeof window === "undefined") return null;
  const projects = getQAAiProjects();
  const idx = projects.findIndex((p) => p.id === projectId);
  if (idx < 0) return null;
  const project = projects[idx];
  const cat = project.categories.find((c) => c.id === categoryId);
  if (!cat) return null;
  const tc = cat.cases.find((c) => c.id === tcId);
  if (!tc) return null;
  Object.assign(tc, updates);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(projects));
  return project;
}

/**
 * Add a manually created test case to a category.
 * Returns the updated project or null if not found.
 */
export function addQAAiTestCase(
  projectId: string,
  categoryId: string,
  tc: QAAiTestCase,
): QAAiStoredProject | null {
  if (typeof window === "undefined") return null;
  const projects = getQAAiProjects();
  const idx = projects.findIndex((p) => p.id === projectId);
  if (idx < 0) return null;
  const project = projects[idx];
  const cat = project.categories.find((c) => c.id === categoryId);
  if (!cat) return null;
  cat.cases.push(tc);
  cat.count = cat.cases.length;
  project.stats.test_cases = project.categories.reduce(
    (s, c) => s + c.count,
    0,
  );
  localStorage.setItem(STORAGE_KEY, JSON.stringify(projects));
  return project;
}
