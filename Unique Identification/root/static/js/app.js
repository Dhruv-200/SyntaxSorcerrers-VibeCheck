// Behavioral Analysis Dashboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    constructor() {
        this.selectedVideo = null;
        this.analysisResults = {};
        this.comparisonData = null;
        this.charts = {};
        this.progressInterval = null;
        
        // Bind methods
        this.init = this.init.bind(this);
        this.startAnalysis = this.startAnalysis.bind(this);
        this.updateProgress = this.updateProgress.bind(this);
        this.monitorProgress = this.monitorProgress.bind(this);
        
        // Initialize the application
        this.init();
    }
    
    init() {
        this.loadVideos();
        this.setupEventListeners();
        this.initializeCharts();
    }
    
    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('[data-bs-toggle="tab"]').forEach(tab => {
            tab.addEventListener('shown.bs.tab', (e) => {
                const target = e.target.getAttribute('href');
                this.handleTabSwitch(target);
            });
        });
        
        // Analysis type change
        document.getElementById('analysisType').addEventListener('change', (e) => {
            this.updateAnalysisButtons();
        });
    }
    
    async loadVideos() {
        try {
            this.showLoading();
            const response = await fetch('/api/videos');
            const videos = await response.json();
            this.renderVideoList(videos);
        } catch (error) {
            this.showError('Failed to load videos: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }
    
    renderVideoList(videos) {
        const videoList = document.getElementById('videoList');
        videoList.innerHTML = '';
        
        if (videos.length === 0) {
            videoList.innerHTML = `
                <div class="text-center text-muted p-3">
                    <i class="fas fa-video fa-2x mb-2"></i>
                    <p>No videos found in the data directory</p>
                </div>
            `;
            return;
        }
        
        videos.forEach(video => {
            const videoItem = document.createElement('div');
            videoItem.className = 'list-group-item video-item';
            videoItem.onclick = () => this.selectVideo(video);
            
            const statusClass = video.analyzed ? 'status-analyzed' : 'status-not-analyzed';
            const statusText = video.analyzed ? 'Analyzed' : 'Not Analyzed';
            
            videoItem.innerHTML = `
                <div class="video-info">
                    <div>
                        <div class="video-name">${video.filename}</div>
                        <div class="video-meta">
                            ${video.size_mb} MB • ${video.duration}s • ${video.fps} FPS
                        </div>
                    </div>
                    <div>
                        <span class="video-status ${statusClass}">${statusText}</span>
                    </div>
                </div>
            `;
            
            videoList.appendChild(videoItem);
        });
        
        this.updateAnalysisButtons();
    }
    
    selectVideo(video) {
        // Remove active class from all items
        document.querySelectorAll('.video-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // Add active class to selected item
        event.currentTarget.classList.add('active');
        
        this.selectedVideo = video;
        this.updateAnalysisButtons();
        
        // If video is already analyzed, show results
        if (video.analyzed) {
            this.loadVideoResults(video.path);
        }
    }
    
    updateAnalysisButtons() {
        const analyzeBtn = document.getElementById('analyzeBtn');
        const compareBtn = document.getElementById('compareBtn');
        const exportBtn = document.getElementById('exportBtn');
        
        const hasSelectedVideo = this.selectedVideo !== null;
        const hasAnalyzedVideos = Object.keys(this.analysisResults).length > 0;
        
        analyzeBtn.disabled = !hasSelectedVideo;
        compareBtn.disabled = !hasAnalyzedVideos || Object.keys(this.analysisResults).length < 2;
        exportBtn.disabled = !hasSelectedVideo || !this.selectedVideo?.analyzed;
    }
    
    async startAnalysis() {
        if (!this.selectedVideo) {
            this.showError('Please select a video first');
            return;
        }
        
        const analysisType = document.getElementById('analysisType').value;
        const analyzeBtn = document.getElementById('analyzeBtn');
        
        try {
            // Disable the analyze button
            analyzeBtn.disabled = true;
            
            // Show progress panel
            const progressPanel = document.getElementById('progressPanel');
            progressPanel.style.display = 'block';
            
            // Clear previous progress
            const progressBar = document.getElementById('progressBar');
            const progressText = document.getElementById('progressText');
            progressBar.style.width = '0%';
            progressBar.setAttribute('aria-valuenow', 0);
            progressText.textContent = 'Starting analysis...';

            this.showProgress();
            document.getElementById('analyzeBtn').disabled = true;
            
            // Check current status first
            const statusResponse = await fetch(`/api/status/${encodeURIComponent(this.selectedVideo.path)}`);
            const currentStatus = await statusResponse.json();
            
            if (currentStatus.status === 'processing') {
                this.showError('Analysis already in progress for this video');
                return;
            }
            
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    video_path: this.selectedVideo.path,
                    analysis_type: analysisType
                })
            });
            
            const result = await response.json();
            
            if (result.error) {
                throw new Error(result.error);
            }
            
            // Start monitoring progress
            this.monitorProgress(this.selectedVideo.path);
            
        } catch (error) {
            this.hideProgress();
            this.showError('Failed to start analysis: ' + error.message);
        }
    }
    
    monitorProgress(videoPath) {
        // Clear any existing interval
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
        }

        this.progressInterval = setInterval(async () => {
            try {
                const response = await fetch(`/api/status/${encodeURIComponent(videoPath)}`);
                const status = await response.json();
                
                this.updateProgress(status);
                
                if (status.status === 'completed') {
                    clearInterval(this.progressInterval);
                    this.progressInterval = null;
                    this.hideProgress();
                    await this.loadVideoResults(videoPath);
                    await this.loadVideos(); // Refresh video list
                    this.showSuccess('Analysis completed successfully!');
                } else if (status.status === 'error') {
                    clearInterval(this.progressInterval);
                    this.progressInterval = null;
                    this.hideProgress();
                    this.showError('Analysis failed: ' + status.error);
                    document.getElementById('analyzeBtn').disabled = false;
                }
            } catch (error) {
                console.error('Error monitoring progress:', error);
            }
        }, 1000);
                
            } catch (error) {
                console.error('Error monitoring progress:', error);
            }
        }, 1000);
    }
    
    updateProgress(status) {
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        const progressPanel = document.getElementById('progressPanel');
        
        // Ensure progress panel is visible
        progressPanel.style.display = 'block';
        
        if (status.progress !== undefined) {
            progressBar.style.width = status.progress + '%';
            progressBar.setAttribute('aria-valuenow', status.progress);
        }
        
        if (status.frames_processed && status.total_frames) {
            progressText.innerHTML = `
                <div class="progress-info">
                    <p>Processing frame ${status.frames_processed} of ${status.total_frames} (${status.progress.toFixed(1)}%)</p>
                    ${status.current_frame ? `<img src="${status.current_frame}" class="preview-frame" alt="Processing frame">` : ''}
                </div>`;
        } else {
            progressText.textContent = status.status || 'Processing...';
        }
    }
    
    async loadVideoResults(videoPath) {
        try {
            const response = await fetch(`/api/results/${encodeURIComponent(videoPath)}`);
            const results = await response.json();
            
            if (results.error) {
                throw new Error(results.error);
            }
            
            this.analysisResults[videoPath] = results;
            this.renderOverview(results);
            this.updateAnalysisButtons();
            
        } catch (error) {
            this.showError('Failed to load results: ' + error.message);
        }
    }
    
    renderOverview(results) {
        const overviewContent = document.getElementById('overviewContent');
        
        const behaviorSummary = results.behavioral_analysis.behavior_summary;
        const classroomType = results.behavioral_analysis.classroom_type;
        const classroomInfo = results.behavioral_analysis.classroom_classification.info;
        
        overviewContent.innerHTML = `
            <div class="row mb-4">
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${results.detection_results.students_detected}</div>
                        <div class="stat-label">Students Detected</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${behaviorSummary.total_students}</div>
                        <div class="stat-label">Students Analyzed</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${results.detection_results.average_fps.toFixed(1)}</div>
                        <div class="stat-label">Average FPS</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${(results.processing_time).toFixed(1)}s</div>
                        <div class="stat-label">Processing Time</div>
                    </div>
                </div>
            </div>
            
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-school"></i> Classroom Type</h6>
                        </div>
                        <div class="card-body">
                            <div class="classroom-type classroom-${classroomType}">
                                ${classroomInfo.icon} ${classroomType.toUpperCase()}
                            </div>
                            <p class="mt-2">${classroomInfo.description}</p>
                            <p><strong>Confidence:</strong> ${(results.behavioral_analysis.classification_confidence * 100).toFixed(1)}%</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-chart-bar"></i> Most Common Behavior</h6>
                        </div>
                        <div class="card-body">
                            <div class="behavior-indicator behavior-${behaviorSummary.most_common_behavior}">
                                ${behaviorSummary.most_common_behavior.toUpperCase()}
                            </div>
                            <p class="mt-2">Most students are showing <strong>${behaviorSummary.most_common_behavior}</strong> behavior</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-chart-pie"></i> Behavior Distribution</h6>
                        </div>
                        <div class="card-body">
                            <div class="chart-container">
                                <canvas id="behaviorChart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-users"></i> Individual Students</h6>
                        </div>
                        <div class="card-body">
                            <div id="studentList">
                                ${this.renderStudentList(results.behavioral_analysis.individual_behaviors)}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Create behavior chart
        this.createBehaviorChart(behaviorSummary);
    }
    
    renderStudentList(individualBehaviors) {
        if (!individualBehaviors || Object.keys(individualBehaviors).length === 0) {
            return '<p class="text-muted">No individual student data available</p>';
        }
        
        return Object.entries(individualBehaviors).map(([studentId, data]) => `
            <div class="student-card" onclick="app.showStudentDetails('${studentId}')">
                <div class="student-id">${studentId}</div>
                <div class="student-behavior">
                    <span class="behavior-indicator behavior-${data.current_behavior}">
                        ${data.current_behavior.toUpperCase()}
                    </span>
                </div>
                <div class="student-metrics">
                    <div class="metric">
                        <div class="metric-value">${(data.average_attention_score * 100).toFixed(0)}%</div>
                        <div class="metric-label">Attention</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${data.total_movement.toFixed(0)}</div>
                        <div class="metric-label">Movement</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${(data.behavior_confidence * 100).toFixed(0)}%</div>
                        <div class="metric-label">Confidence</div>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    createBehaviorChart(behaviorSummary) {
        const ctx = document.getElementById('behaviorChart').getContext('2d');
        
        if (this.charts.behavior) {
            this.charts.behavior.destroy();
        }
        
        const labels = Object.keys(behaviorSummary.behavior_counts);
        const data = Object.values(behaviorSummary.behavior_counts);
        const colors = this.generateColors(labels.length);
        
        this.charts.behavior = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: colors,
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    }
                }
            }
        });
    }
    
    async showStudentDetails(studentId) {
        try {
            const response = await fetch(`/api/student/${studentId}`);
            const studentData = await response.json();
            
            if (studentData.error) {
                throw new Error(studentData.error);
            }
            
            this.renderStudentModal(studentData);
            
        } catch (error) {
            this.showError('Failed to load student details: ' + error.message);
        }
    }
    
    renderStudentModal(studentData) {
        const modal = new bootstrap.Modal(document.getElementById('studentModal'));
        const modalId = document.getElementById('studentModalId');
        const modalBody = document.getElementById('studentModalBody');
        
        modalId.textContent = studentData.student_id;
        
        const crossVideoAnalysis = studentData.cross_video_analysis;
        
        modalBody.innerHTML = `
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-chart-line"></i> Cross-Video Analysis</h6>
                        </div>
                        <div class="card-body">
                            <p><strong>Videos Analyzed:</strong> ${crossVideoAnalysis.total_videos}</p>
                            <p><strong>Most Common Behavior:</strong> 
                                <span class="behavior-indicator behavior-${crossVideoAnalysis.most_common_behavior}">
                                    ${crossVideoAnalysis.most_common_behavior.toUpperCase()}
                                </span>
                            </p>
                            <p><strong>Behavior Consistency:</strong> 
                                ${crossVideoAnalysis.behavior_consistency ? 
                                    '<span class="text-success"><i class="fas fa-check"></i> Consistent</span>' : 
                                    '<span class="text-warning"><i class="fas fa-exclamation-triangle"></i> Variable</span>'
                                }
                            </p>
                            <p><strong>Average Attention:</strong> ${(crossVideoAnalysis.average_attention * 100).toFixed(1)}%</p>
                            <p><strong>Average Movement:</strong> ${crossVideoAnalysis.average_movement.toFixed(1)}px</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-video"></i> Video Breakdown</h6>
                        </div>
                        <div class="card-body">
                            ${Object.entries(studentData.video_data).map(([videoName, data]) => `
                                <div class="mb-3 p-3 border rounded">
                                    <h6>${videoName}</h6>
                                    <div class="behavior-indicator behavior-${data.current_behavior} mb-2">
                                        ${data.current_behavior.toUpperCase()}
                                    </div>
                                    <div class="row text-center">
                                        <div class="col-4">
                                            <div class="metric-value">${(data.average_attention_score * 100).toFixed(0)}%</div>
                                            <div class="metric-label">Attention</div>
                                        </div>
                                        <div class="col-4">
                                            <div class="metric-value">${data.total_movement.toFixed(0)}</div>
                                            <div class="metric-label">Movement</div>
                                        </div>
                                        <div class="col-4">
                                            <div class="metric-value">${(data.behavior_confidence * 100).toFixed(0)}%</div>
                                            <div class="metric-label">Confidence</div>
                                        </div>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        modal.show();
    }
    
    async compareVideos() {
        try {
            this.showLoading();
            const response = await fetch('/api/compare');
            const comparisonData = await response.json();
            
            if (comparisonData.error) {
                throw new Error(comparisonData.error);
            }
            
            this.comparisonData = comparisonData;
            this.renderComparison(comparisonData);
            
        } catch (error) {
            this.showError('Failed to compare videos: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }
    
    renderComparison(comparisonData) {
        const comparisonContent = document.getElementById('comparisonContent');
        
        comparisonContent.innerHTML = `
            <div class="row mb-4">
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${comparisonData.total_videos}</div>
                        <div class="stat-label">Videos Compared</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${comparisonData.student_counts.total_students}</div>
                        <div class="stat-label">Total Students</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${comparisonData.student_counts.average_per_video.toFixed(1)}</div>
                        <div class="stat-label">Avg per Video</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-number">${(comparisonData.engagement_metrics.average_engagement * 100).toFixed(0)}%</div>
                        <div class="stat-label">Avg Engagement</div>
                    </div>
                </div>
            </div>
            
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-school"></i> Classroom Types</h6>
                        </div>
                        <div class="card-body">
                            <div class="chart-container">
                                <canvas id="classroomTypeChart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-chart-bar"></i> Behavior Patterns</h6>
                        </div>
                        <div class="card-body">
                            <div class="chart-container">
                                <canvas id="behaviorPatternChart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h6><i class="fas fa-table"></i> Video Comparison Table</h6>
                        </div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table comparison-table">
                                    <thead>
                                        <tr>
                                            <th>Video</th>
                                            <th>Classroom Type</th>
                                            <th>Students</th>
                                            <th>Most Common Behavior</th>
                                            <th>Confidence</th>
                                            <th>Processing Time</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        ${comparisonData.videos.map(video => `
                                            <tr>
                                                <td><strong>${video.name}</strong></td>
                                                <td>
                                                    <span class="classroom-type classroom-${video.classroom_type}">
                                                        ${video.classroom_type.toUpperCase()}
                                                    </span>
                                                </td>
                                                <td>${video.students_detected}</td>
                                                <td>
                                                    <span class="behavior-indicator behavior-${video.most_common_behavior}">
                                                        ${video.most_common_behavior.toUpperCase()}
                                                    </span>
                                                </td>
                                                <td>${(video.classification_confidence * 100).toFixed(1)}%</td>
                                                <td>${video.processing_time.toFixed(1)}s</td>
                                            </tr>
                                        `).join('')}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Create comparison charts
        this.createClassroomTypeChart(comparisonData.classroom_types);
        this.createBehaviorPatternChart(comparisonData.behavior_patterns);
    }
    
    createClassroomTypeChart(classroomTypes) {
        const ctx = document.getElementById('classroomTypeChart').getContext('2d');
        
        if (this.charts.classroomType) {
            this.charts.classroomType.destroy();
        }
        
        const labels = Object.keys(classroomTypes.distribution);
        const data = Object.values(classroomTypes.distribution);
        const colors = ['#28a745', '#dc3545', '#ffc107', '#6c757d'];
        
        this.charts.classroomType = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: colors,
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    }
                }
            }
        });
    }
    
    createBehaviorPatternChart(behaviorPatterns) {
        const ctx = document.getElementById('behaviorPatternChart').getContext('2d');
        
        if (this.charts.behaviorPattern) {
            this.charts.behaviorPattern.destroy();
        }
        
        const labels = Object.keys(behaviorPatterns.behavior_percentages);
        const data = Object.values(behaviorPatterns.behavior_percentages);
        
        this.charts.behaviorPattern = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Percentage',
                    data: data,
                    backgroundColor: this.generateColors(labels.length),
                    borderWidth: 1,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }
    
    async exportResults() {
        if (!this.selectedVideo) {
            this.showError('Please select a video first');
            return;
        }
        
        try {
            this.showLoading();
            const response = await fetch(`/api/export/${encodeURIComponent(this.selectedVideo.path)}`);
            const result = await response.json();
            
            if (result.error) {
                throw new Error(result.error);
            }
            
            this.showSuccess(`Results exported to ${result.filename}`);
            
        } catch (error) {
            this.showError('Failed to export results: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }
    
    handleTabSwitch(target) {
        switch (target) {
            case '#overview':
                if (this.selectedVideo && this.analysisResults[this.selectedVideo.path]) {
                    this.renderOverview(this.analysisResults[this.selectedVideo.path]);
                }
                break;
            case '#individual':
                this.renderIndividualTab();
                break;
            case '#classroom':
                this.renderClassroomTab();
                break;
            case '#comparison':
                if (this.comparisonData) {
                    this.renderComparison(this.comparisonData);
                }
                break;
        }
    }
    
    renderIndividualTab() {
        const individualContent = document.getElementById('individualContent');
        
        if (Object.keys(this.analysisResults).length === 0) {
            individualContent.innerHTML = `
                <div class="text-center text-muted">
                    <i class="fas fa-user fa-3x mb-3"></i>
                    <p>No analysis results available. Please analyze some videos first.</p>
                </div>
            `;
            return;
        }
        
        // Collect all unique students across all videos
        const allStudents = new Set();
        Object.values(this.analysisResults).forEach(results => {
            Object.keys(results.behavioral_analysis.individual_behaviors).forEach(studentId => {
                allStudents.add(studentId);
            });
        });
        
        individualContent.innerHTML = `
            <div class="row">
                ${Array.from(allStudents).map(studentId => `
                    <div class="col-md-6 col-lg-4 mb-3">
                        <div class="student-card" onclick="app.showStudentDetails('${studentId}')">
                            <div class="student-id">${studentId}</div>
                            <div class="text-muted">Click to view detailed analysis</div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    renderClassroomTab() {
        const classroomContent = document.getElementById('classroomContent');
        
        if (Object.keys(this.analysisResults).length === 0) {
            classroomContent.innerHTML = `
                <div class="text-center text-muted">
                    <i class="fas fa-school fa-3x mb-3"></i>
                    <p>No analysis results available. Please analyze some videos first.</p>
                </div>
            `;
            return;
        }
        
        // Group videos by classroom type
        const classroomGroups = {};
        Object.entries(this.analysisResults).forEach(([videoPath, results]) => {
            const classroomType = results.behavioral_analysis.classroom_type;
            if (!classroomGroups[classroomType]) {
                classroomGroups[classroomType] = [];
            }
            classroomGroups[classroomType].push({
                path: videoPath,
                name: videoPath.split('/').pop(),
                results: results
            });
        });
        
        classroomContent.innerHTML = `
            <div class="row">
                ${Object.entries(classroomGroups).map(([classroomType, videos]) => `
                    <div class="col-md-6 mb-4">
                        <div class="card">
                            <div class="card-header">
                                <h6>
                                    <span class="classroom-type classroom-${classroomType}">
                                        ${classroomType.toUpperCase()}
                                    </span>
                                    <span class="badge bg-secondary ms-2">${videos.length} video${videos.length > 1 ? 's' : ''}</span>
                                </h6>
                            </div>
                            <div class="card-body">
                                ${videos.map(video => `
                                    <div class="mb-2 p-2 border rounded">
                                        <strong>${video.name}</strong>
                                        <div class="text-muted">
                                            ${video.results.detection_results.students_detected} students • 
                                            ${(video.results.behavioral_analysis.classification_confidence * 100).toFixed(1)}% confidence
                                        </div>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    generateColors(count) {
        const colors = [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
            '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384'
        ];
        
        const result = [];
        for (let i = 0; i < count; i++) {
            result.push(colors[i % colors.length]);
        }
        return result;
    }
    
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'block';
    }
    
    hideLoading() {
        document.getElementById('loadingSpinner').style.display = 'none';
    }
    
    showProgress() {
        const progressPanel = document.getElementById('progressPanel');
        const progressBar = document.getElementById('progressBar');
        
        // Show progress panel
        progressPanel.style.display = 'block';
        
        // Reset progress bar state
        progressBar.style.width = '0%';
        progressBar.setAttribute('aria-valuenow', 0);
        progressBar.className = 'progress-bar progress-bar-striped progress-bar-animated';
        
        // Clear previous preview
        document.getElementById('progressText').innerHTML = '<div class="progress-info">Initializing analysis...</div>';
    }
    
    hideProgress() {
        document.getElementById('progressPanel').style.display = 'none';
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
            this.progressInterval = null;
        }
    }
    
    showSuccess(message) {
        this.showAlert(message, 'success');
    }
    
    showError(message) {
        this.showAlert(message, 'danger');
    }
    
    showAlert(message, type) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.parentNode.removeChild(alertDiv);
            }
        }, 5000);
    }
    
    initializeCharts() {
        // Initialize any global chart configurations here
        Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
        Chart.defaults.plugins.legend.labels.usePointStyle = true;
    }
}

// Initialize the application
const app = new BehavioralAnalysisApp();
