/** A GitHub Pages project site lives under /<repository>/, a custom domain at /. GitHub's own value has no slash at the end, and is empty for a domain. */
export function basePath(value: string | undefined): string {
    const path = (value ?? "").replace(/^\/+|\/+$/g, "");
    return path === "" ? "/" : `/${path}/`;
}
