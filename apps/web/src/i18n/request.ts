import { getRequestConfig } from "next-intl/server";

// English only for now. Urdu (right to left) comes next.
export default getRequestConfig(async () => {
  const locale = "en";
  return {
    locale,
    messages: (await import(`../../messages/${locale}.json`)).default,
  };
});
