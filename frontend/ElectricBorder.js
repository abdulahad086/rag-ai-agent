class ElectricBorder {
    constructor(element, options = {}) {
        if (!element) return console.error('ElectricBorder: Element not found');
        console.log('ElectricBorder: Initializing with options:', options);
        this.container = element;

        this.options = {
            color: options.color || '#34eb8f',
            speed: options.speed || 1,
            chaos: options.chaos || 0.12,
            borderRadius: options.borderRadius || 24,
            ...options
        };

        this.setupCanvas();
        this.setupStyles();
        this.time = 0;
        this.lastFrameTime = 0;

        this.resizeObserver = new ResizeObserver(() => this.updateSize());
        this.resizeObserver.observe(this.container);

        this.updateSize();
        this.startAnimation();
    }

    setupCanvas() {
        this.canvasContainer = document.createElement('div');
        this.canvasContainer.className = 'eb-canvas-container';

        this.canvas = document.createElement('canvas');
        this.canvas.className = 'eb-canvas';
        this.ctx = this.canvas.getContext('2d');

        this.canvasContainer.appendChild(this.canvas);
        this.container.prepend(this.canvasContainer);

        this.glowLayers = document.createElement('div');
        this.glowLayers.className = 'eb-layers';
        this.glowLayers.innerHTML = `
      <div class="eb-glow-1"></div>
      <div class="eb-glow-2"></div>
      <div class="eb-background-glow"></div>
    `;
        this.container.prepend(this.glowLayers);
    }

    setupStyles() {
        this.container.classList.add('electric-border');
        this.container.style.setProperty('--electric-border-color', this.options.color);
        this.container.style.borderRadius = `${this.options.borderRadius}px`;
    }

    updateSize() {
        const borderOffset = 60;
        const rect = this.container.getBoundingClientRect();
        this.width = rect.width + borderOffset * 2;
        this.height = rect.height + borderOffset * 2;

        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        this.canvas.width = this.width * dpr;
        this.canvas.height = this.height * dpr;
        this.canvas.style.width = `${this.width}px`;
        this.canvas.style.height = `${this.height}px`;
        this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    random(x) {
        return (Math.sin(x * 12.9898) * 43758.5453) % 1;
    }

    noise2D(x, y) {
        const i = Math.floor(x);
        const j = Math.floor(y);
        const fx = x - i;
        const fy = y - j;

        const a = this.random(i + j * 57);
        const b = this.random(i + 1 + j * 57);
        const c = this.random(i + (j + 1) * 57);
        const d = this.random(i + 1 + (j + 1) * 57);

        const ux = fx * fx * (3.0 - 2.0 * fx);
        const uy = fy * fy * (3.0 - 2.0 * fy);

        return a * (1 - ux) * (1 - uy) + b * ux * (1 - uy) + c * (1 - ux) * uy + d * ux * uy;
    }

    octavedNoise(x, octaves, lacunarity, gain, baseAmplitude, baseFrequency, time, seed, baseFlatness) {
        let y = 0;
        let amplitude = baseAmplitude;
        let frequency = baseFrequency;

        for (let i = 0; i < octaves; i++) {
            let octaveAmplitude = amplitude;
            if (i === 0) octaveAmplitude *= baseFlatness;
            y += octaveAmplitude * this.noise2D(frequency * x + seed * 100, time * frequency * 0.3);
            frequency *= lacunarity;
            amplitude *= gain;
        }
        return y;
    }

    getCornerPoint(centerX, centerY, radius, startAngle, arcLength, progress) {
        const angle = startAngle + progress * arcLength;
        return {
            x: centerX + radius * Math.cos(angle),
            y: centerY + radius * Math.sin(angle)
        };
    }

    getRoundedRectPoint(t, left, top, width, height, radius) {
        const straightWidth = width - 2 * radius;
        const straightHeight = height - 2 * radius;
        const cornerArc = (Math.PI * radius) / 2;
        const totalPerimeter = 2 * straightWidth + 2 * straightHeight + 4 * cornerArc;
        const distance = t * totalPerimeter;

        let accumulated = 0;

        if (distance <= accumulated + straightWidth) {
            return { x: left + radius + ((distance - accumulated) / straightWidth) * straightWidth, y: top };
        }
        accumulated += straightWidth;

        if (distance <= accumulated + cornerArc) {
            return this.getCornerPoint(left + width - radius, top + radius, radius, -Math.PI / 2, Math.PI / 2, (distance - accumulated) / cornerArc);
        }
        accumulated += cornerArc;

        if (distance <= accumulated + straightHeight) {
            return { x: left + width, y: top + radius + ((distance - accumulated) / straightHeight) * straightHeight };
        }
        accumulated += straightHeight;

        if (distance <= accumulated + cornerArc) {
            return this.getCornerPoint(left + width - radius, top + height - radius, radius, 0, Math.PI / 2, (distance - accumulated) / cornerArc);
        }
        accumulated += cornerArc;

        if (distance <= accumulated + straightWidth) {
            return { x: left + width - radius - ((distance - accumulated) / straightWidth) * straightWidth, y: top + height };
        }
        accumulated += straightWidth;

        if (distance <= accumulated + cornerArc) {
            return this.getCornerPoint(left + radius, top + height - radius, radius, Math.PI / 2, Math.PI / 2, (distance - accumulated) / cornerArc);
        }
        accumulated += cornerArc;

        if (distance <= accumulated + straightHeight) {
            return { x: left, y: top + height - radius - ((distance - accumulated) / straightHeight) * straightHeight };
        }
        accumulated += straightHeight;

        return this.getCornerPoint(left + radius, top + radius, radius, Math.PI, Math.PI / 2, (distance - accumulated) / cornerArc);
    }

    draw(currentTime) {
        if (!this.lastFrameTime) this.lastFrameTime = currentTime;
        const deltaTime = (currentTime - this.lastFrameTime) / 1000;
        this.time += deltaTime * this.options.speed;
        this.lastFrameTime = currentTime;

        const ctx = this.ctx;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, this.width, this.height);

        ctx.strokeStyle = this.options.color;
        ctx.lineWidth = 1;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';

        const displacement = 60;
        const borderOffset = 60;
        const left = borderOffset;
        const top = borderOffset;
        const borderWidth = this.width - 2 * borderOffset;
        const borderHeight = this.height - 2 * borderOffset;
        const radius = Math.min(this.options.borderRadius, Math.min(borderWidth, borderHeight) / 2);

        const approximatePerimeter = 2 * (borderWidth + borderHeight) + 2 * Math.PI * radius;
        const sampleCount = Math.floor(approximatePerimeter / 2);

        ctx.beginPath();
        for (let i = 0; i <= sampleCount; i++) {
            const progress = i / sampleCount;
            const point = this.getRoundedRectPoint(progress, left, top, borderWidth, borderHeight, radius);

            const xNoise = this.octavedNoise(progress * 8, 10, 1.6, 0.7, this.options.chaos, 10, this.time, 0, 0);
            const yNoise = this.octavedNoise(progress * 8, 10, 1.6, 0.7, this.options.chaos, 10, this.time, 1, 0);

            const dx = point.x + xNoise * displacement;
            const dy = point.y + yNoise * displacement;

            if (i === 0) ctx.moveTo(dx, dy);
            else ctx.lineTo(dx, dy);
        }
        ctx.closePath();
        ctx.stroke();

        this.animationId = requestAnimationFrame((t) => this.draw(t));
    }

    startAnimation() {
        this.animationId = requestAnimationFrame((t) => this.draw(t));
    }

    destroy() {
        cancelAnimationFrame(this.animationId);
        this.resizeObserver.disconnect();
    }
}
