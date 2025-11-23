import streamlit as st
import streamlit.components.v1 as components
import time

st.set_page_config(page_title="Cyber Security Battle", layout="wide")

st.title("🔴 Cyber Security Battle Simulation 🔵")

# Create columns for layout
col1, col2, col3 = st.columns([1, 2, 1])

with col1:
    st.markdown("### 🛡️ Blue Team (Defense)")
    blue_patches = st.empty()
    blue_blocks = st.empty()
    blue_log = st.empty()

with col3:
    st.markdown("### ⚔️ Red Team (Attack)")
    red_attacks = st.empty()
    red_vulns = st.empty()
    red_log = st.empty()

with col2:
    # Control buttons
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        run_button = st.button("▶ Run Tests", use_container_width=True, type="primary")
    with col_btn2:
        stop_button = st.button("⏹ Stop", use_container_width=True)

# HTML/JS Canvas Battle Visualization
battle_html = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            margin: 0;
            padding: 0;
            background: #1a1a2e;
            font-family: monospace;
        }
        #battleCanvas {
            display: block;
            width: 100%;
            height: 500px;
            border: 2px solid #333;
            border-radius: 8px;
        }
    </style>
</head>
<body>
    <canvas id="battleCanvas"></canvas>
    <script>
        const canvas = document.getElementById('battleCanvas');
        const ctx = canvas.getContext('2d');
        canvas.width = canvas.offsetWidth;
        canvas.height = 500;

        let isRunning = false;
        let redSoldier = null;
        let blueSoldier = null;
        let projectiles = [];
        let particles = [];
        let animTime = 0;

        function initSoldiers() {
            redSoldier = {
                x: canvas.width - 150,
                y: canvas.height / 2,
                vx: 0, vy: 0,
                state: 'idle',
                animTime: 0,
                health: 100,
                attackCooldown: 0,
                team: 'red'
            };
            
            blueSoldier = {
                x: 150,
                y: canvas.height / 2,
                vx: 0, vy: 0,
                state: 'idle',
                animTime: 0,
                health: 100,
                attackCooldown: 0,
                team: 'blue'
            };
        }

        function drawGrid() {
            ctx.fillStyle = '#1a1a2e';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
            ctx.lineWidth = 1;
            for (let x = 0; x < canvas.width; x += 32) {
                ctx.beginPath();
                ctx.moveTo(x, 0);
                ctx.lineTo(x, canvas.height);
                ctx.stroke();
            }
            for (let y = 0; y < canvas.height; y += 32) {
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(canvas.width, y);
                ctx.stroke();
            }
            
            const groundY = canvas.height - 60;
            ctx.fillStyle = '#2a2a3e';
            ctx.fillRect(0, groundY, canvas.width, canvas.height - groundY);
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(0, groundY);
            ctx.lineTo(canvas.width, groundY);
            ctx.stroke();
        }

        function drawBase(x, y, color, label) {
            ctx.fillStyle = '#3a3a4e';
            ctx.fillRect(x - 40, y + 20, 80, 12);
            ctx.strokeStyle = '#000';
            ctx.lineWidth = 2;
            ctx.strokeRect(x - 40, y + 20, 80, 12);
            
            ctx.fillStyle = color;
            ctx.fillRect(x - 24, y - 40, 48, 60);
            ctx.fillStyle = 'rgba(0, 0, 0, 0.2)';
            ctx.fillRect(x - 24, y - 40, 8, 60);
            ctx.fillStyle = 'rgba(255, 255, 255, 0.1)';
            ctx.fillRect(x + 16, y - 40, 8, 60);
            ctx.strokeStyle = '#000';
            ctx.lineWidth = 2;
            ctx.strokeRect(x - 24, y - 40, 48, 60);
            
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.moveTo(x - 28, y - 40);
            ctx.lineTo(x, y - 56);
            ctx.lineTo(x + 28, y - 40);
            ctx.closePath();
            ctx.fill();
            ctx.strokeStyle = '#000';
            ctx.stroke();
            
            for (let i = 0; i < 3; i++) {
                const windowY = y - 30 + i * 16;
                ctx.fillStyle = '#ffff88';
                ctx.fillRect(x - 16, windowY, 6, 8);
                ctx.strokeStyle = '#000';
                ctx.strokeRect(x - 16, windowY, 6, 8);
                ctx.fillRect(x + 10, windowY, 6, 8);
                ctx.strokeRect(x + 10, windowY, 6, 8);
            }
            
            ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
            ctx.fillRect(x - 30, y + 36, 60, 18);
            ctx.strokeStyle = '#000';
            ctx.strokeRect(x - 30, y + 36, 60, 18);
            ctx.fillStyle = '#fff';
            ctx.font = 'bold 14px monospace';
            ctx.textAlign = 'center';
            ctx.fillText(label, x, y + 49);
        }

        function drawStickFigure(x, y, color, state, animTime, facingLeft) {
            ctx.save();
            ctx.translate(x, y);
            if (facingLeft) ctx.scale(-1, 1);

            const headSize = 12;
            const bodyWidth = 10;
            const bodyHeight = 16;
            const limbWidth = 4;
            const limbLength = 14;

            let armAngle = 0, legAngle = 0, bodyOffset = 0, armAngle2 = 0;

            if (state === 'running') {
                bodyOffset = Math.sin(animTime * 10) * 2;
                armAngle = Math.sin(animTime * 10) * 0.5;
                armAngle2 = Math.sin(animTime * 10 + Math.PI) * 0.5;
                legAngle = Math.sin(animTime * 10) * 0.6;
            } else if (state === 'shooting' || state === 'attacking') {
                armAngle = -Math.PI / 4;
                armAngle2 = -Math.PI / 6;
                bodyOffset = -2;
            } else if (state === 'hit') {
                bodyOffset = Math.sin(animTime * 20) * 3;
                armAngle = Math.PI / 4;
                armAngle2 = Math.PI / 3;
            } else {
                bodyOffset = Math.sin(animTime * 2) * 1;
                armAngle = Math.sin(animTime * 2) * 0.1;
                armAngle2 = Math.sin(animTime * 2 + Math.PI) * 0.1;
                legAngle = Math.sin(animTime * 2) * 0.05;
            }

            ctx.fillStyle = 'rgba(0, 0, 0, 0.3)';
            ctx.fillRect(-8, bodyOffset + headSize + bodyHeight + limbLength + 2, 16, 4);

            ctx.fillStyle = color;
            ctx.fillRect(-headSize/2, bodyOffset - headSize/2, headSize, headSize);
            ctx.fillStyle = 'rgba(0, 0, 0, 0.2)';
            ctx.fillRect(-headSize/2, bodyOffset - headSize/2, 3, headSize);
            ctx.fillStyle = 'rgba(255, 255, 255, 0.1)';
            ctx.fillRect(headSize/2 - 3, bodyOffset - headSize/2, 3, headSize);
            ctx.strokeStyle = '#000';
            ctx.lineWidth = 1;
            ctx.strokeRect(-headSize/2, bodyOffset - headSize/2, headSize, headSize);
            
            ctx.fillStyle = '#fff';
            ctx.fillRect(-4, bodyOffset - 2, 2, 2);
            ctx.fillRect(2, bodyOffset - 2, 2, 2);

            const bodyY = bodyOffset + headSize/2;
            ctx.fillStyle = color;
            ctx.fillRect(-bodyWidth/2, bodyY, bodyWidth, bodyHeight);
            ctx.fillStyle = 'rgba(0, 0, 0, 0.2)';
            ctx.fillRect(-bodyWidth/2, bodyY, 2, bodyHeight);
            ctx.fillStyle = 'rgba(255, 255, 255, 0.1)';
            ctx.fillRect(bodyWidth/2 - 2, bodyY, 2, bodyHeight);
            ctx.strokeStyle = '#000';
            ctx.strokeRect(-bodyWidth/2, bodyY, bodyWidth, bodyHeight);

            const shoulderY = bodyY + 2;
            const hipY = bodyY + bodyHeight;

            const drawBlockyLimb = (angle, startX, startY) => {
                const endX = startX + Math.cos(angle) * limbLength;
                const endY = startY + Math.sin(angle) * limbLength;
                ctx.strokeStyle = color;
                ctx.lineWidth = limbWidth;
                ctx.lineCap = 'square';
                ctx.beginPath();
                ctx.moveTo(startX, startY);
                ctx.lineTo(endX, endY);
                ctx.stroke();
                ctx.strokeStyle = '#000';
                ctx.lineWidth = limbWidth + 2;
                ctx.globalAlpha = 0.3;
                ctx.stroke();
                ctx.globalAlpha = 1;
            };
            
            drawBlockyLimb(armAngle, -bodyWidth/2, shoulderY);
            drawBlockyLimb(Math.PI + armAngle2, bodyWidth/2, shoulderY);
            drawBlockyLimb(-Math.PI / 2 + legAngle, -bodyWidth/4, hipY);
            drawBlockyLimb(-Math.PI / 2 - legAngle, bodyWidth/4, hipY);

            if (state === 'shooting' || state === 'attacking') {
                const weaponX = -bodyWidth/2 + Math.cos(armAngle) * limbLength;
                const weaponY = shoulderY + Math.sin(armAngle) * limbLength;
                ctx.fillStyle = '#555';
                ctx.fillRect(weaponX, weaponY - 2, 10, 4);
                ctx.strokeStyle = '#000';
                ctx.strokeRect(weaponX, weaponY - 2, 10, 4);
                ctx.fillStyle = '#ffff00';
                ctx.fillRect(weaponX + 10, weaponY - 3, 6, 6);
                ctx.fillStyle = '#fff';
                ctx.fillRect(weaponX + 12, weaponY - 1, 2, 2);
            }

            ctx.restore();
        }

        function drawHealthBar(x, y, health, color) {
            const width = 50, height = 8;
            ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
            ctx.fillRect(x - width/2, y, width, height);
            
            const healthWidth = (width - 4) * (health / 100);
            ctx.fillStyle = health > 60 ? color : health > 30 ? '#ffaa00' : '#ff4444';
            ctx.fillRect(x - width/2 + 2, y + 2, healthWidth, height - 4);
            
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
            ctx.lineWidth = 1.5;
            ctx.strokeRect(x - width/2, y, width, height);
            
            ctx.fillStyle = '#fff';
            ctx.font = 'bold 10px monospace';
            ctx.textAlign = 'center';
            ctx.fillText(Math.ceil(health) + '%', x, y + height + 12);
        }

        function updateSoldierAI(soldier) {
            soldier.animTime += 0.1;
            soldier.attackCooldown = Math.max(0, soldier.attackCooldown - 0.016);

            const enemy = soldier.team === 'red' ? blueSoldier : redSoldier;
            if (!enemy || enemy.health <= 0) {
                soldier.state = 'idle';
                return;
            }

            const dx = enemy.x - soldier.x;
            const dy = enemy.y - soldier.y;
            const dist = Math.hypot(dx, dy);

            const attackRange = 150;
            const meleeRange = 50;

            if (dist < meleeRange) {
                soldier.state = 'attacking';
                soldier.vx = 0;
                if (soldier.attackCooldown <= 0) {
                    enemy.health -= 5;
                    enemy.state = 'hit';
                    enemy.animTime = 0;
                    soldier.attackCooldown = 0.5;
                }
            } else if (dist < attackRange) {
                soldier.state = 'shooting';
                soldier.vx = 0;
                if (soldier.attackCooldown <= 0) {
                    projectiles.push({
                        x: soldier.x,
                        y: soldier.y,
                        vx: (dx / dist) * 8,
                        vy: (dy / dist) * 8 - 3,
                        gravity: 0.2,
                        color: soldier.team === 'red' ? '#ff4444' : '#4444ff',
                        team: soldier.team,
                        trail: []
                    });
                    soldier.attackCooldown = 1;
                }
            } else {
                soldier.state = 'running';
                soldier.vx = (dx / dist) * 3;
                soldier.vy = (dy / dist) * 3;
                soldier.x += soldier.vx;
                soldier.y += soldier.vy;
            }

            if (soldier.state === 'hit' && soldier.animTime > 0.3) {
                soldier.state = 'idle';
            }
        }

        function createExplosion(x, y, color) {
            for (let i = 0; i < 20; i++) {
                const angle = (Math.PI * 2 * i) / 20;
                const speed = Math.random() * 5 + 2;
                particles.push({
                    x, y,
                    vx: Math.cos(angle) * speed,
                    vy: Math.sin(angle) * speed - Math.random() * 2,
                    life: 1,
                    color,
                    size: Math.random() * 4 + 2
                });
            }
        }

        function animate() {
            animTime += 0.016;
            
            drawGrid();
            drawBase(80, canvas.height / 2, '#4444ff', 'BLUE');
            drawBase(canvas.width - 80, canvas.height / 2, '#ff4444', 'RED');

            if (redSoldier && redSoldier.health > 0) {
                if (isRunning) updateSoldierAI(redSoldier);
                drawStickFigure(redSoldier.x, redSoldier.y, '#ff4444', redSoldier.state, redSoldier.animTime, false);
                drawHealthBar(redSoldier.x, redSoldier.y - 40, redSoldier.health, '#ff4444');
            } else if (redSoldier && redSoldier.health <= 0) {
                createExplosion(redSoldier.x, redSoldier.y, '#ff4444');
                redSoldier = null;
            }

            if (blueSoldier && blueSoldier.health > 0) {
                if (isRunning) updateSoldierAI(blueSoldier);
                drawStickFigure(blueSoldier.x, blueSoldier.y, '#4444ff', blueSoldier.state, blueSoldier.animTime, true);
                drawHealthBar(blueSoldier.x, blueSoldier.y - 40, blueSoldier.health, '#4444ff');
            } else if (blueSoldier && blueSoldier.health <= 0) {
                createExplosion(blueSoldier.x, blueSoldier.y, '#4444ff');
                blueSoldier = null;
            }

            projectiles = projectiles.filter(proj => {
                proj.vy += proj.gravity;
                proj.x += proj.vx;
                proj.y += proj.vy;
                proj.trail.push({ x: proj.x, y: proj.y });
                if (proj.trail.length > 8) proj.trail.shift();

                for (let i = 0; i < proj.trail.length - 1; i++) {
                    const alpha = (i / proj.trail.length) * 0.5;
                    ctx.globalAlpha = alpha;
                    ctx.fillStyle = proj.color;
                    ctx.fillRect(proj.trail[i].x - 2, proj.trail[i].y - 2, 4, 4);
                }
                ctx.globalAlpha = 1;

                ctx.fillStyle = proj.color;
                ctx.fillRect(proj.x - 4, proj.y - 4, 8, 8);
                ctx.strokeStyle = '#000';
                ctx.lineWidth = 1;
                ctx.strokeRect(proj.x - 4, proj.y - 4, 8, 8);

                const target = proj.team === 'red' ? blueSoldier : redSoldier;
                if (target) {
                    const dist = Math.hypot(proj.x - target.x, proj.y - target.y);
                    if (dist < 30) {
                        createExplosion(proj.x, proj.y, proj.color);
                        target.health -= 15;
                        target.state = 'hit';
                        target.animTime = 0;
                        return false;
                    }
                }

                return proj.y < canvas.height && proj.x > 0 && proj.x < canvas.width && proj.y > 0;
            });

            particles = particles.filter(p => {
                p.life -= 0.015;
                p.vx *= 0.98;
                p.vy += 0.2;
                p.x += p.vx;
                p.y += p.vy;
                if (p.life <= 0) return false;
                ctx.globalAlpha = p.life;
                ctx.fillStyle = p.color;
                ctx.fillRect(p.x - p.size/2, p.y - p.size/2, p.size, p.size);
                ctx.globalAlpha = 1;
                return true;
            });

            requestAnimationFrame(animate);
        }

        initSoldiers();
        animate();

        // Check URL parameters for running state
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.get('running') === 'true') {
            isRunning = true;
        }

        window.addEventListener('message', (event) => {
            if (event.data.type === 'START') {
                isRunning = true;
                if (!redSoldier || !blueSoldier) initSoldiers();
            } else if (event.data.type === 'STOP') {
                isRunning = false;
            }
        });
    </script>
</body>
</html>
"""

with col2:
    # Inject the running state directly into the HTML
    running_state = 'true' if st.session_state.get('running', False) else 'false'
    battle_html_dynamic = battle_html.replace('let isRunning = false;', f'let isRunning = {running_state};')
    components.html(battle_html_dynamic, height=520)

# Initialize session state
if 'running' not in st.session_state:
    st.session_state.running = False
if 'stats' not in st.session_state:
    st.session_state.stats = {
        'red_attacks': 0,
        'red_vulns': 0,
        'blue_patches': 0,
        'blue_blocks': 0
    }
if 'red_logs' not in st.session_state:
    st.session_state.red_logs = []
if 'blue_logs' not in st.session_state:
    st.session_state.blue_logs = []

# Handle button clicks
if run_button:
    st.session_state.running = True
    st.rerun()

if stop_button:
    st.session_state.running = False
    st.rerun()

# Update stats and logs
attack_types = ['SQL Injection', 'XSS Attack', 'DDoS', 'Phishing', 'Brute Force', 
                'Zero-Day Exploit', 'Man-in-the-Middle', 'Ransomware']
defense_types = ['Firewall Update', 'IDS Alert', 'Patch Applied', 'Access Denied',
                 'Threat Quarantined', 'SSL Enforced', 'Auth Hardened']

if st.session_state.running:
    import random
    
    # Simulate attacks
    if random.random() > 0.7:
        st.session_state.stats['red_attacks'] += 1
        if random.random() > 0.6:
            st.session_state.stats['red_vulns'] += 1
        attack = random.choice(attack_types)
        st.session_state.red_logs.insert(0, f"🔴 Launching: {attack}")
        if len(st.session_state.red_logs) > 10:
            st.session_state.red_logs.pop()
    
    # Simulate defenses
    if random.random() > 0.7:
        if random.random() > 0.5:
            st.session_state.stats['blue_patches'] += 1
        else:
            st.session_state.stats['blue_blocks'] += 1
        defense = random.choice(defense_types)
        st.session_state.blue_logs.insert(0, f"🔵 Deployed: {defense}")
        if len(st.session_state.blue_logs) > 10:
            st.session_state.blue_logs.pop()
    
    time.sleep(0.5)
    st.rerun()

# Display stats
with col1:
    blue_patches.metric("Patches Applied", st.session_state.stats['blue_patches'])
    blue_blocks.metric("Threats Blocked", st.session_state.stats['blue_blocks'])
    
    with blue_log:
        st.markdown("**Activity Log:**")
        for log in st.session_state.blue_logs[:10]:
            st.text(log)

with col3:
    red_attacks.metric("Attacks Launched", st.session_state.stats['red_attacks'])
    red_vulns.metric("Vulnerabilities Found", st.session_state.stats['red_vulns'])
    
    with red_log:
        st.markdown("**Activity Log:**")
        for log in st.session_state.red_logs[:10]:
            st.text(log)
