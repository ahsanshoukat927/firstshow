import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

// Project rules live in the root CLAUDE.md, so Next should not generate its own AGENTS.md.
const nextConfig: NextConfig = {
  agentRules: false,
  // Next would print every server action's arguments: phone numbers and codes.
  logging: { serverFunctions: false },
  experimental: { agentUpgrade: false },
};

export default createNextIntlPlugin("./src/i18n/request.ts")(nextConfig);
