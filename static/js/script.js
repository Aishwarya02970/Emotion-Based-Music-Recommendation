/**
 * MoodPulse Frontend Controller:
 *  - Responsive mobile navigation
 *  - Live emotion slider & fuzzy linguistic term feedback
 *  - Pure-SVG fuzzy membership & dashboard analytics charts
 *  - Persistent audio player & live AJAX music filtering
 */

(function () {
  "use strict";

  /* ------------------------------------------------------------------------
     1. Navigation Toggle
     ------------------------------------------------------------------------ */
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => {
      const expanded = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!expanded));
      navLinks.classList.toggle("open");
    });
  }

  /* ------------------------------------------------------------------------
     2. Emotion Input Sliders & Presets
     ------------------------------------------------------------------------ */
  function trapmf(x, a, b, c, d) {
    if (x <= a || x >= d) return 0;
    if (x >= b && x <= c) return 1;
    if (x > a && x < b) return (x - a) / (b - a);
    return (d - x) / (d - c);
  }

  function trimf(x, a, b, c) {
    if (x <= a || x >= c) return 0;
    if (x === b) return 1;
    if (x > a && x < b) return (x - a) / (b - a);
    return (c - x) / (c - b);
  }

  function dominantTermLabel(val) {
    const low = trapmf(val, 0, 0, 2, 4.5);
    const med = trimf(val, 2.5, 5, 7.5);
    const high = trapmf(val, 5.5, 8, 10, 10);
    if (high >= med && high >= low) return `High (${high.toFixed(2)})`;
    if (med >= low) return `Medium (${med.toFixed(2)})`;
    return `Low (${low.toFixed(2)})`;
  }

  function updateSliderUI(slider) {
    const val = parseFloat(slider.value);
    const displayEl = document.getElementById(slider.dataset.display);
    const badgeEl = document.getElementById(slider.dataset.termBadge);
    if (displayEl) displayEl.textContent = val.toFixed(1);
    if (badgeEl) badgeEl.textContent = dominantTermLabel(val);
  }

  const sliders = document.querySelectorAll(".emotion-slider");
  if (sliders.length > 0) {
    sliders.forEach((slider) => {
      updateSliderUI(slider);
      slider.addEventListener("input", () => updateSliderUI(slider));
    });

    const presetBtns = document.querySelectorAll(".preset-btn");
    presetBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const preset = JSON.parse(btn.dataset.preset);
        Object.entries(preset).forEach(([key, value]) => {
          const input = document.getElementById(key);
          if (input) {
            input.value = value;
            updateSliderUI(input);
          }
        });
      });
    });

    const form = document.getElementById("emotionForm");
    if (form) {
      form.addEventListener("reset", () => {
        setTimeout(() => {
          sliders.forEach(updateSliderUI);
        }, 10);
      });
    }
  }

  /* ------------------------------------------------------------------------
     3. Pure SVG Fuzzy & Analytics Chart Renderer
     ------------------------------------------------------------------------ */
  function createSvgEl(tag, attrs = {}) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v));
    return el;
  }

  function renderInputMfChart(containerId, variableName, crispVal) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const W = 520;
    const H = 240;
    const pad = { top: 22, right: 22, bottom: 38, left: 42 };
    const plotW = W - pad.left - pad.right;
    const plotH = H - pad.top - pad.bottom;

    const xToPx = (x) => pad.left + (x / 10) * plotW;
    const yToPx = (y) => pad.top + (1 - y) * plotH;

    const svg = createSvgEl("svg", { viewBox: `0 0 ${W} ${H}` });

    // Grid lines
    [0, 0.25, 0.5, 0.75, 1].forEach((yVal) => {
      const y = yToPx(yVal);
      svg.appendChild(
        createSvgEl("line", {
          x1: pad.left,
          y1: y,
          x2: W - pad.right,
          y2: y,
          stroke: "rgba(255,255,255,0.08)",
          "stroke-width": 1,
        })
      );
      const lbl = createSvgEl("text", {
        x: pad.left - 8,
        y: y + 4,
        fill: "#94a3b8",
        "font-size": "11",
        "text-anchor": "end",
      });
      lbl.textContent = yVal.toFixed(2);
      svg.appendChild(lbl);
    });

    [0, 2, 4, 5, 6, 8, 10].forEach((xVal) => {
      const x = xToPx(xVal);
      const lbl = createSvgEl("text", {
        x,
        y: H - 14,
        fill: "#94a3b8",
        "font-size": "11",
        "text-anchor": "middle",
      });
      lbl.textContent = xVal;
      svg.appendChild(lbl);
    });

    // Plot Low, Medium, High curves
    const curves = [
      {
        name: "Low",
        color: "#3b82f6",
        pts: [
          [0, 1],
          [2, 1],
          [4.5, 0],
        ],
        mu: trapmf(crispVal, 0, 0, 2, 4.5),
      },
      {
        name: "Medium",
        color: "#8b5cf6",
        pts: [
          [2.5, 0],
          [5, 1],
          [7.5, 0],
        ],
        mu: trimf(crispVal, 2.5, 5, 7.5),
      },
      {
        name: "High",
        color: "#ec4899",
        pts: [
          [5.5, 0],
          [8, 1],
          [10, 1],
        ],
        mu: trapmf(crispVal, 5.5, 8, 10, 10),
      },
    ];

    curves.forEach((curve) => {
      const pointsStr = curve.pts.map(([x, y]) => `${xToPx(x)},${yToPx(y)}`).join(" ");
      svg.appendChild(
        createSvgEl("polyline", {
          points: pointsStr,
          fill: "none",
          stroke: curve.color,
          "stroke-width": 2.8,
          "stroke-linejoin": "round",
        })
      );
    });

    // Crisp input vertical line & active membership dots
    const cx = xToPx(crispVal);
    svg.appendChild(
      createSvgEl("line", {
        x1: cx,
        y1: pad.top,
        x2: cx,
        y2: pad.top + plotH,
        stroke: "#f8fafc",
        "stroke-width": 1.8,
        "stroke-dasharray": "5 4",
      })
    );

    curves.forEach((curve) => {
      if (curve.mu > 0) {
        svg.appendChild(
          createSvgEl("circle", {
            cx,
            cy: yToPx(curve.mu),
            r: 5,
            fill: curve.color,
            stroke: "#ffffff",
            "stroke-width": 1.5,
          })
        );
      }
    });

    // Legend
    let lx = pad.left;
    curves.forEach((curve) => {
      svg.appendChild(
        createSvgEl("rect", {
          x: lx,
          y: 4,
          width: 10,
          height: 10,
          rx: 2,
          fill: curve.color,
        })
      );
      const t = createSvgEl("text", {
        x: lx + 15,
        y: 13,
        fill: "#e2e8f0",
        "font-size": "11",
      });
      t.textContent = `${curve.name}: ${curve.mu.toFixed(2)}`;
      svg.appendChild(t);
      lx += 98;
    });

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function renderOutputCentroidChart(containerId, aggData, centroidScore, accentColor) {
    const container = document.getElementById(containerId);
    if (!container || !aggData) return;

    const W = 520;
    const H = 240;
    const pad = { top: 22, right: 22, bottom: 38, left: 42 };
    const plotW = W - pad.left - pad.right;
    const plotH = H - pad.top - pad.bottom;

    const xToPx = (x) => pad.left + (x / 100) * plotW;
    const yToPx = (y) => pad.top + (1 - y) * plotH;

    const svg = createSvgEl("svg", { viewBox: `0 0 ${W} ${H}` });

    [0, 0.5, 1].forEach((yVal) => {
      const y = yToPx(yVal);
      svg.appendChild(
        createSvgEl("line", {
          x1: pad.left,
          y1: y,
          x2: W - pad.right,
          y2: y,
          stroke: "rgba(255,255,255,0.08)",
        })
      );
      const lbl = createSvgEl("text", {
        x: pad.left - 8,
        y: y + 4,
        fill: "#94a3b8",
        "font-size": "11",
        "text-anchor": "end",
      });
      lbl.textContent = yVal.toFixed(1);
      svg.appendChild(lbl);
    });

    [0, 20, 40, 60, 80, 100].forEach((xVal) => {
      const lbl = createSvgEl("text", {
        x: xToPx(xVal),
        y: H - 14,
        fill: "#94a3b8",
        "font-size": "11",
        "text-anchor": "middle",
      });
      lbl.textContent = xVal;
      svg.appendChild(lbl);
    });

    // Faint reference output sets
    const refSets = [
      [[0, 1], [20, 1], [42, 0]],
      [[30, 0], [50, 1], [70, 0]],
      [[58, 0], [80, 1], [100, 1]],
    ];
    refSets.forEach((pts) => {
      svg.appendChild(
        createSvgEl("polyline", {
          points: pts.map(([x, y]) => `${xToPx(x)},${yToPx(y)}`).join(" "),
          fill: "none",
          stroke: "rgba(255,255,255,0.18)",
          "stroke-width": 1.4,
          "stroke-dasharray": "3 3",
        })
      );
    });

    // Aggregated shaded polygon
    const polyPts = [`${xToPx(0)},${yToPx(0)}`];
    aggData.x.forEach((xv, idx) => {
      polyPts.push(`${xToPx(xv)},${yToPx(aggData.y[idx])}`);
    });
    polyPts.push(`${xToPx(100)},${yToPx(0)}`);

    svg.appendChild(
      createSvgEl("polygon", {
        points: polyPts.join(" "),
        fill: "rgba(139, 92, 246, 0.35)",
        stroke: "#a78bfa",
        "stroke-width": 2.4,
      })
    );

    // Centroid vertical line
    const cx = xToPx(centroidScore);
    svg.appendChild(
      createSvgEl("line", {
        x1: cx,
        y1: pad.top,
        x2: cx,
        y2: pad.top + plotH,
        stroke: accentColor || "#ec4899",
        "stroke-width": 2.8,
        "stroke-dasharray": "6 4",
      })
    );

    const badgeText = createSvgEl("text", {
      x: Math.min(W - 60, Math.max(pad.left + 35, cx)),
      y: 14,
      fill: "#f8fafc",
      "font-size": "11",
      "font-weight": "bold",
      "text-anchor": "middle",
    });
    badgeText.textContent = `Centroid: ${centroidScore.toFixed(1)}`;
    svg.appendChild(badgeText);

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function renderEmotionDistChart(containerId, distribution, colors) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const entries = Object.entries(distribution);
    if (entries.length === 0) return;

    const maxCount = Math.max(...entries.map(([, c]) => c), 1);
    const W = 500;
    const rowH = 34;
    const H = Math.max(210, entries.length * rowH + 30);
    const leftPad = 95;
    const rightPad = 50;
    const barMaxW = W - leftPad - rightPad;

    const svg = createSvgEl("svg", { viewBox: `0 0 ${W} ${H}` });

    entries.forEach(([emotion, count], idx) => {
      const y = 18 + idx * rowH;
      const barW = Math.max(12, (count / maxCount) * barMaxW);
      const col = colors[emotion] || "#8b5cf6";

      const label = createSvgEl("text", {
        x: leftPad - 10,
        y: y + 15,
        fill: "#e2e8f0",
        "font-size": "12",
        "font-weight": "bold",
        "text-anchor": "end",
      });
      label.textContent = emotion;
      svg.appendChild(label);

      svg.appendChild(
        createSvgEl("rect", {
          x: leftPad,
          y,
          width: barMaxW,
          height: 20,
          rx: 10,
          fill: "rgba(255,255,255,0.06)",
        })
      );

      svg.appendChild(
        createSvgEl("rect", {
          x: leftPad,
          y,
          width: barW,
          height: 20,
          rx: 10,
          fill: col,
        })
      );

      const countLbl = createSvgEl("text", {
        x: leftPad + barW + 8,
        y: y + 15,
        fill: "#cbd5e1",
        "font-size": "12",
      });
      countLbl.textContent = count;
      svg.appendChild(countLbl);
    });

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function renderScoreTrendChart(containerId, trend) {
    const container = document.getElementById(containerId);
    if (!container || !trend || trend.length === 0) return;

    const W = 500;
    const H = 220;
    const pad = { top: 20, right: 20, bottom: 36, left: 40 };
    const plotW = W - pad.left - pad.right;
    const plotH = H - pad.top - pad.bottom;

    const xToPx = (i) =>
      trend.length === 1
        ? pad.left + plotW / 2
        : pad.left + (i / (trend.length - 1)) * plotW;
    const yToPx = (score) => pad.top + (1 - score / 100) * plotH;

    const svg = createSvgEl("svg", { viewBox: `0 0 ${W} ${H}` });

    [0, 25, 50, 75, 100].forEach((val) => {
      const y = yToPx(val);
      svg.appendChild(
        createSvgEl("line", {
          x1: pad.left,
          y1: y,
          x2: W - pad.right,
          y2: y,
          stroke: "rgba(255,255,255,0.08)",
        })
      );
      const lbl = createSvgEl("text", {
        x: pad.left - 8,
        y: y + 4,
        fill: "#94a3b8",
        "font-size": "11",
        "text-anchor": "end",
      });
      lbl.textContent = val;
      svg.appendChild(lbl);
    });

    if (trend.length > 1) {
      const linePts = trend.map((pt, i) => `${xToPx(i)},${yToPx(pt.score)}`).join(" ");
      const areaPts = `${xToPx(0)},${yToPx(0)} ${linePts} ${xToPx(trend.length - 1)},${yToPx(0)}`;

      svg.appendChild(
        createSvgEl("polygon", {
          points: areaPts,
          fill: "rgba(236, 72, 153, 0.16)",
        })
      );

      svg.appendChild(
        createSvgEl("polyline", {
          points: linePts,
          fill: "none",
          stroke: "#ec4899",
          "stroke-width": 2.6,
          "stroke-linejoin": "round",
        })
      );
    }

    trend.forEach((pt, i) => {
      const cx = xToPx(i);
      const cy = yToPx(pt.score);
      svg.appendChild(
        createSvgEl("circle", {
          cx,
          cy,
          r: 5,
          fill: "#8b5cf6",
          stroke: "#fff",
          "stroke-width": 1.5,
        })
      );
      if (i === 0 || i === trend.length - 1 || trend.length <= 6) {
        const lbl = createSvgEl("text", {
          x: cx,
          y: H - 12,
          fill: "#94a3b8",
          "font-size": "10",
          "text-anchor": "middle",
        });
        lbl.textContent = pt.emotion;
        svg.appendChild(lbl);
      }
    });

    container.innerHTML = "";
    container.appendChild(svg);
  }

  window.MoodPulseCharts = {
    initResultCharts() {
      const dataEl = document.getElementById("fuzzyResultData");
      if (!dataEl) return;
      const data = JSON.parse(dataEl.textContent);

      const selectEl = document.getElementById("mfVariableSelect");
      const drawSelected = () => {
        const varName = selectEl ? selectEl.value : "happiness";
        renderInputMfChart("inputMfChart", varName, data.inputs[varName]);
      };
      drawSelected();
      if (selectEl) {
        selectEl.addEventListener("change", drawSelected);
      }

      renderOutputCentroidChart(
        "outputCentroidChart",
        data.aggregated_curve,
        data.emotion_score,
        data.color
      );
    },

    initDashboardCharts() {
      const dataEl = document.getElementById("dashboardData");
      if (!dataEl) return;
      const data = JSON.parse(dataEl.textContent);
      renderEmotionDistChart("emotionDistChart", data.distribution, data.colors);
      renderScoreTrendChart("scoreTrendChart", data.trend);
    },
  };

  /* ------------------------------------------------------------------------
     4. Persistent Music Player & Live Recommendations Filter
     ------------------------------------------------------------------------ */
  const audio = document.getElementById("audioElement");
  const playerBar = document.getElementById("globalPlayer");
  const playerTitle = document.getElementById("playerTitle");
  const playerArtist = document.getElementById("playerArtist");
  const playPauseBtn = document.getElementById("playPauseBtn");
  const prevTrackBtn = document.getElementById("prevTrackBtn");
  const nextTrackBtn = document.getElementById("nextTrackBtn");
  const seekSlider = document.getElementById("seekSlider");
  const volumeSlider = document.getElementById("volumeSlider");
  const currentTimeLabel = document.getElementById("currentTimeLabel");
  const durationLabel = document.getElementById("durationLabel");
  const playerEq = document.getElementById("playerEq");
  const closePlayerBtn = document.getElementById("closePlayerBtn");

  let playlist = [];
  let currentIndex = -1;

  function fmtTime(sec) {
    if (!isFinite(sec)) return "0:00";
    const s = Math.floor(sec % 60);
    const m = Math.floor(sec / 60);
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  }

  function syncCardStates() {
    const activeTrack = playlist[currentIndex];
    const isPlaying = audio && !audio.paused;

    document.querySelectorAll(".song-card").forEach((card) => {
      const sid = card.dataset.songId;
      const btn = card.querySelector(".play-song-btn");
      const icon = btn ? btn.querySelector(".play-icon") : null;
      const lbl = btn ? btn.querySelector(".play-label") : null;
      const match = activeTrack && String(activeTrack.songId) === String(sid);

      card.classList.toggle("is-playing", Boolean(match && isPlaying));
      if (icon && lbl) {
        icon.innerHTML = match && isPlaying ? "&#10074;&#10074;" : "&#9654;";
        lbl.textContent = match && isPlaying ? "Pause" : "Play";
      }
    });

    if (playPauseBtn) {
      playPauseBtn.innerHTML = isPlaying ? "&#10074;&#10074;" : "&#9654;";
    }
    if (playerEq) {
      playerEq.classList.toggle("playing", Boolean(isPlaying));
    }
  }

  function playTrackAt(index) {
    if (!audio || index < 0 || index >= playlist.length) return;
    currentIndex = index;
    const track = playlist[index];

    playerBar.classList.remove("hidden");
    playerTitle.textContent = track.songName;
    playerArtist.textContent = `${track.artist} • ${track.mood}`;
    audio.src = track.url;
    audio.play().catch(() => {});
    syncCardStates();
  }

  if (audio && playerBar) {
    audio.volume = volumeSlider ? parseFloat(volumeSlider.value) : 0.8;

    playPauseBtn.addEventListener("click", () => {
      if (!audio.src && playlist.length > 0) {
        playTrackAt(0);
        return;
      }
      if (audio.paused) {
        audio.play().catch(() => {});
      } else {
        audio.pause();
      }
      syncCardStates();
    });

    prevTrackBtn.addEventListener("click", () => {
      if (playlist.length === 0) return;
      const prevIdx = (currentIndex - 1 + playlist.length) % playlist.length;
      playTrackAt(prevIdx);
    });

    nextTrackBtn.addEventListener("click", () => {
      if (playlist.length === 0) return;
      const nextIdx = (currentIndex + 1) % playlist.length;
      playTrackAt(nextIdx);
    });

    audio.addEventListener("timeupdate", () => {
      if (audio.duration) {
        seekSlider.value = ((audio.currentTime / audio.duration) * 100).toFixed(1);
        currentTimeLabel.textContent = fmtTime(audio.currentTime);
        durationLabel.textContent = fmtTime(audio.duration);
      }
    });

    audio.addEventListener("ended", () => {
      if (playlist.length > 1) {
        playTrackAt((currentIndex + 1) % playlist.length);
      } else {
        syncCardStates();
      }
    });

    audio.addEventListener("play", syncCardStates);
    audio.addEventListener("pause", syncCardStates);

    seekSlider.addEventListener("input", () => {
      if (audio.duration) {
        audio.currentTime = (parseFloat(seekSlider.value) / 100) * audio.duration;
      }
    });

    volumeSlider.addEventListener("input", () => {
      audio.volume = parseFloat(volumeSlider.value);
    });

    closePlayerBtn.addEventListener("click", () => {
      audio.pause();
      playerBar.classList.add("hidden");
      syncCardStates();
    });
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  window.MoodPulsePlayer = {
    bindSongButtons() {
      const buttons = Array.from(document.querySelectorAll(".play-song-btn"));
      playlist = buttons.map((btn) => ({
        songId: btn.dataset.songId,
        songName: btn.dataset.songName,
        artist: btn.dataset.artist,
        mood: btn.dataset.mood,
        url: btn.dataset.url,
      }));

      buttons.forEach((btn, idx) => {
        btn.addEventListener("click", () => {
          const active = playlist[currentIndex];
          if (active && String(active.songId) === String(btn.dataset.songId)) {
            if (audio.paused) {
              audio.play().catch(() => {});
            } else {
              audio.pause();
            }
            syncCardStates();
          } else {
            playTrackAt(idx);
          }
        });
      });

      syncCardStates();
    },

    bindLiveFilters() {
      const filterForm = document.getElementById("musicFilterForm");
      const songsGrid = document.getElementById("songsGrid");
      const countLabel = document.getElementById("songsCountLabel");
      if (!filterForm || !songsGrid) return;

      const selects = filterForm.querySelectorAll("select");
      const fetchFiltered = () => {
        const params = new URLSearchParams(new FormData(filterForm));
        fetch(`/api/recommendations?${params.toString()}`)
          .then((res) => res.json())
          .then((data) => {
            if (countLabel) {
              countLabel.innerHTML = `Showing <strong>${data.count}</strong> matching song${data.count === 1 ? "" : "s"}`;
            }

            if (data.songs.length === 0) {
              songsGrid.innerHTML = `
                <div class="glass-card empty-state" style="grid-column: 1 / -1;">
                  <h3>No Songs Match These Exact Filters</h3>
                  <p>Try switching Genre, Language, or Mood back to "All" to widen your playlist.</p>
                </div>`;
              playlist = [];
              return;
            }

            songsGrid.innerHTML = data.songs
              .map(
                (song) => `
                <article class="glass-card song-card" data-song-id="${song.song_id}">
                  <div class="song-art">
                    <div class="song-art-disc"><span class="disc-note">&#9835;</span></div>
                    <span class="song-lang-tag">${escapeHtml(song.language)}</span>
                  </div>
                  <div class="song-body">
                    <h3 class="song-title">${escapeHtml(song.song_name)}</h3>
                    <p class="song-artist">${escapeHtml(song.artist)}</p>
                    <div class="song-tags">
                      <span class="tag tag-genre">${escapeHtml(song.genre)}</span>
                      <span class="tag tag-mood">${escapeHtml(song.mood)}</span>
                    </div>
                  </div>
                  <div class="song-footer">
                    <button type="button" class="btn btn-play play-song-btn"
                      data-song-id="${song.song_id}"
                      data-song-name="${escapeHtml(song.song_name)}"
                      data-artist="${escapeHtml(song.artist)}"
                      data-mood="${escapeHtml(song.mood)}"
                      data-url="${escapeHtml(song.music_url)}">
                      <span class="play-icon">&#9654;</span>
                      <span class="play-label">Play</span>
                    </button>
                  </div>
                </article>`
              )
              .join("");

            window.MoodPulsePlayer.bindSongButtons();
          })
          .catch(() => {});
      };

      selects.forEach((sel) => sel.addEventListener("change", fetchFiltered));
    },
  };
})();
