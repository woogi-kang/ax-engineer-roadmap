"use client";
import { useEffect, useState } from "react";
import { Star } from "lucide-react";
import { GITHUB_REPO, REPO_URL } from "@/lib/site";

const CACHE_KEY = `gh-stars:${GITHUB_REPO}`;
const CACHE_TTL_MS = 15 * 60 * 1000;

function formatCount(count: number): string {
  if (count >= 1000) {
    const k = count / 1000;
    return `${k >= 10 ? Math.round(k) : k.toFixed(1).replace(/\.0$/, "")}k`;
  }
  return count.toLocaleString("en-US");
}

function readCache(): number | null {
  try {
    const raw = sessionStorage.getItem(CACHE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as { count?: unknown; at?: unknown };
    if (typeof parsed.count !== "number" || !Number.isFinite(parsed.count) || parsed.count < 0 || typeof parsed.at !== "number") return null;
    if (Date.now() - parsed.at > CACHE_TTL_MS) return null;
    return parsed.count;
  } catch {
    return null;
  }
}

function writeCache(count: number) {
  try {
    sessionStorage.setItem(CACHE_KEY, JSON.stringify({ count, at: Date.now() }));
  } catch {}
}

/** 바닥글의 GitHub 링크. Star 수는 브라우저에서 15분에 한 번 조회하고, 못 받으면 이름만 보여 줘요. */
export default function GitHubStars() {
  const [stars, setStars] = useState<number | null>(null);

  useEffect(() => {
    const cached = readCache();
    if (cached !== null) {
      setStars(cached);
      return;
    }
    const ctrl = new AbortController();
    fetch(`https://api.github.com/repos/${GITHUB_REPO}`, {
      headers: { Accept: "application/vnd.github+json" },
      signal: ctrl.signal,
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((data: { stargazers_count?: unknown } | null) => {
        if (data && typeof data.stargazers_count === "number" && Number.isFinite(data.stargazers_count) && data.stargazers_count >= 0) {
          writeCache(data.stargazers_count);
          setStars(data.stargazers_count);
        }
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, []);

  return (
    <a href={REPO_URL} target="_blank" rel="noopener noreferrer">
      GitHub
      {stars !== null && (
        <span className="gh-star">
          <Star aria-hidden="true" />
          <span className="sr-only">Star </span>
          {formatCount(stars)}
        </span>
      )}
    </a>
  );
}
