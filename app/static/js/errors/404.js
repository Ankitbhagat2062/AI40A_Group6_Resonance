    /**
     * Resonance 404 Interactive Acoustic Visualizer & Harmonic Synthesizer
     * - Renders multi-layered interference waves on a responsive HTML5 Canvas.
     * - Users can tune the frequency slider or interact directly with the canvas
     *   to synchronize the fractured 404 waveform into 440 Hz concert pitch resonance.
     * - Optional Web Audio API synthesizer generates a subtle warm harmonic chord
     *   that tunes in real time as the user approaches resonance.
     */
    (function () {
      // --- DOM Elements ---
      const canvas = document.getElementById('resonanceCanvas');
      const ctx = canvas.getContext('2d');
      const slider = document.getElementById('frequencySlider');
      const telemetryCode = document.getElementById('telemetryCode');
      const telemetryFreq = document.getElementById('telemetryFreq');
      const telemetrySignal = document.getElementById('telemetrySignal');
      const hero404 = document.getElementById('hero404');
      const headlineText = document.getElementById('headlineText');
      const statusBadgeText = document.getElementById('statusBadgeText');
      const statusPulse = document.getElementById('statusPulse');
      const tunerHint = document.getElementById('tunerHint');
      const glassCard = document.getElementById('glassCard');
      const toastBanner = document.getElementById('toastBanner');

      const audioToggleBtn = document.getElementById('audioToggleBtn');
      const audioIndicatorDot = document.getElementById('audioIndicatorDot');
      const audioIconMuted = document.getElementById('audioIconMuted');
      const audioIconActive = document.getElementById('audioIconActive');
      const audioBtnLabel = document.getElementById('audioBtnLabel');

      const homeBtn = document.getElementById('homeBtn');
      const backBtn = document.getElementById('backBtn');

      // --- Acoustic Physics State ---
      const TARGET_FREQ = 440.0; // Concert A4 resonance target
      const MAX_DETUNE = 60.0;   // Max Hz deviation from 440 Hz
      const state = {
        frequency: 404.0,
        signalStrength: 0,       // 0 to 100%
        phase: 0,
        pointerX: 0.5,
        pointerY: 0.5,
        isDraggingCanvas: false,
        wasLocked: false,
        width: window.innerWidth,
        height: window.innerHeight,
        dpr: Math.min(window.devicePixelRatio || 1, 2),
      };

      // --- Web Audio API Synthesizer State (Muted by default) ---
      let audioCtx = null;
      let oscCarrier = null;
      let oscDetuned = null;
      let masterGain = null;
      let isAudioEnabled = false;

      /**
       * Initializes Web Audio API oscillators on explicit user gesture.
       */
      function initAudioEngine() {
        try {
          const AudioContextClass = window.AudioContext || window.webkitAudioContext;
          if (!AudioContextClass) return;

          audioCtx = new AudioContextClass();

          // Warm lowpass filter to keep tone soothing and non-piercing
          const filter = audioCtx.createBiquadFilter();
          filter.type = 'lowpass';
          filter.frequency.setValueAtTime(950, audioCtx.currentTime);

          masterGain = audioCtx.createGain();
          masterGain.gain.setValueAtTime(0.0001, audioCtx.currentTime);

          // Reference carrier wave (440 Hz)
          oscCarrier = audioCtx.createOscillator();
          oscCarrier.type = 'sine';
          oscCarrier.frequency.setValueAtTime(TARGET_FREQ, audioCtx.currentTime);

          // User-controlled detuned wave
          oscDetuned = audioCtx.createOscillator();
          oscDetuned.type = 'triangle';
          oscDetuned.frequency.setValueAtTime(state.frequency, audioCtx.currentTime);

          const subGain = audioCtx.createGain();
          subGain.gain.setValueAtTime(0.45, audioCtx.currentTime);

          oscCarrier.connect(filter);
          oscDetuned.connect(subGain);
          subGain.connect(filter);

          filter.connect(masterGain);
          masterGain.connect(audioCtx.destination);

          oscCarrier.start();
          oscDetuned.start();
        } catch (err) {
          console.warn('Web Audio API unavailable:', err);
        }
      }

      /**
       * Smoothly updates audio frequency and volume when enabled.
       */
      function syncAudioFrequency() {
        if (!isAudioEnabled || !audioCtx || !oscDetuned) return;
        const now = audioCtx.currentTime;
        oscDetuned.frequency.setTargetAtTime(state.frequency, now, 0.04);
      }

      /**
       * Toggles audio mute/unmute cleanly.
       */
      function toggleAudio() {
        if (!audioCtx) {
          initAudioEngine();
        }
        if (!audioCtx || !masterGain) return;

        if (audioCtx.state === 'suspended') {
          audioCtx.resume();
        }

        isAudioEnabled = !isAudioEnabled;
        const now = audioCtx.currentTime;

        if (isAudioEnabled) {
          syncAudioFrequency();
          masterGain.gain.setTargetAtTime(0.065, now, 0.08);
          audioToggleBtn.setAttribute('aria-pressed', 'true');
          audioIndicatorDot.classList.replace('bg-slate-500', 'bg-cyanGlow');
          audioIndicatorDot.classList.add('animate-ping');
          audioIconMuted.classList.add('hidden');
          audioIconActive.classList.remove('hidden');
          audioBtnLabel.textContent = 'AUDIO: LIVE';
          audioBtnLabel.classList.add('text-cyanGlow');
        } else {
          masterGain.gain.setTargetAtTime(0.0001, now, 0.06);
          audioToggleBtn.setAttribute('aria-pressed', 'false');
          audioIndicatorDot.classList.replace('bg-cyanGlow', 'bg-slate-500');
          audioIndicatorDot.classList.remove('animate-ping');
          audioIconMuted.classList.remove('hidden');
          audioIconActive.classList.add('hidden');
          audioBtnLabel.textContent = 'AUDIO: MUTED';
          audioBtnLabel.classList.remove('text-cyanGlow');
        }
      }

      /**
       * Shows a non-intrusive toast message.
       */
      let toastTimeout = null;
      function showToast(message) {
        toastBanner.textContent = message;
        toastBanner.classList.remove('opacity-0', 'translate-y-2');
        toastBanner.classList.add('opacity-100', 'translate-y-0');

        clearTimeout(toastTimeout);
        toastTimeout = setTimeout(() => {
          toastBanner.classList.remove('opacity-100', 'translate-y-0');
          toastBanner.classList.add('opacity-0', 'translate-y-2');
        }, 2800);
      }

      /**
       * Recalculates signal lock percentage and updates UI telemetry readouts.
       */
      function updateFrequencyState(newFreq) {
        state.frequency = Math.max(380, Math.min(500, Number(newFreq)));
        slider.value = state.frequency;

        const diff = Math.abs(state.frequency - TARGET_FREQ);
        // 404 Hz maps to ~0% signal, 440 Hz maps to 100% signal
        const normalized = Math.max(0, 1 - diff / 36.0);
        state.signalStrength = Math.round(Math.pow(normalized, 1.35) * 100);

        // Update telemetry text
        telemetryFreq.textContent = `${state.frequency.toFixed(2)} Hz`;
        telemetrySignal.textContent = `SIGNAL: ${state.signalStrength}%`;

        const isLocked = diff <= 1.5;

        if (isLocked) {
          telemetryCode.textContent = 'HARMONIC_LOCK_SYNCED';
          telemetryCode.classList.replace('text-violetGlow', 'text-cyanGlow');
          statusBadgeText.textContent = 'Resonance Synchronized';
          statusBadgeText.classList.replace('text-violetGlow', 'text-cyanGlow');
          statusPulse.classList.replace('bg-violetGlow', 'bg-cyanGlow');
          hero404.classList.add('in-resonance');
          glassCard.classList.add('border-cyanGlow/40');
          tunerHint.textContent = '440.00 Hz Harmonic Lock Active';
          tunerHint.classList.add('text-cyanGlow');

          if (!state.wasLocked) {
            state.wasLocked = true;
            showToast('Harmonic Lock Achieved — 440.00 Hz Resonance');
          }
        } else {
          state.wasLocked = false;
          telemetryCode.textContent =
            state.signalStrength > 65 ? 'APPROACHING_RESONANCE' : 'ERR_FREQUENCY_MISMATCH';
          telemetryCode.classList.replace('text-cyanGlow', 'text-violetGlow');
          statusBadgeText.textContent =
            state.signalStrength > 65 ? 'Calibrating Phase...' : 'Phase Desynchronized';
          statusBadgeText.classList.replace('text-cyanGlow', 'text-violetGlow');
          statusPulse.classList.replace('bg-cyanGlow', 'bg-violetGlow');
          hero404.classList.remove('in-resonance');
          glassCard.classList.remove('border-cyanGlow/40');
          tunerHint.textContent = 'Drag slider or move cursor to align waves';
          tunerHint.classList.remove('text-cyanGlow');
        }

        syncAudioFrequency();
      }

      // --- Responsive Canvas Sizing ---
      function resizeCanvas() {
        state.width = window.innerWidth;
        state.height = window.innerHeight;
        state.dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.floor(state.width * state.dpr);
        canvas.height = Math.floor(state.height * state.dpr);
        ctx.setTransform(state.dpr, 0, 0, state.dpr, 0, 0);
      }

      /**
       * Renders a single acoustic wave strand across the viewport.
       */
      function drawWaveStrand(options) {
        const {
          amplitude,
          wavelength,
          speed,
          color,
          lineWidth,
          jitter,
          phaseOffset,
          glowBlur,
        } = options;

        const centerY = state.height * 0.5;
        ctx.save();
        ctx.beginPath();
        ctx.strokeStyle = color;
        ctx.lineWidth = lineWidth;
        ctx.shadowColor = color;
        ctx.shadowBlur = glowBlur;

        const step = state.width < 640 ? 6 : 4;
        for (let x = 0; x <= state.width + step; x += step) {
          // Envelope tapers smoothly at screen edges
          const normX = x / state.width;
          const edgeEnvelope = Math.sin(normX * Math.PI);

          // Pointer proximity boost
          const distToPointer = Math.abs(normX - state.pointerX);
          const pointerBoost = Math.max(0, 1 - distToPointer * 2.5) * 24;

          // Fractured static noise when out of tune
          const staticNoise =
            jitter > 0
              ? Math.sin(x * 0.09 + state.phase * 7.5) *
                Math.cos(x * 0.04 - state.phase * 4.2) *
                jitter
              : 0;

          const y =
            centerY +
            Math.sin(x * wavelength + state.phase * speed + phaseOffset) *
              (amplitude + pointerBoost) *
              edgeEnvelope +
            staticNoise * edgeEnvelope;

          if (x === 0) {
            ctx.moveTo(x, y);
          } else {
            ctx.lineTo(x, y);
          }
        }

        ctx.stroke();
        ctx.restore();
      }

      /**
       * Main animation loop rendering carrier, detuned interference, and harmonic harmonics.
       */
      function renderLoop() {
        ctx.clearRect(0, 0, state.width, state.height);

        const detuneRatio = Math.min(1, Math.abs(state.frequency - TARGET_FREQ) / 36.0);
        const harmonyRatio = 1 - detuneRatio;

        // 1. Subtle background harmonic aura wave
        drawWaveStrand({
          amplitude: 68 + harmonyRatio * 22,
          wavelength: 0.006,
          speed: 1.2,
          color: 'rgba(123, 44, 191, 0.28)',
          lineWidth: 1.5,
          jitter: detuneRatio * 8,
          phaseOffset: 0.8,
          glowBlur: 12,
        });

        // 2. Reference 440 Hz Target Carrier Wave (Electric Violet)
        drawWaveStrand({
          amplitude: 52,
          wavelength: 0.011,
          speed: 2.0,
          color: 'rgba(157, 78, 221, 0.72)',
          lineWidth: 2.2,
          jitter: 0,
          phaseOffset: 0,
          glowBlur: 16,
        });

        // 3. Active Tunable Wave (Neon Cyan — syncs phase & wavelength with carrier at 440 Hz)
        const freqRatio = state.frequency / TARGET_FREQ;
        const phaseDrift = detuneRatio * Math.sin(state.phase * 1.4) * 2.4;

        drawWaveStrand({
          amplitude: 52 + detuneRatio * 14,
          wavelength: 0.011 * freqRatio,
          speed: 2.0 * freqRatio,
          color: harmonyRatio > 0.92 ? '#00F5D4' : 'rgba(0, 245, 212, 0.85)',
          lineWidth: harmonyRatio > 0.92 ? 3.2 : 2.4,
          jitter: detuneRatio * 18,
          phaseOffset: phaseDrift,
          glowBlur: harmonyRatio > 0.92 ? 26 : 16,
        });

        // 4. Secondary Interference Ripple (Visible when desynchronized)
        if (detuneRatio > 0.06) {
          drawWaveStrand({
            amplitude: 30 * detuneRatio,
            wavelength: 0.023,
            speed: -2.8,
            color: `rgba(0, 245, 212, ${0.28 * detuneRatio})`,
            lineWidth: 1.2,
            jitter: detuneRatio * 22,
            phaseOffset: 2.1,
            glowBlur: 8,
          });
        }

        state.phase += 0.024;
        requestAnimationFrame(renderLoop);
      }

      // --- Event Listeners ---

      // Slider input
      slider.addEventListener('input', (e) => {
        updateFrequencyState(e.target.value);
      });

      // Audio toggle button
      audioToggleBtn.addEventListener('click', toggleAudio);

      // Canvas pointer & touch interactions (drag horizontally to tune frequency)
      function handlePointerMove(clientX, clientY) {
        state.pointerX = Math.max(0, Math.min(1, clientX / state.width));
        state.pointerY = Math.max(0, Math.min(1, clientY / state.height));

        if (state.isDraggingCanvas) {
          const mappedFreq = 380 + state.pointerX * 120;
          updateFrequencyState(mappedFreq.toFixed(1));
        }
      }

      canvas.addEventListener('mousedown', (e) => {
        state.isDraggingCanvas = true;
        handlePointerMove(e.clientX, e.clientY);
      });

      window.addEventListener('mousemove', (e) => {
        handlePointerMove(e.clientX, e.clientY);
      });

      window.addEventListener('mouseup', () => {
        state.isDraggingCanvas = false;
      });

      canvas.addEventListener(
        'touchstart',
        (e) => {
          if (e.touches.length > 0) {
            state.isDraggingCanvas = true;
            handlePointerMove(e.touches[0].clientX, e.touches[0].clientY);
          }
        },
        { passive: true }
      );

      canvas.addEventListener(
        'touchmove',
        (e) => {
          if (e.touches.length > 0) {
            handlePointerMove(e.touches[0].clientX, e.touches[0].clientY);
          }
        },
        { passive: true }
      );

      window.addEventListener('touchend', () => {
        state.isDraggingCanvas = false;
      });

      // Ripple effect on Primary CTA
      homeBtn.addEventListener('click', function (e) {
        const rect = this.getBoundingClientRect();
        const ripple = document.createElement('span');
        const diameter = Math.max(rect.width, rect.height);
        ripple.style.width = ripple.style.height = `${diameter}px`;
        ripple.style.left = `${e.clientX - rect.left - diameter / 2}px`;
        ripple.style.top = `${e.clientY - rect.top - diameter / 2}px`;
        ripple.classList.add('ripple-effect');
        this.appendChild(ripple);
        setTimeout(() => ripple.remove(), 600);
      });

      // Secondary CTA: Go Back safely
      backBtn.addEventListener('click', () => {
        if (window.history.length > 1) {
          window.history.back();
        } else {
          showToast('No previous signal history — returning to Home');
          setTimeout(() => {
            window.location.href = '/';
          }, 900);
        }
      });

      // Resize handler
      window.addEventListener('resize', resizeCanvas);

      // Initialize on load
      window.onload = function () {
        resizeCanvas();
        updateFrequencyState(404.0);
        renderLoop();
      };
    })();