export function isManagementEnabled(env: NodeJS.ProcessEnv): boolean {
  if (env.VERCEL_ENV === "preview") {
    return env.MANAGEMENT_PREVIEW_ENABLED === "1";
  }

  return (
    env.NODE_ENV === "development" &&
    (env.VERCEL_ENV === undefined || env.VERCEL_ENV === "development")
  );
}
