"use strict";

(() => {
  const HISTORY_KEY = "levian_downloader_history_v1";
  const MAX_HISTORY = 12;

  const DOMAIN_HINTS = [
    { name: "TikTok", domains: ["tiktok.com", "vm.tiktok.com", "vt.tiktok.com"] },
    { name: "YouTube", domains: ["youtube.com", "youtu.be", "music.youtube.com"] },
    { name: "Instagram", domains: ["instagram.com", "instagr.am"] },
    { name: "Facebook", domains: ["facebook.com", "fb.watch", "m.facebook.com"] },
    { name: "X (Twitter)", domains: ["x.com", "twitter.com", "t.co"] },
    { name: "Threads", domains: ["threads.net", "threads.com"] },
    { name: "Reddit", domains: ["reddit.com", "redd.it", "v.redd.it"] },
    { name: "Pinterest", domains: ["pinterest.com", "pin.it"] },
    { name: "Spotify", domains: ["open.spotify.com", "spotify.com"] },
    { name: "SoundCloud", domains: ["soundcloud.com", "on.soundcloud.com"] },
    { name: "LinkedIn", domains: ["linkedin.com", "lnkd.in"] },
    { name: "Bluesky", domains: ["bsky.app"] },
    { name: "CapCut", domains: ["capcut.com"] },
    { name: "Dailymotion", domains: ["dailymotion.com", "dai.ly"] },
    { name: "Kuaishou", domains: ["kuaishou.com", "v.kuaishou.com"] },
    { name: "Snapchat", domains: ["snapchat.com", "t.snapchat.com"] },
    { name: "Tumblr", domains: ["tumblr.com"] },
    { name: "Terabox", domains: ["terabox.com", "teraboxapp.com", "1024terabox.com"] },
    { name: "Weibo", domains: ["weibo.com", "m.weibo.cn", "weibo.cn"] },
    { name: "Bilibili", domains: ["bilibili.com", "b23.tv"] },
  ];

  const appLoader = document.getElementById("app-loader");
  const extractForm = document.getElementById("extract-form");
  const urlInput = document.getElementById("media-url-input");
  const clearUrlBtn = document.getElementById("clear-url-btn");
  const pasteBtn = document.getElementById("paste-btn");
  const submitBtn = document.getElementById("extract-submit-btn");
  const detectedPlatformEl = document.getElementById("detected-platform");

  const stateEmpty = document.getElementById("state-empty");
  const stateLoading = document.getElementById("state-loading");
  const loadingHeading = document.getElementById("loading-heading");
  const loadingDetail = document.getElementById("loading-detail");
  const stateError = document.getElementById("state-error");
  const errorCodeEl = document.getElementById("error-code");
  const errorTitleEl = document.getElementById("error-title");
  const errorMessageEl = document.getElementById("error-message");
  const errorActionEl = document.getElementById("error-action");
  const errorRetryBtn = document.getElementById("error-retry-btn");
  const errorResetBtn = document.getElementById("error-reset-btn");

  const stateResult = document.getElementById("state-result");
  const resultThumb = document.getElementById("result-thumb");
  const resultThumbFallback = document.getElementById("result-thumb-fallback");
  const resultPlatform = document.getElementById("result-platform");
  const resultDuration = document.getElementById("result-duration");
  const resultTitle = document.getElementById("result-title");
  const resultAuthorName = document.getElementById("result-author-name");
  const resultEngineMode = document.getElementById("result-engine-mode");
  const resultSourceLink = document.getElementById("result-source-link");
  const resultNotice = document.getElementById("result-notice");
  const formatTabs = document.getElementById("format-tabs");
  const formatsList = document.getElementById("formats-list");

  const platformTotalEl = document.getElementById("platform-total");
  const platformsPillsEl = document.getElementById("platforms-pills");

  const historyToggle = document.getElementById("history-toggle");
  const historyCount = document.getElementById("history-count");
  const historyDrawer = document.getElementById("history-drawer");
  const drawerBackdrop = document.getElementById("drawer-backdrop");
  const historyClose = document.getElementById("history-close");
  const historyList = document.getElementById("history-list");
  const historyClearBtn = document.getElementById("history-clear-btn");

  let lastExtractedData = null;
  let activeFormatFilter = "all";
  let lastSubmittedUrl = "";

  function setWorkspaceState(mode) {
    stateEmpty.hidden = mode !== "empty";
    stateLoading.hidden = mode !== "loading";
    stateError.hidden = mode !== "error";
    stateResult.hidden = mode !== "result";
  }

  function detectLocalPlatform(rawValue) {
    const trimmed = rawValue.trim();
    if (!trimmed) return null;
    try {
      const normalized = /^https?:\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`;
      const host = new URL(normalized).hostname.toLowerCase().replace(/^www\./, "");
      for (const item of DOMAIN_HINTS) {
        if (item.domains.some((d) => host === d || host.endsWith(`.${d}`))) {
          return item.name;
        }
      }
    } catch {
      return null;
    }
    return null;
  }

  function updateInputIndicators() {
    const val = urlInput.value.trim();
    clearUrlBtn.hidden = val.length === 0;
    const matched = detectLocalPlatform(val);
    if (matched) {
      detectedPlatformEl.textContent = `Detected: ${matched}`;
      detectedPlatformEl.classList.add("is-matched");
    } else if (val.length > 0) {
      detectedPlatformEl.textContent = "Ready to analyze";
      detectedPlatformEl.classList.remove("is-matched");
    } else {
      detectedPlatformEl.textContent =
        "Supports 20 platforms including YouTube, TikTok, Instagram, Facebook, X, and Spotify";
      detectedPlatformEl.classList.remove("is-matched");
    }
  }

  function showError({ code, title, message, action }) {
    errorCodeEl.textContent = code || "ERROR";
    errorTitleEl.textContent = title || "Could not extract media";
    errorMessageEl.textContent = message || "Something went wrong while processing this link.";
    errorActionEl.textContent =
      action || "Verify the link is public and supported, then try again.";
    setWorkspaceState("error");
  }

  function renderFormats() {
    formatsList.innerHTML = "";
    if (!lastExtractedData) return;

    const formats = lastExtractedData.formats || [];
    const filtered =
      activeFormatFilter === "all"
        ? formats
        : formats.filter((item) => item.kind === activeFormatFilter);

    if (filtered.length === 0) {
      const emptyBox = document.createElement("div");
      emptyBox.className = "state-panel";
      emptyBox.textContent =
        activeFormatFilter === "all"
          ? "No direct downloadable streams were returned for this link."
          : `No ${activeFormatFilter} formats available. Switch to "All".`;
      formatsList.appendChild(emptyBox);
      return;
    }

    for (const fmt of filtered) {
      const row = document.createElement("div");
      row.className = "format-row";

      const info = document.createElement("div");
      info.className = "format-info";

      const label = document.createElement("span");
      label.className = "format-label";
      label.textContent = fmt.label;

      const metaTag = document.createElement("span");
      metaTag.className = "meta-tag";
      metaTag.textContent = `${fmt.kind.toUpperCase()} / ${fmt.quality}`;

      info.append(label, metaTag);

      const actions = document.createElement("div");
      actions.className = "format-actions";

      const useDirect = fmt.kind === "video" || fmt.kind === "audio";
      const downloadUrl = useDirect
        ? fmt.url
        : `/api/v1/download?media_url=${encodeURIComponent(fmt.url)}` +
          `&filename=${encodeURIComponent(lastExtractedData.title || "levian_media")}` +
          `&ext=${encodeURIComponent(fmt.container || "jpg")}`;

      const dlLink = document.createElement("a");
      dlLink.className = "btn btn-primary btn-sm";
      dlLink.href = downloadUrl;
      if (useDirect) {
        dlLink.target = "_blank";
        dlLink.rel = "noopener noreferrer";
      } else {
        dlLink.download = "";
      }
      dlLink.textContent = `Download ${(fmt.container || "FILE").toUpperCase()}`;

      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "btn btn-secondary btn-sm";
      copyBtn.textContent = "Copy URL";
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(fmt.url);
          copyBtn.textContent = "Copied";
          window.setTimeout(() => {
            copyBtn.textContent = "Copy URL";
          }, 1500);
        } catch {
          copyBtn.textContent = "Copy failed";
        }
      });

      actions.append(dlLink, copyBtn);
      row.append(info, actions);
      formatsList.appendChild(row);
    }
  }

  function renderResult(data) {
    lastExtractedData = data;
    activeFormatFilter = "all";

    formatTabs.querySelectorAll(".tab-btn").forEach((btn) => {
      const isAll = btn.dataset.filter === "all";
      btn.classList.toggle("is-active", isAll);
      btn.setAttribute("aria-selected", String(isAll));
    });

    resultPlatform.textContent = data.platform_name;
    resultDuration.textContent = data.duration_label;
    resultTitle.textContent = data.title;
    resultAuthorName.textContent = data.author;
    resultEngineMode.textContent = data.engine_mode;
    resultSourceLink.href = data.source_url;

    if (data.thumbnail_url) {
      resultThumb.src = data.thumbnail_url;
      resultThumb.alt = `Preview thumbnail for ${data.title}`;
      resultThumb.hidden = false;
      resultThumbFallback.hidden = true;
      resultThumb.onerror = () => {
        resultThumb.hidden = true;
        resultThumbFallback.hidden = false;
      };
    } else {
      resultThumb.hidden = true;
      resultThumbFallback.hidden = false;
    }

    if (data.notice) {
      resultNotice.textContent = data.notice;
      resultNotice.hidden = false;
    } else {
      resultNotice.hidden = true;
    }

    renderFormats();
    setWorkspaceState("result");
  }

  async function runExtraction(rawUrl) {
    const targetUrl = rawUrl.trim();
    if (!targetUrl) {
      showError({
        code: "EMPTY_URL",
        title: "No URL provided",
        message: "Enter a social media link first.",
        action: "Paste a public URL and select Download.",
      });
      urlInput.focus();
      return;
    }

    lastSubmittedUrl = targetUrl;
    const guessed = detectLocalPlatform(targetUrl);
    loadingHeading.textContent = guessed ? `Fetching ${guessed} media...` : "Fetching media...";
    loadingDetail.textContent = "Running Primary Engine with automatic F2 backup.";
    setWorkspaceState("loading");
    submitBtn.disabled = true;

    try {
      const response = await fetch("/api/v1/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: targetUrl }),
      });

      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        const detail = body.detail || {};
        showError({
          code: detail.code || `HTTP_${response.status}`,
          title: "Extraction failed",
          message:
            typeof detail === "string"
              ? detail
              : detail.message || "Could not extract media from this link.",
          action:
            detail.action ||
            "Confirm the post is public and supported by Levian Downloader.",
        });
        return;
      }

      renderResult(body);
      saveHistoryEntry({
        url: body.source_url || targetUrl,
        title: body.title,
        platform: body.platform_name,
        savedAt: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      });
    } catch {
      showError({
        code: "NETWORK_ERROR",
        title: "Server unreachable",
        message: "Could not connect to Levian Downloader backend.",
        action: "Check that the local server is running and retry.",
      });
    } finally {
      submitBtn.disabled = false;
    }
  }

  function loadHistory() {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveHistoryEntry(entry) {
    const items = loadHistory().filter((item) => item.url !== entry.url);
    items.unshift(entry);
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, MAX_HISTORY)));
    } catch {
      // Ignore storage quota errors
    }
    renderHistory();
  }

  function renderHistory() {
    const items = loadHistory();
    historyCount.textContent = String(items.length);
    historyList.innerHTML = "";

    if (items.length === 0) {
      const empty = document.createElement("p");
      empty.className = "state-text";
      empty.textContent = "No recent downloads yet.";
      historyList.appendChild(empty);
      return;
    }

    for (const item of items) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "history-item";

      const title = document.createElement("span");
      title.className = "history-item-title";
      title.textContent = item.title || item.url;

      const meta = document.createElement("span");
      meta.className = "history-item-meta";
      meta.textContent = `${item.platform} / ${item.savedAt}`;

      btn.append(title, meta);
      btn.addEventListener("click", () => {
        closeHistoryDrawer();
        urlInput.value = item.url;
        updateInputIndicators();
        runExtraction(item.url);
      });

      historyList.appendChild(btn);
    }
  }

  function openHistoryDrawer() {
    renderHistory();
    drawerBackdrop.hidden = false;
    historyDrawer.hidden = false;
    historyToggle.setAttribute("aria-expanded", "true");
    historyClose.focus();
  }

  function closeHistoryDrawer() {
    drawerBackdrop.hidden = true;
    historyDrawer.hidden = true;
    historyToggle.setAttribute("aria-expanded", "false");
    historyToggle.focus();
  }

  const PLATFORM_ICONS = {
    tiktok: '<path d="M14.5 3v9.2a3.3 3.3 0 1 1-2.5-3.2V6.3a6 6 0 1 0 5 5.9V7.5a5.3 5.3 0 0 0 3.5 1.3V6.1A3.6 3.6 0 0 1 17 3h-2.5Z" fill="currentColor"/>',
    youtube: '<path d="M21.6 7.2a2.7 2.7 0 0 0-1.9-1.9C18 4.8 12 4.8 12 4.8s-6 0-7.7.5a2.7 2.7 0 0 0-1.9 1.9C2 8.9 2 12 2 12s0 3.1.4 4.8a2.7 2.7 0 0 0 1.9 1.9c1.7.5 7.7.5 7.7.5s6 0 7.7-.5a2.7 2.7 0 0 0 1.9-1.9c.4-1.7.4-4.8.4-4.8s0-3.1-.4-4.8ZM10 15.2V8.8l5.3 3.2-5.3 3.2Z" fill="currentColor"/>',
    instagram: '<rect x="3" y="3" width="18" height="18" rx="5" stroke="currentColor" stroke-width="2" fill="none"/><circle cx="12" cy="12" r="4" stroke="currentColor" stroke-width="2" fill="none"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/>',
    facebook: '<path d="M14 9h3V5.5h-3c-2.5 0-4 1.6-4 4V12H7.5v3.5H10V21h3.5v-5.5h3l.5-3.5h-3.5V9.8c0-.5.2-.8.5-.8Z" fill="currentColor"/>',
    twitter: '<path d="M17.8 3H21l-7 8 8.2 10h-6.4l-5-6.6L5 21H1.8l7.5-8.6L1.5 3h6.6l4.5 6L17.8 3Zm-1.1 16.2h1.8L7.2 4.7H5.3l11.4 14.5Z" fill="currentColor"/>',
    threads: '<path d="M15.8 11.4c-.3-2.5-1.8-3.8-4.2-3.8-1.6 0-2.9.6-3.7 1.8l1.6 1.1c.5-.8 1.2-1.1 2.1-1.1 1.2 0 2 .6 2.2 1.8-.8-.2-1.7-.3-2.6-.2-2.4.1-4 1.4-4 3.4 0 2 1.6 3.3 3.8 3.3 1.9 0 3.3-.8 4-2.3.5.3.9.8.9 1.6 0 1.8-1.5 3-3.9 3-3.6 0-6-2.5-6-6.9S8.5 5 12.1 5c3.5 0 5.9 2.2 6.2 5.7h2C20 6 16.7 3 12.1 3 7.1 3 3.8 6.5 3.8 12s3.3 9 8.2 9c3.7 0 6-2 6-5 0-2.1-1-3.8-2.2-4.6Zm-4.6 4.5c-1.1 0-1.9-.5-1.9-1.5 0-1 .8-1.6 2.2-1.7.8 0 1.6.1 2.3.3-.2 1.9-1.2 2.9-2.6 2.9Z" fill="currentColor"/>',
    reddit: '<circle cx="12" cy="13.5" r="6.5" stroke="currentColor" stroke-width="1.8" fill="none"/><circle cx="9.6" cy="13" r="1.1" fill="currentColor"/><circle cx="14.4" cy="13" r="1.1" fill="currentColor"/><path d="M9.5 16.2c.8.6 1.6.9 2.5.9s1.7-.3 2.5-.9M12 7l1.6-3.2 3.2.8" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="none"/><circle cx="18" cy="4.8" r="1.2" fill="currentColor"/>',
    pinterest: '<path d="M12 3a9 9 0 0 0-3.3 17.4c-.1-.8-.1-1.9.1-2.7l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.4 1.8-2.4.9 0 1.3.6 1.3 1.4 0 .9-.6 2.1-.9 3.3-.2 1 .5 1.8 1.5 1.8 1.8 0 3.1-1.9 3.1-4.6 0-2.4-1.7-4.1-4.2-4.1-2.9 0-4.6 2.2-4.6 4.4 0 .9.3 1.8.8 2.3.1.1.1.2.1.3l-.3 1.1c0 .2-.2.2-.3.1-1.2-.6-2-2.3-2-3.8 0-3.1 2.2-5.9 6.5-5.9 3.4 0 6.1 2.4 6.1 5.7 0 3.4-2.1 6.1-5.1 6.1-1 0-1.9-.5-2.2-1.1l-.6 2.3c-.2.9-.8 1.9-1.2 2.6A9 9 0 1 0 12 3Z" fill="currentColor"/>',
    spotify: '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M7.5 9.8c2.8-.8 6.4-.6 9.1.8M8.3 13c2.3-.6 5.2-.5 7.4.7M9.1 16c1.8-.4 4-.3 5.8.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" fill="none"/>',
    soundcloud: '<path d="M9.5 17h8.2a3.3 3.3 0 0 0 .4-6.6A4.8 4.8 0 0 0 9 8.7V17h.5ZM6.5 11v6M4 12.5V17" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
    linkedin: '<rect x="3" y="3" width="18" height="18" rx="3.5" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M8 10.5v6M8 7.5v.1M11.5 16.5v-6m0 2c.5-1.2 1.5-2 2.8-2 1.5 0 2.2 1 2.2 2.6v3.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
    bluesky: '<path d="M12 11.2C10.5 8 7.1 5.2 4.8 4.4c-1.4-.5-2 .5-1.8 2 .3 2.4 1.3 5.7 3.6 6.8-1.4.3-2.4 1-2.2 2.3.3 2 2.4 3.8 4.5 2.4 1.3-.9 2.4-2.5 3.1-4.1.7 1.6 1.8 3.2 3.1 4.1 2.1 1.4 4.2-.4 4.5-2.4.2-1.3-.8-2-2.2-2.3 2.3-1.1 3.3-4.4 3.6-6.8.2-1.5-.4-2.5-1.8-2-2.3.8-5.7 3.6-7.2 6.8Z" fill="currentColor"/>',
    capcut: '<path d="M5 7l14 10M19 7L5 17" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><rect x="3" y="5" width="18" height="14" rx="3" stroke="currentColor" stroke-width="1.6" fill="none"/>',
    dailymotion: '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M10 8.5l6 3.5-6 3.5v-7Z" fill="currentColor"/>',
    kuaishou: '<rect x="4" y="8" width="12" height="10" rx="2.5" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M16 11.5l4-2.5v8l-4-2.5" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/><circle cx="7.5" cy="5.5" r="2" stroke="currentColor" stroke-width="1.6" fill="none"/><circle cx="12.5" cy="5.5" r="2" stroke="currentColor" stroke-width="1.6" fill="none"/>',
    snapchat: '<path d="M12 3.5c-2.8 0-4.8 2-4.8 5v2c-.7.3-1.5.2-1.8.8-.2.6.5 1.1 1.2 1.4-.4 1.6-1.5 2.7-3 3.2 0 .8 1.2 1.3 2.6 1.5.4.9 1.3 1.4 2.3 1.4 1.2 0 2.1.7 3.5.7s2.3-.7 3.5-.7c1 0 1.9-.5 2.3-1.4 1.4-.2 2.6-.7 2.6-1.5-1.5-.5-2.6-1.6-3-3.2.7-.3 1.4-.8 1.2-1.4-.3-.6-1.1-.5-1.8-.8v-2c0-3-2-5-4.8-5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" fill="none"/>',
    tumblr: '<path d="M14.5 19.8c-2.9 0-4.8-1.5-4.8-4.6v-5H7.5V7.7c2-.6 3-2.1 3.2-4.2h2.2v4h3v2.7h-3v4.5c0 1.4.7 2.1 2 2.1.5 0 1-.1 1.4-.3v2.7c-.6.4-1.3.6-1.8.6Z" fill="currentColor"/>',
    terabox: '<path d="M7 18h10.5a3.5 3.5 0 0 0 .5-7 5.5 5.5 0 0 0-10.6-1.2A4 4 0 0 0 7 18Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/>',
    weibo: '<path d="M10.5 18.5c-4 0-7-1.9-7-4.5 0-2.1 1.8-4.7 4.7-6.3 1.3-.7 2.5-.5 2.2.8-.2.7.2.9.9.6 1.5-.6 3-.3 3.2.8.1.7-.3 1.3.4 1.4 1.6.3 2.6 1.4 2.6 2.8 0 2.5-3.1 4.4-7 4.4Z" stroke="currentColor" stroke-width="1.7" fill="none"/><path d="M15.5 6.5a4 4 0 0 1 3.5 3.5M15.8 4a6.5 6.5 0 0 1 5.2 5.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" fill="none"/>',
    bilibili: '<rect x="3.5" y="6.5" width="17" height="12.5" rx="3" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M8 3.5l2.5 3M16 3.5l-2.5 3M9 11.5v2.2M15 11.5v2.2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
  };

  function createPlatformIcon(platformId) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("width", "14");
    svg.setAttribute("height", "14");
    svg.setAttribute("aria-hidden", "true");
    svg.classList.add("platform-pill-icon");
    svg.innerHTML =
      PLATFORM_ICONS[platformId] ||
      '<circle cx="12" cy="12" r="7" stroke="currentColor" stroke-width="2" fill="none"/>';
    return svg;
  }

  async function loadPlatforms() {
    try {
      const response = await fetch("/api/v1/platforms");
      if (!response.ok) throw new Error();
      const platforms = await response.json();
      platformTotalEl.textContent = String(platforms.length);
      platformsPillsEl.innerHTML = "";
      for (const item of platforms) {
        const pill = document.createElement("span");
        pill.className = "platform-pill";
        const label = document.createElement("span");
        label.textContent = item.name;
        pill.append(createPlatformIcon(item.id), label);
        platformsPillsEl.appendChild(pill);
      }
    } catch {
      platformsPillsEl.textContent = "Could not load platform list.";
    }
  }

  urlInput.addEventListener("input", updateInputIndicators);

  clearUrlBtn.addEventListener("click", () => {
    urlInput.value = "";
    updateInputIndicators();
    urlInput.focus();
  });

  pasteBtn.addEventListener("click", async () => {
    try {
      const text = await navigator.clipboard.readText();
      if (!text.trim()) {
        showError({
          code: "CLIPBOARD_EMPTY",
          title: "Clipboard is empty",
          message: "Copy a link first, then select Paste.",
          action: "Or click inside the input field and press Ctrl+V.",
        });
        return;
      }
      urlInput.value = text.trim();
      updateInputIndicators();
      urlInput.focus();
    } catch {
      showError({
        code: "CLIPBOARD_DENIED",
        title: "Clipboard access blocked",
        message: "Your browser blocked automatic clipboard reading.",
        action: "Click inside the input field and press Ctrl+V (or Cmd+V).",
      });
    }
  });

  extractForm.addEventListener("submit", (event) => {
    event.preventDefault();
    runExtraction(urlInput.value);
  });

  errorRetryBtn.addEventListener("click", () => {
    if (lastSubmittedUrl) {
      runExtraction(lastSubmittedUrl);
    } else {
      urlInput.focus();
    }
  });

  errorResetBtn.addEventListener("click", () => {
    urlInput.value = "";
    lastSubmittedUrl = "";
    updateInputIndicators();
    setWorkspaceState("empty");
    urlInput.focus();
  });

  formatTabs.addEventListener("click", (event) => {
    const target = event.target.closest(".tab-btn");
    if (!target) return;
    activeFormatFilter = target.dataset.filter || "all";
    formatTabs.querySelectorAll(".tab-btn").forEach((btn) => {
      const active = btn === target;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });
    renderFormats();
  });

  historyToggle.addEventListener("click", () => {
    if (historyDrawer.hidden) {
      openHistoryDrawer();
    } else {
      closeHistoryDrawer();
    }
  });

  historyClose.addEventListener("click", closeHistoryDrawer);
  drawerBackdrop.addEventListener("click", closeHistoryDrawer);

  historyClearBtn.addEventListener("click", () => {
    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !historyDrawer.hidden) {
      closeHistoryDrawer();
    }
  });

  async function init() {
    renderHistory();
    updateInputIndicators();
    const minDelay = new Promise((resolve) => window.setTimeout(resolve, 220));
    await Promise.all([loadPlatforms(), minDelay]);
    appLoader.classList.add("is-hidden");
    window.setTimeout(() => {
      appLoader.hidden = true;
    }, 200);
  }

  init();
})();
