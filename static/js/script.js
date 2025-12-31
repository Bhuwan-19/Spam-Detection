class SpamDetector {
    constructor() {
        this.currentMessageId = null;
        this.currentType = 'sms';
        this.currentPage = 1;
        this.isLoading = false;
        
        this.initEventListeners();
        this.loadStats();
        this.loadHistory();
        this.updateModelStatus();
    }
    
    initEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', () => this.switchTab(btn));
        });
        
        // Detect button
        document.getElementById('detectBtn').addEventListener('click', () => this.detectSpam());
        
        // Clear button
        document.getElementById('clearBtn').addEventListener('click', () => this.clearInput());
        
        // Feedback buttons
        document.querySelectorAll('.feedback-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleFeedback(e.target));
        });
        
        // Submit correction
        document.getElementById('submitCorrection').addEventListener('click', () => this.submitCorrection());
        
        // Load more history
        document.getElementById('loadMoreBtn').addEventListener('click', () => this.loadMoreHistory());
        
        // Close modal
        document.getElementById('closeModal').addEventListener('click', () => this.closeModal());
        
        // Enter key detection
        document.getElementById('messageInput').addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                this.detectSpam();
            }
        });
    }
    
    switchTab(btn) {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        this.currentType = btn.dataset.type;
        
        // Update placeholder
        const textarea = document.getElementById('messageInput');
        textarea.placeholder = `Enter your ${this.currentType.toUpperCase()} content here...`;
    }
    
    async detectSpam() {
        const text = document.getElementById('messageInput').value.trim();
        
        if (!text) {
            alert('Please enter a message to analyze');
            return;
        }
        
        // Show loading state
        const detectBtn = document.getElementById('detectBtn');
        const originalText = detectBtn.innerHTML;
        detectBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
        detectBtn.disabled = true;
        
        try {
            const response = await fetch('/api/detect', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    type: this.currentType
                })
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.displayResult(result);
                this.currentMessageId = result.message_id;
                
                // Reload stats and history
                this.loadStats();
                this.loadHistory();
            } else {
                alert('Error: ' + result.error);
            }
        } catch (error) {
            alert('Network error. Please try again.');
            console.error('Detection error:', error);
        } finally {
            // Reset button
            detectBtn.innerHTML = originalText;
            detectBtn.disabled = false;
        }
    }
    
    displayResult(result) {
        const resultSection = document.getElementById('resultSection');
        const predictionResult = document.getElementById('predictionResult');
        const confidenceFill = document.getElementById('confidenceFill');
        const confidenceText = document.getElementById('confidenceText');
        
        // Show result section
        resultSection.style.display = 'block';
        
        // Update prediction
        predictionResult.textContent = result.message;
        predictionResult.className = 'prediction';
        predictionResult.classList.add(result.prediction);
        
        // Update confidence
        confidenceFill.style.width = `${result.confidence}%`;
        confidenceText.textContent = `${result.confidence}%`;
        
        // Scroll to result
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    async handleFeedback(button) {
        const feedback = button.dataset.feedback;
        
        if (feedback === 'correct') {
            // Submit positive feedback
            await this.submitFeedback('correct');
            this.showModal();
        } else {
            // Show correction options
            document.getElementById('correctionSection').style.display = 'block';
        }
    }
    
    async submitCorrection() {
        const correctedLabel = document.getElementById('correctedLabel').value;
        
        if (!this.currentMessageId) {
            alert('No message to correct');
            return;
        }
        
        await this.submitFeedback('incorrect', correctedLabel);
        this.showModal();
        document.getElementById('correctionSection').style.display = 'none';
    }
    
    async submitFeedback(feedback, correctedLabel = null) {
        if (!this.currentMessageId) return;
        
        try {
            const data = {
                message_id: this.currentMessageId,
                feedback: feedback
            };
            
            if (correctedLabel) {
                data.corrected_label = correctedLabel;
            }
            
            await fetch('/api/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            
        } catch (error) {
            console.error('Feedback submission error:', error);
        }
    }
    
    clearInput() {
        document.getElementById('messageInput').value = '';
        document.getElementById('resultSection').style.display = 'none';
        document.getElementById('correctionSection').style.display = 'none';
        this.currentMessageId = null;
    }
    
    async loadStats() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();
            
            if (response.ok) {
                document.getElementById('totalDetections').textContent = stats.total_detections;
                document.getElementById('spamCount').textContent = stats.spam_count;
                document.getElementById('hamCount').textContent = stats.ham_count;
                document.getElementById('avgConfidence').textContent = stats.avg_confidence + '%';
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }
    
    async loadHistory(page = 1) {
        if (this.isLoading) return;
        
        this.isLoading = true;
        const historyList = document.getElementById('historyList');
        
        if (page === 1) {
            historyList.innerHTML = '<div class="loader"><i class="fas fa-spinner fa-spin"></i> Loading history...</div>';
        }
        
        try {
            const response = await fetch(`/api/history?page=${page}&per_page=10`);
            const data = await response.json();
            
            if (response.ok) {
                if (page === 1) {
                    historyList.innerHTML = '';
                }
                
                if (data.history.length === 0 && page === 1) {
                    historyList.innerHTML = '<p class="no-history">No detection history yet.</p>';
                    document.getElementById('loadMoreBtn').style.display = 'none';
                } else {
                    this.renderHistoryItems(data.history);
                    
                    // Show/hide load more button
                    const loadMoreBtn = document.getElementById('loadMoreBtn');
                    loadMoreBtn.style.display = data.current_page < data.pages ? 'block' : 'none';
                    
                    this.currentPage = page;
                }
            }
        } catch (error) {
            console.error('Error loading history:', error);
            if (page === 1) {
                historyList.innerHTML = '<p class="error">Failed to load history.</p>';
            }
        } finally {
            this.isLoading = false;
        }
    }
    
    renderHistoryItems(items) {
        const historyList = document.getElementById('historyList');
        
        items.forEach(item => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';
            
            historyItem.innerHTML = `
                <div class="history-content">
                    <p>${item.content}</p>
                    <div class="history-meta">
                        <span class="history-type ${item.type}">${item.type.toUpperCase()}</span>
                        <span>${item.timestamp}</span>
                    </div>
                </div>
                <div class="history-prediction ${item.prediction}">
                    ${item.prediction.toUpperCase()} (${item.confidence}%)
                </div>
            `;
            
            historyList.appendChild(historyItem);
        });
    }
    
    async loadMoreHistory() {
        await this.loadHistory(this.currentPage + 1);
    }
    
    async updateModelStatus() {
        try {
            // Check if API is responsive
            await fetch('/api/stats');
            document.getElementById('apiStatus').textContent = 'Connected';
            document.getElementById('apiStatus').style.color = '#28a745';
        } catch (error) {
            document.getElementById('apiStatus').textContent = 'Disconnected';
            document.getElementById('apiStatus').style.color = '#dc3545';
        }
    }
    
    showModal() {
        document.getElementById('feedbackModal').style.display = 'flex';
    }
    
    closeModal() {
        document.getElementById('feedbackModal').style.display = 'none';
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new SpamDetector();
});