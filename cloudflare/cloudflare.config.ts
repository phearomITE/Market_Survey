// Cloudflare Workers Production Configuration — CMFB Market Survey Telegram Mini App
export default {
  name: "cmfb-market-survey",
  main: "./worker.js",
  compatibility_date: "2026-11-28",
  triggers: {
    crons: ["0 4 * * 6"], // Every Saturday 11:00 AM Asia/Phnom_Penh (04:00 UTC)
  },
  observability: {
    enabled: true,
    traces: {
      enabled: true,
    },
  },
  d1_databases: [
    {
      binding: "DB",
      database_name: "cmfb-market-survey-db",
      database_id: "3b4c742f-171e-4015-83af-4f5c18730da1",
    },
  ],
  kv_namespaces: [
    {
      binding: "ASSETS_KV",
      id: "7796779b9b6440b0affb8dbf1cd110b8",
    },
  ],
};
