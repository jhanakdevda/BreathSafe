// BreathSafe - Frontend Script

document.addEventListener('DOMContentLoaded', () => {
    // 1. DOM Elements
    const tempInput = document.getElementById('temperature');
    const tempVal = document.getElementById('temp-val');
    const humidInput = document.getElementById('humidity');
    const humidVal = document.getElementById('humid-val');
    const windInput = document.getElementById('wind_speed');
    const windVal = document.getElementById('wind-val');
    const trafficInput = document.getElementById('traffic_density');
    const trafficVal = document.getElementById('traffic-val');
    const industryInput = document.getElementById('industrial_proximity');
    const industryVal = document.getElementById('industry-val');
    const solarInput = document.getElementById('solar_radiation');
    const solarVal = document.getElementById('solar-val');

    const ageSelect = document.getElementById('age_group');
    const conditionSelect = document.getElementById('condition');
    const activitySelect = document.getElementById('activity');

    const predictionForm = document.getElementById('prediction-form');
    const btnPredict = document.getElementById('btn-predict');
    
    // Result elements
    const pm25Badge = document.getElementById('pm25-badge');
    const aqiValue = document.getElementById('aqi-value');
    const aqiCategory = document.getElementById('aqi-category');
    const aqiDesc = document.getElementById('aqi-desc');
    const gaugeFillArc = document.getElementById('gauge-fill-arc');
    
    // Health Advice elements
    const aiInsightText = document.getElementById('ai-insight-text');
    const activityGuidelineText = document.getElementById('activity-guideline-text');
    const protectiveActionsList = document.getElementById('protective-actions-list');
    
    // Chat elements
    const chatWidget = document.getElementById('chat-widget');
    const chatToggle = document.getElementById('chat-toggle');
    const chatPanel = document.getElementById('chat-panel');
    const chatClose = document.getElementById('chat-close');
    const chatMessages = document.getElementById('chat-messages');
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatBadgeDot = chatToggle.querySelector('.chat-badge-dot');

    // History elements
    const btnClearHistory = document.getElementById('clear-history');
    
    // Local State
    let currentPM25 = 10.0;
    let particleSimulation = null;
    let historyChart = null;

    // City Profiles data structure representing realistic weather and pollution indicators
    const CITY_PROFILES = {
        delhi: {
            name: "Delhi",
            temperature: 38,
            humidity: 30,
            wind_speed: 5,
            traffic_density: 160,
            industrial_proximity: 2.0,
            solar_radiation: 750
        },
        mumbai: {
            name: "Mumbai",
            temperature: 31,
            humidity: 85,
            wind_speed: 18,
            traffic_density: 110,
            industrial_proximity: 6.0,
            solar_radiation: 500
        },
        bengaluru: {
            name: "Bengaluru",
            temperature: 24,
            humidity: 65,
            wind_speed: 14,
            traffic_density: 85,
            industrial_proximity: 10.0,
            solar_radiation: 450
        },
        pune: {
            name: "Pune",
            temperature: 28,
            humidity: 55,
            wind_speed: 12,
            traffic_density: 70,
            industrial_proximity: 8.0,
            solar_radiation: 600
        },
        jaipur: {
            name: "Jaipur",
            temperature: 40,
            humidity: 20,
            wind_speed: 15,
            traffic_density: 60,
            industrial_proximity: 12.0,
            solar_radiation: 850
        }
    };


    // 2. Synced Range Sliders
    const sliders = [
        { input: tempInput, val: tempVal, unit: '°C' },
        { input: humidInput, val: humidVal, unit: '%' },
        { input: windInput, val: windVal, unit: ' km/h' },
        { input: trafficInput, val: trafficVal, unit: ' veh/min' },
        { input: industryInput, val: industryVal, unit: ' km' },
        { input: solarInput, val: solarVal, unit: ' W/m²' }
    ];

    sliders.forEach(slider => {
        slider.input.addEventListener('input', (e) => {
            slider.val.textContent = e.target.value + (slider.unit.trim() === 'W/m²' ? ' W/m²' : slider.unit);
            // Dynamic check: update particle canvas wind speed live
            if (slider.input === windInput && particleSimulation) {
                particleSimulation.updateWindSpeed(parseFloat(e.target.value));
            }
        });
    });

    // 3. HTML5 Canvas Particle Simulation Engine
    class ParticleSimulator {
        constructor(canvasId) {
            this.canvas = document.getElementById(canvasId);
            this.ctx = this.canvas.getContext('2d');
            this.particles = [];
            this.maxParticles = 10;
            this.particleColor = '#10b981'; // Default good
            this.windSpeed = 12.0;
            this.running = false;
            
            this.resizeCanvas();
            window.addEventListener('resize', () => this.resizeCanvas());
        }

        resizeCanvas() {
            const container = this.canvas.parentElement;
            this.canvas.width = container.clientWidth;
            this.canvas.height = container.clientHeight;
        }

        updateWindSpeed(speed) {
            this.windSpeed = speed;
        }

        setDensityAndColor(pm25, color) {
            // Map PM2.5 to number of particles: min 5, max 280
            this.maxParticles = Math.max(5, Math.min(280, Math.round(pm25 * 0.75)));
            this.particleColor = color;
            document.getElementById('canvas-status').textContent = `Density: ${this.maxParticles} particles | Wind: ${this.windSpeed} km/h`;
        }

        start() {
            if (this.running) return;
            this.running = true;
            this.animate();
        }

        animate() {
            if (!this.running) return;
            this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

            // Maintain particle count
            while (this.particles.length < this.maxParticles) {
                this.particles.push({
                    x: Math.random() * this.canvas.width,
                    y: Math.random() * this.canvas.height,
                    vx: (0.1 + (this.windSpeed / 10)) * (0.8 + Math.random() * 0.4),
                    vy: (Math.random() - 0.5) * 0.3,
                    size: 1 + Math.random() * 3,
                    alpha: 0.1 + Math.random() * 0.5
                });
            }

            // If we have too many particles (e.g. state transition to cleaner air), thin them out slowly
            if (this.particles.length > this.maxParticles) {
                this.particles.splice(0, this.particles.length - this.maxParticles);
            }

            // Update & Draw particles
            this.particles.forEach((p, idx) => {
                p.x += p.vx;
                p.y += p.vy;

                // Wrap around edges
                if (p.x > this.canvas.width) {
                    p.x = 0;
                    p.y = Math.random() * this.canvas.height;
                }

                // Render particle with glow
                this.ctx.beginPath();
                this.ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
                this.ctx.fillStyle = this.particleColor;
                this.ctx.globalAlpha = p.alpha;
                this.ctx.fill();
            });

            this.ctx.globalAlpha = 1.0;
            requestAnimationFrame(() => this.animate());
        }
    }

    // Initialize Canvas simulation
    particleSimulation = new ParticleSimulator('particle-canvas');
    particleSimulation.start();

    // 4. Chart.js History logger setup
    function getHistory() {
        const stored = localStorage.getItem('breathsafe_history');
        return stored ? JSON.parse(stored) : [];
    }

    function saveHistory(history) {
        localStorage.setItem('breathsafe_history', JSON.stringify(history));
    }

    function initChart() {
        const ctx = document.getElementById('history-chart').getContext('2d');
        const historyData = getHistory().slice(-10); // get last 10 records
        
        const labels = historyData.map((h, i) => `Sim #${i+1}`);
        const aqiValues = historyData.map(h => h.aqi);
        const pmValues = historyData.map(h => h.pm25);

        if (historyChart) {
            historyChart.destroy();
        }

        historyChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Predicted AQI',
                        data: aqiValues,
                        borderColor: '#3b82f6',
                        backgroundColor: 'rgba(59, 130, 246, 0.15)',
                        borderWidth: 2,
                        tension: 0.3,
                        yAxisID: 'y'
                    },
                    {
                        label: 'PM2.5 (µg/m³)',
                        data: pmValues,
                        borderColor: '#8b5cf6',
                        backgroundColor: 'transparent',
                        borderWidth: 1.5,
                        borderDash: [5, 5],
                        tension: 0.3,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: { color: '#94a3b8', font: { size: 10 } }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#94a3b8' }
                    },
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#94a3b8' },
                        title: { display: true, text: 'AQI Index', color: '#94a3b8' }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        grid: { drawOnChartArea: false },
                        ticks: { color: '#94a3b8' },
                        title: { display: true, text: 'PM2.5 Concentration', color: '#94a3b8' }
                    }
                }
            }
        });
    }

    initChart();

    // 4.5 Live Telemetry System
    function simulateAqiForProfile(profile) {
        let pm25 = 12.0;
        pm25 += profile.traffic_density * 0.45;
        pm25 += 45.0 * Math.exp(-profile.industrial_proximity / 4.0);
        pm25 = pm25 * (1.0 - (profile.wind_speed / 48.0));
        const smog = (profile.temperature > 25 ? 1.0 : 0.0) * (profile.solar_radiation / 400.0) * (profile.traffic_density / 80.0) * 8.0;
        pm25 += smog;
        
        let humEffect = 0;
        if (profile.humidity > 85) {
            humEffect = -12.0;
        } else if (profile.humidity > 70 && profile.wind_speed < 8) {
            humEffect = (profile.humidity - 70) * 0.5;
        }
        pm25 += humEffect;
        
        // Add minor fluctuation
        const noise = (Math.random() - 0.5) * 3.0;
        pm25 += noise;
        pm25 = Math.min(480.0, Math.max(2.0, pm25));
        
        let aqi = 0;
        let category = "Unknown";
        let color = "#6b7280";
        
        if (pm25 <= 12.0) {
            aqi = Math.round(((50 - 0) / (12.0 - 0)) * (pm25 - 0) + 0);
            category = "Good";
            color = "var(--color-good)";
        } else if (pm25 <= 35.4) {
            aqi = Math.round(((100 - 51) / (35.4 - 12.1)) * (pm25 - 12.1) + 51);
            category = "Moderate";
            color = "var(--color-moderate)";
        } else if (pm25 <= 55.4) {
            aqi = Math.round(((150 - 101) / (55.4 - 35.5)) * (pm25 - 35.5) + 101);
            category = "Sensitive";
            color = "var(--color-sensitive)";
        } else if (pm25 <= 150.4) {
            aqi = Math.round(((200 - 151) / (150.4 - 55.5)) * (pm25 - 55.5) + 151);
            category = "Unhealthy";
            color = "var(--color-unhealthy)";
        } else if (pm25 <= 250.4) {
            aqi = Math.round(((300 - 201) / (250.4 - 150.5)) * (pm25 - 150.5) + 201);
            category = "Very Unhealthy";
            color = "var(--color-very-unhealthy)";
        } else {
            aqi = Math.round(((500 - 301) / (500.4 - 250.5)) * (pm25 - 250.5) + 301);
            category = "Hazardous";
            color = "var(--color-hazardous)";
        }
        
        return { aqi, category, color };
    }

    function updateLiveTelemetry() {
        Object.keys(CITY_PROFILES).forEach(cityKey => {
            const baseProfile = CITY_PROFILES[cityKey];
            
            // Fluctuated profile to simulate real-time sensor shifts
            const tempShift = (Math.random() - 0.5) * 1.0;
            const windShift = (Math.random() - 0.5) * 2.0;
            const trafficShift = Math.round((Math.random() - 0.5) * 6);
            
            const liveProfile = {
                ...baseProfile,
                temperature: Math.min(45, Math.max(-10, baseProfile.temperature + tempShift)),
                wind_speed: Math.min(40, Math.max(0, baseProfile.wind_speed + windShift)),
                traffic_density: Math.min(200, Math.max(0, baseProfile.traffic_density + trafficShift))
            };
            
            const { aqi, category, color } = simulateAqiForProfile(liveProfile);
            
            const aqiEl = document.getElementById(`telemetry-${cityKey}-aqi`);
            const dotEl = document.getElementById(`telemetry-${cityKey}-dot`);
            const labelEl = document.getElementById(`telemetry-${cityKey}-label`);
            
            if (aqiEl) aqiEl.textContent = aqi;
            if (dotEl) {
                dotEl.style.backgroundColor = color;
                dotEl.style.boxShadow = `0 0 6px ${color}`;
            }
            if (labelEl) {
                labelEl.textContent = category === "Sensitive" ? "Sensitive Groups" : category;
                labelEl.style.color = color;
            }
        });
    }

    // Run telemetry update on load and then every 7 seconds
    updateLiveTelemetry();
    setInterval(updateLiveTelemetry, 7000);

    // Click handler to load city profile into simulation
    function setFormFromCity(cityKey) {
        const baseProfile = CITY_PROFILES[cityKey];
        
        // Add a small fluctuation so clicking same city again feels organic
        const tempValNew = Math.round(baseProfile.temperature + (Math.random() - 0.5) * 1.5);
        const humidValNew = Math.round(baseProfile.humidity + (Math.random() - 0.5) * 4);
        const windValNew = Math.round(baseProfile.wind_speed + (Math.random() - 0.5) * 3);
        const trafficValNew = Math.round(baseProfile.traffic_density + (Math.random() - 0.5) * 10);
        const industryValNew = baseProfile.industrial_proximity;
        const solarValNew = Math.round(baseProfile.solar_radiation + (Math.random() - 0.5) * 40);

        // Update inputs
        tempInput.value = tempValNew;
        tempVal.textContent = tempValNew + '°C';

        humidInput.value = humidValNew;
        humidVal.textContent = humidValNew + '%';

        windInput.value = windValNew;
        windVal.textContent = windValNew + ' km/h';

        trafficInput.value = trafficValNew;
        trafficVal.textContent = trafficValNew + ' veh/min';

        industryInput.value = industryValNew;
        industryVal.textContent = industryValNew + ' km';

        solarInput.value = solarValNew;
        solarVal.textContent = solarValNew + ' W/m²';

        if (particleSimulation) {
            particleSimulation.updateWindSpeed(windValNew);
        }

        // Add active-city class visually
        document.querySelectorAll('.city-card').forEach(card => card.classList.remove('active-city'));
        const activeCard = document.querySelector(`.city-card[data-city="${cityKey}"]`);
        if (activeCard) activeCard.classList.add('active-city');

        // Trigger simulation run
        const event = new Event('submit', { cancelable: true });
        predictionForm.dispatchEvent(event);
    }

    document.querySelectorAll('.city-card').forEach(card => {
        card.addEventListener('click', () => {
            const city = card.getAttribute('data-city');
            setFormFromCity(city);
        });
    });

    // Auto-select Delhi as default active simulation on initial load
    setTimeout(() => {
        setFormFromCity('delhi');
    }, 500);


    // 5. Predict air quality submit handler
    predictionForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        btnPredict.disabled = true;
        btnPredict.querySelector('span').innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i> Processing Model...';

        const payload = {
            temperature: parseFloat(tempInput.value),
            humidity: parseFloat(humidInput.value),
            wind_speed: parseFloat(windInput.value),
            traffic_density: parseFloat(trafficInput.value),
            industrial_proximity: parseFloat(industryInput.value),
            solar_radiation: parseFloat(solarInput.value),
            age_group: ageSelect.value,
            condition: conditionSelect.value,
            activity: activitySelect.value
        };

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error("Unable to run ML model. Server returned error.");
            }

            const data = await response.json();
            
            // Save local state
            currentPM25 = data.pm25;

            // Update AQI colors
            document.documentElement.style.setProperty('--active-aqi-color', data.color);

            // Update UI Details
            pm25Badge.textContent = `PM2.5: ${data.pm25} µg/m³`;
            aqiValue.textContent = data.aqi;
            aqiCategory.textContent = data.category;
            aqiDesc.textContent = data.description;

            // Update circular gauge (dasharray: 125.6)
            // AQI scale 0 to 500
            const aqiPercent = Math.min(100, (data.aqi / 500) * 100);
            const aqiOffset = 125.6 - (125.6 * aqiPercent) / 100;
            gaugeFillArc.style.strokeDashoffset = aqiOffset;

            // Update Simulation particles
            particleSimulation.setDensityAndColor(data.pm25, data.color);

            // Update Health Advisor with nice fade transitions
            aiInsightText.style.opacity = 0;
            activityGuidelineText.style.opacity = 0;
            protectiveActionsList.style.opacity = 0;

            setTimeout(() => {
                aiInsightText.textContent = data.advice.ai_insight;
                activityGuidelineText.textContent = data.advice.activity_guideline;
                
                // Clear and build protective actions list
                protectiveActionsList.innerHTML = '';
                data.advice.protective_actions.forEach(action => {
                    const li = document.createElement('li');
                    li.textContent = action;
                    protectiveActionsList.appendChild(li);
                });

                aiInsightText.style.opacity = 1;
                activityGuidelineText.style.opacity = 1;
                protectiveActionsList.style.opacity = 1;
            }, 300);

            // Add to simulation history
            const history = getHistory();
            history.push({
                timestamp: new Date().toLocaleTimeString(),
                aqi: data.aqi,
                pm25: data.pm25,
                category: data.category
            });
            saveHistory(history);
            initChart();

            // Notify user of new recommendations in chatbot
            const greetingMsg = `I have analyzed the new simulation data. Predicted AQI is **${data.aqi}** (${data.category}). Let me know if you need specific advice on outdoors, windows, or masks!`;
            appendBotMessage(greetingMsg);
            chatBadgeDot.style.display = 'block';

        } catch (error) {
            console.error(error);
            alert("Model Run Failed: Make sure the backend server is running properly.");
        } finally {
            btnPredict.disabled = false;
            btnPredict.querySelector('span').innerHTML = '<i class="fa-solid fa-brain"></i> Predict Air Quality & Get Advice';
        }
    });

    // 6. Dialogue Assistant Simulation Logic
    chatToggle.addEventListener('click', () => {
        if (chatPanel.style.display === 'flex') {
            chatPanel.style.display = 'none';
        } else {
            chatPanel.style.display = 'flex';
            chatBadgeDot.style.display = 'none'; // Clear notification
            scrollChatToBottom();
        }
    });

    chatClose.addEventListener('click', () => {
        chatPanel.style.display = 'none';
    });

    function scrollChatToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function appendUserMessage(msg) {
        const div = document.createElement('div');
        div.classList.add('message', 'user-message');
        div.innerHTML = `<div class="msg-bubble">${escapeHtml(msg)}</div>`;
        chatMessages.appendChild(div);
        scrollChatToBottom();
    }

    function appendBotMessage(msg) {
        // Remove typing indicator if exists
        const typing = chatMessages.querySelector('.typing-indicator-wrapper');
        if (typing) typing.remove();

        const div = document.createElement('div');
        div.classList.add('message', 'ai-message');
        div.innerHTML = `<div class="msg-bubble">${formatMarkdownBold(msg)}</div>`;
        chatMessages.appendChild(div);
        scrollChatToBottom();
    }

    function showTypingIndicator() {
        const div = document.createElement('div');
        div.classList.add('message', 'ai-message', 'typing-indicator-wrapper');
        div.innerHTML = `
            <div class="msg-bubble">
                <div class="typing-indicator">
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                </div>
            </div>
        `;
        chatMessages.appendChild(div);
        scrollChatToBottom();
    }

    function escapeHtml(text) {
        return text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    function formatMarkdownBold(text) {
        // Quick bold formatter for **text**
        return text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    }

    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const msgText = chatInput.value.trim();
        if (!msgText) return;

        appendUserMessage(msgText);
        chatInput.value = '';

        showTypingIndicator();

        // Prepare context data to send to server
        const payload = {
            message: msgText,
            pm25: currentPM25,
            profile: {
                age_group: ageSelect.value,
                condition: conditionSelect.value,
                activity: activitySelect.value
            }
        };

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error("Chat server error");
            }

            const data = await response.json();
            
            // Add a slight delay to make the typing effect look natural
            setTimeout(() => {
                appendBotMessage(data.response);
            }, 700);

        } catch (error) {
            console.error(error);
            setTimeout(() => {
                appendBotMessage("Sorry, I encountered an issue connecting to the advice service. Please make sure the backend is active.");
            }, 500);
        }
    });

    // 7. Clear History Handler
    btnClearHistory.addEventListener('click', () => {
        if (confirm("Are you sure you want to clear your simulation history logs?")) {
            saveHistory([]);
            initChart();
        }
    });
});
