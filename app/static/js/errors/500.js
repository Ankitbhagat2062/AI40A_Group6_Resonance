    /**
     * Resonance 500 Acoustic Overload & Harmonic Stabilization Engine
     * - Simulates a 500.00 Hz waveform suffering from severe harmonic clipping,
     *   overdrive saturation, and phase spikes.
     * - Holding "Stabilize Core / Dampen Harmonics" or dragging/hovering across
     *   the canvas engages a real-time damping field that smoothly restores the
     *   jagged waveform into a pure, clean resonant sine wave.
     */
    (function () {
      // --- DOM Elements ---
      const canvas = document.getElementById('overloadCanvas');
      const ctx = canvas.getContext('2d');
      const studioConsole = document.getElementById('studioConsole');
      const statusPill = document.getElementById('statusPill');
      const statusPillText = document.getElementById('statusPillText');
      const hero500 = document.getElementById('hero500');
      const telemetryStatus = document.getElementById('telemetryStatus');
      const telemetryDistortion = document.getElementById('telemetryDistortion');
      const nodePathDisplay = document.getElementById('nodePathDisplay');
      const traceIdDisplay = document.getElementById('traceIdDisplay');
      const rackIcon = document.getElementById('rackIcon');
      const rackTitle = document.getElementById('rackTitle');
      const rackHint = document.getElementById('rackHint');
      const stabilizeBtn = document.getElementById('stabilizeBtn');
      const stabilizeBtnText = document.getElementById('stabilizeBtnText');
      const repingBtn = document.getElementById('repingBtn');
      const primaryHomeBtn = document.getElementById('primaryHomeBtn');
      const audioToggleBtn = document.getElementById('audioToggleBtn');
      const audioLabel = document.getElementById('audioLabel');
      const toastBanner = document.getElementById('toastBanner');

      // --- Resolve Flask Request Path & Generate Initial Incident Trace ID ---
      function generateTraceId() {
        const hex = Math.floor(0x100000 + Math.random() * 0x8fffff)
          .toString(16)
          .toUpperCase();
        return `RES-500-${hex}`;
      }

      (function initTelemetryContext() {
        traceIdDisplay.textContent = generateTraceId();
        try {
          const ctxEl = document.getElementById('flaskContext');
          const parsed = ctxEl ? JSON.parse(ctxEl.textContent) : {};
          const rawPath = (parsed.requestPath || '').trim();
          if (rawPath && !rawPath.includes('{{')) {
            nodePathDisplay.textContent = rawPath;
            return;
          }
        } catch (err) {
          // Fallback to window.location.pathname
        }
        const browserPath = window.location.pathname;
        nodePathDisplay.textContent =
          browserPath && browserPath !== '/' && !browserPath.endsWith('500.html')
            ? browserPath
            : '/server-core';
      })();

      // --- Simulation State ---
      const state = {
        width: window.innerWidth,
        height: window.innerHeight,
        dpr: Math.min(window.devicePixelRatio || 1, 2),
        phase: 0,
        distortion: 0.88,         // 0.88 (88% overload) -> 0.04 (4% stabilized)
        targetDistortion: 0.88,
        isDampingHeld: false,
        isPointerActive: false,
        pointerX: window.innerWidth * 0.5,
        pointerY: window.innerHeight * 0.5,
        wasStabilized: false,
        pingRings: [],
      };

      // --- Web Audio API Analog Hum Synthesizer (Muted by Default) ---
      let audioCtx = null;
      let oscFundamental = null;
      let oscHarmonic = null;
      let harmonicGain = null;
      let lowpassFilter = null;
      let masterGain = null;
      let isAudioLive = false;

      function initAudioEngine() {
        try {
          const AudioContextClass = window.AudioContext || window.webkitAudioContext;
          if (!AudioContextClass) return;

          audioCtx = new AudioContextClass();

          lowpassFilter = audioCtx.createBiquadFilter();
          lowpassFilter.type = 'lowpass';
          lowpassFilter.frequency.setValueAtTime(340, audioCtx.currentTime);

          masterGain = audioCtx.createGain();
          masterGain.gain.setValueAtTime(0.0001, audioCtx.currentTime);

          // Warm 125 Hz sub-harmonic fundamental (500 Hz / 4)
          oscFundamental = audioCtx.createOscillator();
          oscFundamental.type = 'sine';
          oscFundamental.frequency.setValueAtTime(125.0, audioCtx.currentTime);

          // Soft upper harmonic overtone that fades out when stabilized
          oscHarmonic = audioCtx.createOscillator();
          oscHarmonic.type = 'triangle';
          oscHarmonic.frequency.setValueAtTime(250.0, audioCtx.currentTime);

          harmonicGain = audioCtx.createGain();
          harmonicGain.gain.setValueAtTime(0.35, audioCtx.currentTime);

          oscFundamental.connect(lowpassFilter);
          oscHarmonic.connect(harmonicGain);
          harmonicGain.connect(lowpassFilter);

          lowpassFilter.connect(masterGain);
          masterGain.connect(audioCtx.destination);

          oscFundamental.start();
          oscHarmonic.start();
        } catch (err) {
          console.warn('Web Audio API unavailable:', err);
        }
      }

      function updateAudioTimbre() {
        if (!isAudioLive || !audioCtx || !harmonicGain || !lowpassFilter) return;
        const now = audioCtx.currentTime;
        // As distortion drops, reduce overtone grit and smooth filter cutoff
        const overtoneLevel = Math.max(0.02, state.distortion * 0.42);
        const cutoffFreq = 220 + state.distortion * 260;
        harmonicGain.gain.setTargetAtTime(overtoneLevel, now, 0.08);
        lowpassFilter.frequency.setTargetAtTime(cutoffFreq, now, 0.08);
      }

      function toggleAudio() {
        if (!audioCtx) {
          initAudioEngine();
        }
        if (!audioCtx || !masterGain) return;

        if (audioCtx.state === 'suspended') {
          audioCtx.resume();
        }

        isAudioLive = !isAudioLive;
        const now = audioCtx.currentTime;

        if (isAudioLive) {
          updateAudioTimbre();
          masterGain.gain.setTargetAtTime(0.06, now, 0.08);
          audioToggleBtn.classList.add('is-live');
          audioToggleBtn.setAttribute('aria-pressed', 'true');
          audioLabel.textContent = 'AUDIO: LIVE';
        } else {
          masterGain.gain.setTargetAtTime(0.0001, now, 0.06);
          audioToggleBtn.classList.remove('is-live');
          audioToggleBtn.setAttribute('aria-pressed', 'false');
          audioLabel.textContent = 'AUDIO: MUTED';
        }
      }

      // --- Toast Notification Helper ---
      let toastTimer = null;
      function showToast(message) {
        toastBanner.textContent = message;
        toastBanner.classList.add('visible');
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => {
          toastBanner.classList.remove('visible');
        }, 3000);
      }

      // --- Update UI Telemetry & Visual Theme State ---
      function syncTelemetryUI() {
        const pct = Math.round(state.distortion * 100);
        telemetryDistortion.textContent = `DISTORTION: ${pct}%`;

        const isStabilized = pct <= 18;

        if (isStabilized) {
          telemetryStatus.textContent = 'CORE_RESONANCE_STABILIZED';
          statusPillText.textContent = 'CORE_RESONANCE_STABILIZED';
          rackTitle.textContent = 'Harmonic Limiter Engaged';
          rackHint.textContent = '500.00 Hz phase aligned — release to monitor';

          studioConsole.classList.add('stabilized');
          statusPill.classList.add('stabilized');
          hero500.classList.add('stabilized');
          telemetryStatus.classList.add('stabilized');
          telemetryDistortion.classList.add('stabilized');
          rackIcon.classList.add('stabilized');
          primaryHomeBtn.classList.add('stabilized');
          audioToggleBtn.classList.add('is-stabilized');

          if (!state.wasStabilized) {
            state.wasStabilized = true;
            showToast('CORE_RESONANCE_STABILIZED // 500.00 Hz Phase Locked');
          }
        } else {
          telemetryStatus.textContent = 'ERR_CORE_HARMONIC_OVERLOAD';
          statusPillText.textContent = 'CORE_HARMONIC_OVERLOAD';
          rackTitle.textContent = 'Harmonic Limiter';
          rackHint.textContent = 'Hold button or drag waveform to dampen';

          studioConsole.classList.remove('stabilized');
          statusPill.classList.remove('stabilized');
          hero500.classList.remove('stabilized');
          telemetryStatus.classList.remove('stabilized');
          telemetryDistortion.classList.remove('stabilized');
          rackIcon.classList.remove('stabilized');
          primaryHomeBtn.classList.remove('stabilized');
          audioToggleBtn.classList.remove('is-stabilized');
          state.wasStabilized = false;
        }
      }

      // --- Responsive Canvas Setup ---
      function resizeCanvas() {
        state.width = window.innerWidth;
        state.height = window.innerHeight;
        state.dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.floor(state.width * state.dpr);
        canvas.height = Math.floor(state.height * state.dpr);
        ctx.setTransform(state.dpr, 0, 0, state.dpr, 0, 0);
      }

      /**
       * Computes soft/hard harmonic clipping distortion for a given wave sample.
       */
      function applyHarmonicClipping(rawY, amplitude, distortionAmount, x, phase) {
        if (distortionAmount <= 0.05) return rawY;

        // Overdrive gain pushes peaks into hard clipping rails
        const drive = 1 + distortionAmount * 3.4;
        const driven = rawY * drive;
        const clipRail = amplitude * (1.05 - distortionAmount * 0.42);
        const clipped = Math.max(-clipRail, Math.min(clipRail, driven));

        // High-frequency harmonic ringing spikes on overloaded peaks
        const spikeNoise =
          Math.sin(x * 0.11 + phase * 9.5) *
          Math.cos(x * 0.05 - phase * 6.0) *
          (distortionAmount * distortionAmount * 28);

        return clipped + spikeNoise;
      }

      /**
       * Main Animation Loop
       */
      function renderLoop() {
        const w = state.width;
        const h = state.height;
        const centerY = h * 0.5;

        // Determine target distortion from button hold or canvas pointer interaction
        if (state.isDampingHeld || state.isPointerActive) {
          state.targetDistortion = 0.04;
        } else {
          state.targetDistortion = 0.88;
        }

        // Smooth exponential interpolation
        state.distortion += (state.targetDistortion - state.distortion) * 0.065;
        syncTelemetryUI();
        updateAudioTimbre();

        ctx.clearRect(0, 0, w, h);

        const d = state.distortion;
        const step = w < 640 ? 4 : 3;

        // Interpolate colors between overloaded Amber/Solar Flare and stabilized Cyan/Violet
        const primaryStroke =
          d > 0.35
            ? `rgba(255, ${Math.round(158 - d * 60)}, 0, ${0.75 + d * 0.2})`
            : `rgba(0, 245, 212, 0.9)`;

        const secondaryStroke =
          d > 0.35
            ? `rgba(255, 77, 0, ${0.35 + d * 0.45})`
            : `rgba(138, 43, 226, 0.65)`;

        // 1. Draw Clipping Threshold Rails (Fade out as waveform stabilizes)
        if (d > 0.14) {
          const railOffset = 66 * (1.05 - d * 0.38);
          ctx.save();
          ctx.strokeStyle = `rgba(255, 77, 0, ${d * 0.28})`;
          ctx.lineWidth = 1;
          ctx.setLineDash([8, 8]);

          ctx.beginPath();
          ctx.moveTo(0, centerY - railOffset);
          ctx.lineTo(w, centerY - railOffset);
          ctx.moveTo(0, centerY + railOffset);
          ctx.lineTo(w, centerY + railOffset);
          ctx.stroke();
          ctx.restore();
        }

        // 2. Draw Secondary Electric Violet / Solar Sub-Harmonic Wave
        ctx.save();
        ctx.beginPath();
        ctx.strokeStyle = secondaryStroke;
        ctx.lineWidth = 1.8;
        ctx.shadowColor = d > 0.35 ? '#FF4D00' : '#8A2BE2';
        ctx.shadowBlur = 14;

        for (let x = 0; x <= w; x += step) {
          const normX = x / w;
          const envelope = Math.sin(normX * Math.PI);
          const rawSub = Math.sin(x * 0.008 - state.phase * 1.6 + 1.1) * 58;
          const shapedSub = applyHarmonicClipping(rawSub, 58, d * 0.85, x, state.phase * 1.2);
          const y = centerY + shapedSub * envelope;

          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();

        // 3. Draw Primary 500.00 Hz Core Carrier Wave
        ctx.save();
        ctx.beginPath();
        ctx.strokeStyle = primaryStroke;
        ctx.lineWidth = d > 0.35 ? 2.6 : 3.0;
        ctx.shadowColor = d > 0.35 ? '#FF9E00' : '#00F5D4';
        ctx.shadowBlur = d > 0.35 ? 18 : 24;

        for (let x = 0; x <= w; x += step) {
          const normX = x / w;
          const envelope = Math.sin(normX * Math.PI);

          // Local cursor damping pocket even on passive hover
          const dx = (x - state.pointerX) / w;
          const localCalm = Math.max(0, 1 - Math.abs(dx) * 4.5);
          const effectiveDistortion = Math.max(0.03, d * (1 - localCalm * 0.65));

          const baseAmp = 66;
          const rawWave = Math.sin(x * 0.012 + state.phase * 2.5) * baseAmp;
          const clippedWave = applyHarmonicClipping(
            rawWave,
            baseAmp,
            effectiveDistortion,
            x,
            state.phase
          );

          const y = centerY + clippedWave * envelope;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();

        // 4. Draw Damping Field Aura Around Pointer When Active
        if (state.isPointerActive || state.isDampingHeld) {
          const fieldX = state.isPointerActive ? state.pointerX : w * 0.5;
          const fieldY = state.isPointerActive ? state.pointerY : centerY;

          const grad = ctx.createRadialGradient(fieldX, fieldY, 10, fieldX, fieldY, 150);
          grad.addColorStop(0, 'rgba(0, 245, 212, 0.16)');
          grad.addColorStop(1, 'rgba(0, 245, 212, 0)');

          ctx.save();
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(fieldX, fieldY, 150, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }

        // 5. Expanding Diagnostic Ping Ripples
        for (let i = state.pingRings.length - 1; i >= 0; i--) {
          const ring = state.pingRings[i];
          ctx.save();
          ctx.beginPath();
          ctx.arc(ring.x, ring.y, ring.radius, 0, Math.PI * 2);
          ctx.strokeStyle = `rgba(138, 43, 226, ${ring.alpha})`;
          ctx.lineWidth = 2;
          ctx.stroke();
          ctx.restore();

          ring.radius += 6;
          ring.alpha *= 0.94;
          if (ring.alpha < 0.02) {
            state.pingRings.splice(i, 1);
          }
        }

        state.phase += 0.024 + d * 0.016;
        requestAnimationFrame(renderLoop);
      }

      // --- Event Listeners ---

      // Hold-to-Stabilize Button (Mouse + Touch + Keyboard)
      function startDamping() {
        state.isDampingHeld = true;
        stabilizeBtn.classList.add('active');
        stabilizeBtn.setAttribute('aria-pressed', 'true');
        stabilizeBtnText.textContent = 'Damping Active...';
      }

      function stopDamping() {
        state.isDampingHeld = false;
        stabilizeBtn.classList.remove('active');
        stabilizeBtn.setAttribute('aria-pressed', 'false');
        stabilizeBtnText.textContent = 'Stabilize Core';
      }

      stabilizeBtn.addEventListener('mousedown', startDamping);
      window.addEventListener('mouseup', stopDamping);
      stabilizeBtn.addEventListener('touchstart', (e) => {
        e.preventDefault();
        startDamping();
      });
      window.addEventListener('touchend', stopDamping);

      // Keyboard accessibility for Stabilize Core button
      stabilizeBtn.addEventListener('keydown', (e) => {
        if (e.code === 'Space' || e.code === 'Enter') {
          startDamping();
        }
      });
      stabilizeBtn.addEventListener('keyup', (e) => {
        if (e.code === 'Space' || e.code === 'Enter') {
          stopDamping();
        }
      });

      // Canvas Pointer Damping Field
      canvas.addEventListener('mousedown', (e) => {
        state.isPointerActive = true;
        state.pointerX = e.clientX;
        state.pointerY = e.clientY;
      });

      window.addEventListener('mousemove', (e) => {
        state.pointerX = e.clientX;
        state.pointerY = e.clientY;
      });

      window.addEventListener('mouseup', () => {
        state.isPointerActive = false;
      });

      canvas.addEventListener(
        'touchstart',
        (e) => {
          if (e.touches.length > 0) {
            state.isPointerActive = true;
            state.pointerX = e.touches[0].clientX;
            state.pointerY = e.touches[0].clientY;
          }
        },
        { passive: true }
      );

      canvas.addEventListener(
        'touchmove',
        (e) => {
          if (e.touches.length > 0) {
            state.pointerX = e.touches[0].clientX;
            state.pointerY = e.touches[0].clientY;
          }
        },
        { passive: true }
      );

      window.addEventListener('touchend', () => {
        state.isPointerActive = false;
      });

      // Re-ping Server Core Diagnostic Action
      repingBtn.addEventListener('click', () => {
        const newTrace = generateTraceId();
        traceIdDisplay.textContent = newTrace;
        state.pingRings.push({
          x: state.width * 0.5,
          y: state.height * 0.5,
          radius: 16,
          alpha: 0.9,
        });
        showToast(`DIAGNOSTIC_PING // Trace ${newTrace} logged — Core fault persists`);
      });

      // Audio Toggle
      audioToggleBtn.addEventListener('click', toggleAudio);

      // Resize Handler
      window.addEventListener('resize', resizeCanvas);

      // Boot on Window Load
      window.onload = function () {
        resizeCanvas();
        renderLoop();
      };
    })();