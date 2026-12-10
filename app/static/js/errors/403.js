  /**
     * Resonance 403 Phase-Locked Acoustic Barrier Visualizer & Audio Synthesizer
     * - Incoming 403.00 Hz cyan acoustic waves propagate from the left and collide
     *   with a central cryptographic phase-inversion barrier (#F43F5E / #8B5CF6).
     * - Reflected harmonics scatter backwards while damped, phase-inverted ripples
     *   attenuate behind the shield.
     * - Clicking on the canvas or clicking "Test Phase Key" sends an authentication
     *   ping pulse across the barrier, triggering a visual deflection wave,
     *   updating telemetry diagnostics, and emitting a subtle muted sub-pulse if audio is active.
     */
    (function () {
      // --- DOM References ---
      const canvas = document.getElementById('barrierCanvas');
      const ctx = canvas.getContext('2d');
      const glassCard = document.getElementById('glassCard');
      const hero403 = document.getElementById('hero403');
      const telemetryPrimary = document.getElementById('telemetryPrimary');
      const telemetryClearance = document.getElementById('telemetryClearance');
      const pingStatusSubtext = document.getElementById('pingStatusSubtext');
      const targetPathDisplay = document.getElementById('targetPathDisplay');
      const toastBanner = document.getElementById('toastBanner');

      const pingClearanceBtn = document.getElementById('pingClearanceBtn');
      const homeBtn = document.getElementById('homeBtn');

      const audioToggleBtn = document.getElementById('audioToggleBtn');
      const audioIndicatorDot = document.getElementById('audioIndicatorDot');
      const audioIconMuted = document.getElementById('audioIconMuted');
      const audioIconActive = document.getElementById('audioIconActive');
      const audioBtnLabel = document.getElementById('audioBtnLabel');

      // --- Resolve Target Path (Flask Jinja2 or Browser Location Fallback) ---
      (function resolveTargetPath() {
        try {
          const ctxEl = document.getElementById('flaskContext');
          const parsed = ctxEl ? JSON.parse(ctxEl.textContent) : {};
          const jinjaPath = (parsed.requestPath || '').trim();
          // Ignore unrendered Jinja template literal if opened as raw static HTML
          if (jinjaPath && !jinjaPath.includes('{{')) {
            targetPathDisplay.textContent = jinjaPath;
            return;
          }
        } catch (e) {
          // Fallback to window.location.pathname
        }
        const currentPath = window.location.pathname;
        targetPathDisplay.textContent =
          currentPath && currentPath !== '/' && !currentPath.endsWith('403.html')
            ? currentPath
            : '/restricted/channel';
      })();

      // --- Visualizer Physics State ---
      const state = {
        width: window.innerWidth,
        height: window.innerHeight,
        dpr: Math.min(window.devicePixelRatio || 1, 2),
        phase: 0,
        pointerX: window.innerWidth * 0.5,
        pointerY: window.innerHeight * 0.5,
        barrierEnergy: 0, // 0 to 1 impulse when pinged
        pulses: [],       // Active shield ripple rings { y, radius, alpha }
        pingCount: 0,
      };

      // --- Web Audio API Synthesizer (Muted by Default) ---
      let audioCtx = null;
      let subHumOsc = null;
      let masterGain = null;
      let isAudioEnabled = false;

      /**
       * Initializes a subtle low sub-bass hum on user interaction.
       */
      function initAudioEngine() {
        try {
          const AudioContextClass = window.AudioContext || window.webkitAudioContext;
          if (!AudioContextClass) return;

          audioCtx = new AudioContextClass();

          const lowpass = audioCtx.createBiquadFilter();
          lowpass.type = 'lowpass';
          lowpass.frequency.setValueAtTime(180, audioCtx.currentTime);

          masterGain = audioCtx.createGain();
          masterGain.gain.setValueAtTime(0.0001, audioCtx.currentTime);

          // Low 67.16 Hz sub-octave of 403 Hz (403 / 6)
          subHumOsc = audioCtx.createOscillator();
          subHumOsc.type = 'sine';
          subHumOsc.frequency.setValueAtTime(67.16, audioCtx.currentTime);

          subHumOsc.connect(lowpass);
          lowpass.connect(masterGain);
          masterGain.connect(audioCtx.destination);

          subHumOsc.start();
        } catch (err) {
          console.warn('Web Audio API unavailable:', err);
        }
      }

      /**
       * Emits a muted, warm cryptographic rejection pulse when audio is enabled.
       */
      function playBarrierRejectionTone() {
        if (!isAudioEnabled || !audioCtx) return;
        try {
          const now = audioCtx.currentTime;
          const osc = audioCtx.createOscillator();
          const pulseGain = audioCtx.createGain();
          const filter = audioCtx.createBiquadFilter();

          filter.type = 'lowpass';
          filter.frequency.setValueAtTime(420, now);

          // Subtle descending minor-second tension interval
          osc.type = 'triangle';
          osc.frequency.setValueAtTime(201.5, now);
          osc.frequency.exponentialRampToValueAtTime(134.3, now + 0.28);

          pulseGain.gain.setValueAtTime(0.0001, now);
          pulseGain.gain.linearRampToValueAtTime(0.06, now + 0.02);
          pulseGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.32);

          osc.connect(filter);
          filter.connect(pulseGain);
          pulseGain.connect(audioCtx.destination);

          osc.start(now);
          osc.stop(now + 0.34);
        } catch (err) {
          // Safe fallback
        }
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
          masterGain.gain.setTargetAtTime(0.055, now, 0.08);
          audioToggleBtn.setAttribute('aria-pressed', 'true');
          audioIndicatorDot.classList.replace('bg-slate-500', 'bg-crimsonGlow');
          audioIndicatorDot.classList.add('animate-ping');
          audioIconMuted.classList.add('hidden');
          audioIconActive.classList.remove('hidden');
          audioBtnLabel.textContent = 'AUDIO: LIVE';
          audioBtnLabel.classList.add('text-crimsonGlow');
          playBarrierRejectionTone();
        } else {
          masterGain.gain.setTargetAtTime(0.0001, now, 0.06);
          audioToggleBtn.setAttribute('aria-pressed', 'false');
          audioIndicatorDot.classList.replace('bg-crimsonGlow', 'bg-slate-500');
          audioIndicatorDot.classList.remove('animate-ping');
          audioIconMuted.classList.remove('hidden');
          audioIconActive.classList.add('hidden');
          audioBtnLabel.textContent = 'AUDIO: MUTED';
          audioBtnLabel.classList.remove('text-crimsonGlow');
        }
      }

      // --- Toast Notification Helper ---
      let toastTimer = null;
      function showToast(msg) {
        toastBanner.textContent = msg;
        toastBanner.classList.remove('opacity-0', 'translate-y-2');
        toastBanner.classList.add('opacity-100', 'translate-y-0');

        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => {
          toastBanner.classList.remove('opacity-100', 'translate-y-0');
          toastBanner.classList.add('opacity-0', 'translate-y-2');
        }, 2800);
      }

      // --- Trigger Clearance Ping / Shield Deflection ---
      let telemetryResetTimer = null;
      function triggerClearancePing(impactY) {
        state.pingCount += 1;
        state.barrierEnergy = 1.0;

        const yPos = typeof impactY === 'number' ? impactY : state.height * 0.5;
        state.pulses.push({
          y: yPos,
          radius: 8,
          alpha: 0.95,
        });

        // Visual feedback on card & 403 numeral
        hero403.classList.add('shield-pulse');
        glassCard.classList.remove('deflect-shake');
        void glassCard.offsetWidth; // Reflow to restart animation
        glassCard.classList.add('deflect-shake');

        // Update telemetry readout briefly
        telemetryPrimary.textContent = 'KEY_HANDSHAKE_FAILED';
        telemetryClearance.textContent = 'INSUFFICIENT_PRIVILEGES';
        pingStatusSubtext.textContent = `Ping #${state.pingCount}: Phase key rejected by perimeter`;
        pingStatusSubtext.classList.replace('text-slate-400', 'text-amberGlow');

        showToast('KEY_HANDSHAKE_FAILED // INSUFFICIENT_PRIVILEGES');
        playBarrierRejectionTone();

        clearTimeout(telemetryResetTimer);
        telemetryResetTimer = setTimeout(() => {
          hero403.classList.remove('shield-pulse');
          telemetryPrimary.textContent = 'ERR_PHASE_LOCKED';
          telemetryClearance.textContent = 'CLEARANCE: DENIED';
          pingStatusSubtext.textContent = 'Tap shield or test handshake key';
          pingStatusSubtext.classList.replace('text-amberGlow', 'text-slate-400');
        }, 2600);
      }

      // --- Responsive Canvas Resize ---
      function resizeCanvas() {
        state.width = window.innerWidth;
        state.height = window.innerHeight;
        state.dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.floor(state.width * state.dpr);
        canvas.height = Math.floor(state.height * state.dpr);
        ctx.setTransform(state.dpr, 0, 0, state.dpr, 0, 0);
      }

      // --- Canvas Rendering Loop ---
      function renderLoop() {
        const w = state.width;
        const h = state.height;
        const centerY = h * 0.5;
        const barrierX = w * 0.5;

        ctx.clearRect(0, 0, w, h);

        // Decay barrier impact energy smoothly
        state.barrierEnergy *= 0.93;

        const step = w < 640 ? 5 : 3;

        // 1. Incoming Cyan Acoustic Wave (Left Side -> Hits Barrier at Center)
        ctx.save();
        ctx.beginPath();
        ctx.strokeStyle = 'rgba(6, 182, 212, 0.85)';
        ctx.lineWidth = 2.4;
        ctx.shadowColor = '#06B6D4';
        ctx.shadowBlur = 16;

        for (let x = 0; x <= barrierX; x += step) {
          const progress = x / barrierX; // 0 at left edge, 1 at barrier
          const envelope = Math.sin(progress * Math.PI * 0.85);
          const compression = 1 + Math.pow(progress, 2) * (0.28 + state.barrierEnergy * 0.45);
          const y =
            centerY +
            Math.sin(x * 0.014 - state.phase * 2.4) * 52 * envelope * compression;

          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();

        // 2. Reflected & Scattered Harmonics (Bouncing Back Left from Barrier)
        ctx.save();
        ctx.beginPath();
        ctx.strokeStyle = `rgba(139, 92, 246, ${0.42 + state.barrierEnergy * 0.4})`;
        ctx.lineWidth = 1.6;
        ctx.shadowColor = '#8B5CF6';
        ctx.shadowBlur = 14;

        for (let x = 0; x <= barrierX; x += step) {
          const progress = x / barrierX;
          const scatterJitter =
            Math.sin(x * 0.08 + state.phase * 6.5) *
            Math.pow(progress, 2) *
            (10 + state.barrierEnergy * 24);
          const y =
            centerY +
            Math.sin(x * 0.022 + state.phase * 3.1) * 34 * progress +
            scatterJitter;

          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();

        // 3. Damped / Phase-Inverted Wave Behind Barrier (Right Side Attenuating)
        ctx.save();
        ctx.beginPath();
        ctx.strokeStyle = 'rgba(244, 63, 94, 0.32)';
        ctx.lineWidth = 1.4;
        ctx.setLineDash([6, 6]);

        for (let x = barrierX; x <= w; x += step) {
          const dist = (x - barrierX) / (w - barrierX); // 0 at barrier, 1 at right edge
          const damping = Math.exp(-dist * 4.5);
          // Phase inverted (-Math.sin)
          const y =
            centerY -
            Math.sin((x - barrierX) * 0.014 - state.phase * 2.4) * 36 * damping;

          if (x === barrierX) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();

        // 4. Vertical Cryptographic Phase-Inversion Firewall Shield
        const shieldGlow = 18 + state.barrierEnergy * 28;
        const grad = ctx.createLinearGradient(0, 0, 0, h);
        grad.addColorStop(0, 'rgba(139, 92, 246, 0)');
        grad.addColorStop(0.25, 'rgba(139, 92, 246, 0.45)');
        grad.addColorStop(0.5, `rgba(244, 63, 94, ${0.75 + state.barrierEnergy * 0.25})`);
        grad.addColorStop(0.75, 'rgba(245, 158, 11, 0.45)');
        grad.addColorStop(1, 'rgba(139, 92, 246, 0)');

        ctx.save();
        ctx.strokeStyle = grad;
        ctx.lineWidth = 2 + state.barrierEnergy * 2.5;
        ctx.shadowColor = '#F43F5E';
        ctx.shadowBlur = shieldGlow;

        ctx.beginPath();
        for (let y = 0; y <= h; y += 6) {
          const ripple =
            Math.sin(y * 0.03 + state.phase * 4) * (1.5 + state.barrierEnergy * 6);
          if (y === 0) ctx.moveTo(barrierX + ripple, y);
          else ctx.lineTo(barrierX + ripple, y);
        }
        ctx.stroke();

        // Subtle Hex/Node Ticks along the Phase Barrier
        ctx.fillStyle = `rgba(244, 63, 94, ${0.45 + state.barrierEnergy * 0.45})`;
        for (let y = 60; y < h - 40; y += 48) {
          ctx.fillRect(barrierX - 4, y, 8, 1.5);
        }
        ctx.restore();

        // 5. Expanding Rejection Pulse Rings on Barrier Impact
        for (let i = state.pulses.length - 1; i >= 0; i--) {
          const p = state.pulses[i];
          ctx.save();
          ctx.beginPath();
          ctx.arc(barrierX, p.y, p.radius, 0, Math.PI * 2);
          ctx.strokeStyle = `rgba(244, 63, 94, ${p.alpha})`;
          ctx.lineWidth = 2;
          ctx.shadowColor = '#F43F5E';
          ctx.shadowBlur = 15;
          ctx.stroke();
          ctx.restore();

          p.radius += 5.5;
          p.alpha *= 0.94;
          if (p.alpha < 0.02) {
            state.pulses.splice(i, 1);
          }
        }

        state.phase += 0.025;
        requestAnimationFrame(renderLoop);
      }

      // --- Event Listeners ---
      pingClearanceBtn.addEventListener('click', () => {
        triggerClearancePing(state.height * 0.5);
      });

      audioToggleBtn.addEventListener('click', toggleAudio);

      // Clicking or tapping anywhere on the background canvas sends a barrier ping
      canvas.addEventListener('click', (e) => {
        triggerClearancePing(e.clientY);
      });

      canvas.addEventListener(
        'touchstart',
        (e) => {
          if (e.touches.length > 0) {
            triggerClearancePing(e.touches[0].clientY);
          }
        },
        { passive: true }
      );

      // Primary CTA ripple effect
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

      window.addEventListener('resize', resizeCanvas);

      window.onload = function () {
        resizeCanvas();
        renderLoop();
      };
    })();