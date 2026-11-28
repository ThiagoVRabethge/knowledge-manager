export async function getApiErrorMessage(response, fallback) {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") return body.detail;
    if (Array.isArray(body.detail)) {
      return body.detail.map((issue) => issue.msg).filter(Boolean).join("; ");
    }
  } catch {
    return `${fallback} (HTTP ${response.status})`;
  }

  return `${fallback} (HTTP ${response.status})`;
}
