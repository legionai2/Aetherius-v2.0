/**
 * Loading Games Manager
 * Randomly displays mini-games during long loading operations (>10s)
 */

class LoadingGamesManager {
    constructor() {
        this.games = ['voidpup', 'fishing', 'galaga'];
        this.currentGame = null;
        this.gameContainer = null;
        this.loadingThreshold = 60000; // 60 seconds (1 minute) for better UX
        this.loadingTimer = null;
    }

    startLoadingTimer() {
        const startTime = Date.now();
        console.log('Loading timer started, threshold:', this.loadingThreshold, 'ms');
        this.loadingTimer = setTimeout(() => {
            console.log('Buffer elapsed:', Date.now() - startTime, 'ms - showing game');
            this.showRandomGame();
        }, this.loadingThreshold);
    }

    stopLoadingTimer() {
        if (this.loadingTimer) {
            console.log('Loading timer stopped before game could show');
            clearTimeout(this.loadingTimer);
            this.loadingTimer = null;
        }
        this.hideGame();
    }

    showRandomGame() {
        const game = this.games[Math.floor(Math.random() * this.games.length)];
        this.currentGame = game;
        
        if (!this.gameContainer) {
            this.createGameContainer();
        }

        switch(game) {
            case 'voidpup':
                this.initVoidPup();
                break;
            case 'fishing':
                this.initFishing();
                break;
            case 'galaga':
                this.initGalaga();
                break;
        }

        this.gameContainer.classList.remove('hidden');
    }

    createGameContainer() {
        this.gameContainer = document.createElement('div');
        this.gameContainer.id = 'loading-game-container';
        this.gameContainer.className = 'hidden fixed inset-0 z-50 flex items-center justify-center bg-black/90';
        this.gameContainer.innerHTML = `
            <div class="text-center">
                <canvas id="game-canvas" width="400" height="400" class="border border-amber-400"></canvas>
                <p class="text-amber-400 mt-4">Loading... Play while you wait!</p>
            </div>
        `;
        document.body.appendChild(this.gameContainer);
    }

    hideGame() {
        if (this.gameContainer) {
            this.gameContainer.classList.add('hidden');
        }
    }

    initVoidPup() {
        const canvas = document.getElementById('game-canvas');
        const ctx = canvas.getContext('2d');
        let x = 200, y = 350;
        
        const draw = () => {
            ctx.fillStyle = '#000';
            ctx.fillRect(0, 0, 400, 400);
            
            // Draw simple pup
            ctx.fillStyle = '#ff9800';
            ctx.fillRect(x - 20, y - 20, 40, 40);
            ctx.fillRect(x - 10, y - 30, 5, 10); // Ear
            ctx.fillRect(x + 5, y - 30, 5, 10);  // Ear
        };

        document.onkeydown = (e) => {
            if (e.key === 'ArrowLeft') x -= 10;
            if (e.key === 'ArrowRight') x += 10;
            if (e.key === ' ') y -= 50; // Jump
            x = Math.max(20, Math.min(380, x));
            draw();
        };

        setInterval(() => { if (y < 350) y += 5; draw(); }, 50);
        draw();
    }

    initFishing() {
        const canvas = document.getElementById('game-canvas');
        const ctx = canvas.getContext('2d');
        let hookY = 50;
        let catching = false;

        const draw = () => {
            ctx.fillStyle = '#001a33';
            ctx.fillRect(0, 0, 400, 400);
            
            // Draw fishing line
            ctx.strokeStyle = '#ff9800';
            ctx.beginPath();
            ctx.moveTo(200, 0);
            ctx.lineTo(200, hookY);
            ctx.stroke();
            
            // Draw hook
            ctx.fillStyle = '#ffa726';
            ctx.fillRect(195, hookY, 10, 10);
            
            // Draw fish
            ctx.fillStyle = '#ffb74d';
            ctx.fillRect(180, 300, 40, 20);
        };

        document.onclick = () => {
            if (!catching && hookY < 300) {
                hookY = Math.min(hookY + 20, 320);
            } else if (hookY >= 280) {
                catching = true;
                hookY = Math.max(hookY - 20, 50);
                if (hookY === 50) {
                    alert('Caught a fish! 🎣');
                    catching = false;
                }
            }
            draw();
        };

        draw();
    }

    initGalaga() {
        const canvas = document.getElementById('game-canvas');
        const ctx = canvas.getContext('2d');
        let shipX = 200;
        const enemies = [[100, 50], [200, 50], [300, 50]];

        const draw = () => {
            ctx.fillStyle = '#000';
            ctx.fillRect(0, 0, 400, 400);
            
            // Draw ship
            ctx.fillStyle = '#ff9800';
            ctx.fillRect(shipX - 15, 380, 30, 15);
            
            // Draw enemies
            ctx.fillStyle = '#f44336';
            enemies.forEach(([ex, ey]) => {
                ctx.fillRect(ex - 15, ey, 30, 20);
            });
        };

        document.onkeydown = (e) => {
            if (e.key === 'ArrowLeft') shipX = Math.max(15, shipX - 15);
            if (e.key === 'ArrowRight') shipX = Math.min(385, shipX + 15);
            draw();
        };

        draw();
    }
}

// Export for use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = LoadingGamesManager;
}
