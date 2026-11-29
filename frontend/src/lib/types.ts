export type TabId = "report" | "map" | "summary" | "new" | "history";

export interface UserSession {
  userId: number;
  username: string | null;
  isAdmin: boolean;
  role: "admin" | "field";
  allowedTabs: TabId[];
}

export interface DealerOption {
  rd: string;
  count: number;
}

export interface OwnProductSpec {
  cmfb: string;
  cat: string;
  comps: string[];
}

export interface NcpItemSpec {
  key: string;
  label: string;
}

export interface SectionRow {
  type: "section";
  title: string;
}

export interface SkuRow {
  type: "sku";
  label: string;
  ownership: "Own" | "Competitor";
  bbe: string;
  c1: number;
  c2: number;
  c3: number;
  c4: number;
  avail: number;
  pct: number;
  move: number | null;
  ncp: string | number;
}

export type ReportTableRow = SectionRow | SkuRow;

export interface ComparisonRow {
  own: string;
  ownMove: number | null;
  comp: string;
  compMove: number | null;
  win: number;
}

export interface DealerReport {
  regionDealer: string;
  reportDate: string;
  reportType: string;
  group: number;
  members: number;
  location: string;
  totalOutlets: number;
  outletTypes: Record<string, number>;
  leftRows: ReportTableRow[];
  rightRows: ReportTableRow[];
  comparisons: ComparisonRow[];
  dontTitle: "Don't" | "No Compromise";
  dontRules: string[];
  issues: string[];
  suggestions: string[];
}

export interface ComplianceItem {
  regionDealer: string;
  region: string;
  dealer: string;
  date: string;
  outlets: number;
  issuesCount: number;
  suggestionsCount: number;
  hasIssues: boolean;
  hasSuggestions: boolean;
  status: "COMPLETED" | "PARTIAL" | "MISSING";
}

export interface ComplianceResponse {
  kpi: {
    total: number;
    completed: number;
    partial: number;
    missing: number;
    completionRate: number;
  };
  items: ComplianceItem[];
}

export interface SubmissionRecord {
  id: string;
  region: string;
  dealer: string;
  region_dealer: string;
  outlet_type: string;
  outlet_name: string;
  report_date: string;
  key_issues_detail: string;
  initiative_idea_suggestion: string;
  created_at: string;
}
